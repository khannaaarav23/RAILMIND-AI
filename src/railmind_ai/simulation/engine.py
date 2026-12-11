"""Deterministic train movement over a synthetic railway network."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

import networkx as nx
import simpy

EventType = Literal[
    "departure_delay",
    "departure",
    "segment_wait",
    "segment_entry",
    "segment_exit",
    "arrival",
]

_SIMULATION_ASSUMPTIONS = (
    "Segment running time is distance divided by the segment maximum speed.",
    "Acceleration, dwell time, and signalling are not modeled.",
    "All timetable values are minutes after midnight.",
)


class SimulationInputError(ValueError):
    """Raised when the supplied network or timetable cannot be simulated."""


@dataclass(frozen=True, slots=True)
class StationNode:
    """A station used by the simulation engine."""

    code: str


@dataclass(frozen=True, slots=True)
class TrackLink:
    """A physical track link with synthetic running-time properties."""

    code: str
    from_station_code: str
    to_station_code: str
    distance_km: float
    max_speed_kph: int
    bidirectional: bool
    track_count: int = 1


@dataclass(frozen=True, slots=True)
class TrainPlan:
    """A scheduled service to move through the simulation network."""

    code: str
    origin_station_code: str
    destination_station_code: str
    scheduled_departure_minute: int
    scheduled_arrival_minute: int
    is_active: bool = True
    departure_delay_minutes: int = 0


@dataclass(frozen=True, slots=True)
class SimulationEvent:
    """One timestamped movement event emitted by SimPy."""

    time_minute: float
    train_code: str
    event_type: EventType
    station_code: str | None = None
    from_station_code: str | None = None
    to_station_code: str | None = None
    segment_code: str | None = None
    delay_minutes: int | None = None


@dataclass(frozen=True, slots=True)
class TrainRun:
    """The simulated route and arrival comparison for one train service."""

    train_code: str
    route_station_codes: tuple[str, ...]
    scheduled_departure_minute: int
    simulated_departure_minute: float
    injected_departure_delay_minutes: int
    scheduled_arrival_minute: int
    simulated_arrival_minute: float
    running_minutes: float
    schedule_deviation_minutes: float


@dataclass(frozen=True, slots=True)
class SimulationResult:
    """A deterministic run result containing train summaries and events."""

    services: tuple[TrainRun, ...]
    events: tuple[SimulationEvent, ...]
    assumptions: tuple[str, ...] = _SIMULATION_ASSUMPTIONS


def build_railway_graph(
    stations: Iterable[StationNode],
    track_links: Iterable[TrackLink],
) -> nx.DiGraph:
    """Build a directed graph and add reverse edges for bidirectional links."""
    station_codes = [station.code for station in stations]
    if len(station_codes) != len(set(station_codes)):
        raise SimulationInputError("Station codes must be unique.")
    known_stations = set(station_codes)
    graph = nx.DiGraph()
    graph.add_nodes_from(sorted(known_stations))

    links = tuple(track_links)
    if len({link.code for link in links}) != len(links):
        raise SimulationInputError("Track link codes must be unique.")

    for link in sorted(links, key=lambda item: item.code):
        if link.from_station_code not in known_stations:
            raise SimulationInputError(
                f"Track link {link.code} references unknown station {link.from_station_code}."
            )
        if link.to_station_code not in known_stations:
            raise SimulationInputError(
                f"Track link {link.code} references unknown station {link.to_station_code}."
            )
        if link.from_station_code == link.to_station_code:
            raise SimulationInputError(f"Track link {link.code} cannot loop to the same station.")
        if link.distance_km <= 0 or link.max_speed_kph <= 0 or link.track_count < 1:
            raise SimulationInputError(
                f"Track link {link.code} needs positive distance, speed, and track count values."
            )

        running_minutes = link.distance_km / link.max_speed_kph * 60
        _add_directed_link(
            graph,
            link,
            link.from_station_code,
            link.to_station_code,
            running_minutes,
        )
        if link.bidirectional:
            _add_directed_link(
                graph,
                link,
                link.to_station_code,
                link.from_station_code,
                running_minutes,
            )

    return graph


def _add_directed_link(
    graph: nx.DiGraph,
    link: TrackLink,
    source: str,
    destination: str,
    running_minutes: float,
) -> None:
    if graph.has_edge(source, destination):
        raise SimulationInputError(
            f"More than one track link defines travel from {source} to {destination}."
        )
    graph.add_edge(
        source,
        destination,
        segment_code=link.code,
        running_minutes=running_minutes,
        track_count=link.track_count,
    )


def simulate_timetable(
    stations: Iterable[StationNode],
    track_links: Iterable[TrackLink],
    train_plans: Iterable[TrainPlan],
    *,
    enforce_track_capacity: bool = False,
) -> SimulationResult:
    """Route active trains and simulate their segment-by-segment movement."""
    stations = tuple(stations)
    track_links = tuple(track_links)
    train_plans = tuple(train_plans)
    graph = build_railway_graph(stations, track_links)
    active_plans = sorted(
        (plan for plan in train_plans if plan.is_active),
        key=lambda plan: (plan.scheduled_departure_minute, plan.code),
    )
    routes: list[tuple[TrainPlan, tuple[str, ...]]] = []

    for plan in active_plans:
        if plan.departure_delay_minutes < 0:
            raise SimulationInputError(
                f"Train service {plan.code} cannot have a negative departure delay."
            )
        if plan.origin_station_code == plan.destination_station_code:
            raise SimulationInputError(f"Train service {plan.code} must have distinct endpoints.")
        try:
            path = nx.shortest_path(
                graph,
                source=plan.origin_station_code,
                target=plan.destination_station_code,
                weight="running_minutes",
            )
        except (nx.NodeNotFound, nx.NetworkXNoPath) as error:
            raise SimulationInputError(
                f"No route for train service {plan.code} from "
                f"{plan.origin_station_code} to {plan.destination_station_code}."
            ) from error
        routes.append((plan, tuple(path)))

    environment = simpy.Environment()
    segment_resources = (
        {
            link.code: simpy.Resource(environment, capacity=link.track_count)
            for link in track_links
        }
        if enforce_track_capacity
        else {}
    )
    events: list[SimulationEvent] = []
    runs: list[TrainRun] = []

    for plan, path in routes:
        environment.process(
            _run_train(
                environment,
                graph,
                plan,
                path,
                events,
                runs,
                segment_resources,
            )
        )

    environment.run()
    events.sort(key=lambda event: (event.time_minute, event.train_code))
    runs.sort(key=lambda run: (run.scheduled_departure_minute, run.train_code))
    assumptions = _SIMULATION_ASSUMPTIONS + (
        (
            "Segment occupancy is limited by each track link's track count."
            if enforce_track_capacity
            else "Baseline runs do not model segment capacity conflicts."
        ),
    )
    return SimulationResult(
        services=tuple(runs),
        events=tuple(events),
        assumptions=assumptions,
    )


def _run_train(
    environment: simpy.Environment,
    graph: nx.DiGraph,
    plan: TrainPlan,
    path: tuple[str, ...],
    events: list[SimulationEvent],
    runs: list[TrainRun],
    segment_resources: dict[str, simpy.Resource],
):
    yield environment.timeout(plan.scheduled_departure_minute)
    if plan.departure_delay_minutes:
        events.append(
            SimulationEvent(
                time_minute=round(float(environment.now), 2),
                train_code=plan.code,
                event_type="departure_delay",
                station_code=plan.origin_station_code,
                delay_minutes=plan.departure_delay_minutes,
            )
        )
        yield environment.timeout(plan.departure_delay_minutes)

    simulated_departure_minute = float(environment.now)
    events.append(
        SimulationEvent(
            time_minute=round(float(environment.now), 2),
            train_code=plan.code,
            event_type="departure",
            station_code=plan.origin_station_code,
        )
    )

    running_minutes = 0.0
    for source, destination in zip(path, path[1:], strict=False):
        edge = graph[source][destination]
        segment_code = str(edge["segment_code"])
        segment_minutes = float(edge["running_minutes"])
        resource = segment_resources.get(segment_code)
        waiting_for_resource = (
            resource is not None and resource.count >= resource.capacity
        )
        request = resource.request() if resource is not None else None
        if resource is not None and request is not None:
            if waiting_for_resource:
                events.append(
                    SimulationEvent(
                        time_minute=round(float(environment.now), 2),
                        train_code=plan.code,
                        event_type="segment_wait",
                        from_station_code=source,
                        to_station_code=destination,
                        segment_code=segment_code,
                    )
                )
            yield request
        try:
            events.append(
                SimulationEvent(
                    time_minute=round(float(environment.now), 2),
                    train_code=plan.code,
                    event_type="segment_entry",
                    from_station_code=source,
                    to_station_code=destination,
                    segment_code=segment_code,
                )
            )
            yield environment.timeout(segment_minutes)
            running_minutes += segment_minutes
            events.append(
                SimulationEvent(
                    time_minute=round(float(environment.now), 2),
                    train_code=plan.code,
                    event_type="segment_exit",
                    from_station_code=source,
                    to_station_code=destination,
                    segment_code=segment_code,
                )
            )
        finally:
            if resource is not None and request is not None:
                resource.release(request)

    arrival_minute = float(environment.now)
    events.append(
        SimulationEvent(
            time_minute=round(arrival_minute, 2),
            train_code=plan.code,
            event_type="arrival",
            station_code=plan.destination_station_code,
        )
    )
    runs.append(
        TrainRun(
            train_code=plan.code,
            route_station_codes=path,
            scheduled_departure_minute=plan.scheduled_departure_minute,
            simulated_departure_minute=round(simulated_departure_minute, 2),
            injected_departure_delay_minutes=plan.departure_delay_minutes,
            scheduled_arrival_minute=plan.scheduled_arrival_minute,
            simulated_arrival_minute=round(arrival_minute, 2),
            running_minutes=round(running_minutes, 2),
            schedule_deviation_minutes=round(
                arrival_minute - plan.scheduled_arrival_minute,
                2,
            ),
        )
    )
