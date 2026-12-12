"""Deterministic disruption scenarios and service-impact comparisons."""

from dataclasses import dataclass, replace
from typing import Literal

import networkx as nx

from railmind_ai.simulation.engine import (
    SimulationResult,
    StationNode,
    TrackLink,
    TrainPlan,
    TrainRun,
    build_railway_graph,
    simulate_timetable,
)

ImpactType = Literal[
    "direct_delay",
    "propagated_delay",
    "combined_delay",
    "rerouted",
    "cancelled",
    "unaffected",
]


class DisruptionInputError(ValueError):
    """Raised when a disruption scenario references invalid demo records."""


@dataclass(frozen=True, slots=True)
class DisruptionScenario:
    """A synthetic departure delay and/or full-run segment closure."""

    name: str
    departure_delays_minutes: tuple[tuple[str, int], ...] = ()
    blocked_segment_codes: tuple[str, ...] = ()


DEMO_DISRUPTION_SCENARIOS = (
    DisruptionScenario(
        name="20-minute modeled departure delay to train 20171",
        departure_delays_minutes=(("20171", 20),),
    ),
    DisruptionScenario(
        name="Modeled closure of SEG-RKMP-VGLJ",
        blocked_segment_codes=("SEG-RKMP-VGLJ",),
    ),
)


@dataclass(frozen=True, slots=True)
class ServiceImpact:
    """Baseline-to-disrupted comparison for one active service."""

    train_code: str
    status: Literal["completed", "cancelled"]
    impact_type: ImpactType
    direct_departure_delay_minutes: int
    baseline_route_station_codes: tuple[str, ...]
    disrupted_route_station_codes: tuple[str, ...] | None
    baseline_arrival_minute: float
    disrupted_arrival_minute: float | None
    arrival_change_minutes: float | None
    explanation: str


@dataclass(frozen=True, slots=True)
class DisruptionResult:
    """The baseline, disrupted simulation, and per-service impact summary."""

    name: str
    departure_delays_minutes: tuple[tuple[str, int], ...]
    blocked_segment_codes: tuple[str, ...]
    baseline: SimulationResult
    disrupted: SimulationResult
    impacts: tuple[ServiceImpact, ...]


def run_disruption_scenario(
    stations: tuple[StationNode, ...],
    track_links: tuple[TrackLink, ...],
    train_plans: tuple[TrainPlan, ...],
    scenario: DisruptionScenario,
) -> DisruptionResult:
    """Run baseline and disrupted services, applying capacity and closure rules."""
    if not scenario.name.strip():
        raise DisruptionInputError("A disruption scenario needs a name.")

    active_plans = tuple(plan for plan in train_plans if plan.is_active)
    service_codes = {plan.code for plan in train_plans}
    active_service_codes = {plan.code for plan in active_plans}
    segment_codes = {link.code for link in track_links}
    delay_codes = [code for code, _ in scenario.departure_delays_minutes]
    if len(delay_codes) != len(set(delay_codes)):
        raise DisruptionInputError("A train service can have only one injected delay.")

    unknown_services = set(delay_codes) - service_codes
    if unknown_services:
        raise DisruptionInputError(
            f"Unknown train service code(s): {', '.join(sorted(unknown_services))}."
        )
    inactive_services = set(delay_codes) - active_service_codes
    if inactive_services:
        raise DisruptionInputError(
            f"Cannot delay inactive service code(s): {', '.join(sorted(inactive_services))}."
        )
    if any(delay < 0 or delay > 360 for _, delay in scenario.departure_delays_minutes):
        raise DisruptionInputError("Departure delays must be between 0 and 360 minutes.")
    if len(scenario.blocked_segment_codes) != len(set(scenario.blocked_segment_codes)):
        raise DisruptionInputError("Blocked segment codes must be unique.")
    unknown_segments = set(scenario.blocked_segment_codes) - segment_codes
    if unknown_segments:
        raise DisruptionInputError(
            f"Unknown track segment code(s): {', '.join(sorted(unknown_segments))}."
        )

    delay_by_service = dict(scenario.departure_delays_minutes)
    baseline_plans = tuple(replace(plan, departure_delay_minutes=0) for plan in active_plans)
    baseline = simulate_timetable(
        stations,
        track_links,
        baseline_plans,
        enforce_track_capacity=True,
    )

    available_links = tuple(
        link for link in track_links if link.code not in set(scenario.blocked_segment_codes)
    )
    disrupted_graph = build_railway_graph(stations, available_links)
    runnable_plans: list[TrainPlan] = []
    cancelled_codes: set[str] = set()
    for plan in active_plans:
        try:
            nx.shortest_path(
                disrupted_graph,
                source=plan.origin_station_code,
                target=plan.destination_station_code,
                weight="running_minutes",
            )
        except (nx.NodeNotFound, nx.NetworkXNoPath):
            cancelled_codes.add(plan.code)
            continue
        runnable_plans.append(
            replace(
                plan,
                departure_delay_minutes=delay_by_service.get(plan.code, 0),
            )
        )

    disrupted = simulate_timetable(
        stations,
        available_links,
        tuple(runnable_plans),
        enforce_track_capacity=True,
    )
    baseline_runs = {run.train_code: run for run in baseline.services}
    disrupted_runs = {run.train_code: run for run in disrupted.services}
    blocked_text = ", ".join(scenario.blocked_segment_codes)
    impacts = tuple(
        _compare_service(
            plan,
            baseline_runs[plan.code],
            disrupted_runs.get(plan.code),
            delay_by_service.get(plan.code, 0),
            plan.code in cancelled_codes,
            blocked_text,
        )
        for plan in sorted(
            active_plans,
            key=lambda item: (item.scheduled_departure_minute, item.code),
        )
    )

    return DisruptionResult(
        name=scenario.name,
        departure_delays_minutes=tuple(sorted(scenario.departure_delays_minutes)),
        blocked_segment_codes=tuple(sorted(scenario.blocked_segment_codes)),
        baseline=baseline,
        disrupted=disrupted,
        impacts=impacts,
    )


def _compare_service(
    plan: TrainPlan,
    baseline: TrainRun,
    disrupted: TrainRun | None,
    direct_delay: int,
    cancelled: bool,
    blocked_text: str,
) -> ServiceImpact:
    if cancelled or disrupted is None:
        return ServiceImpact(
            train_code=plan.code,
            status="cancelled",
            impact_type="cancelled",
            direct_departure_delay_minutes=direct_delay,
            baseline_route_station_codes=baseline.route_station_codes,
            disrupted_route_station_codes=None,
            baseline_arrival_minute=baseline.simulated_arrival_minute,
            disrupted_arrival_minute=None,
            arrival_change_minutes=None,
            explanation=f"Blocked segment(s) {blocked_text} leave this service without a route.",
        )

    arrival_change = round(
        disrupted.simulated_arrival_minute - baseline.simulated_arrival_minute,
        2,
    )
    route_changed = baseline.route_station_codes != disrupted.route_station_codes
    if route_changed:
        impact_type: ImpactType = "rerouted"
        explanation = "The service uses a different route after the segment closure."
    elif direct_delay and arrival_change > direct_delay:
        impact_type = "combined_delay"
        explanation = "The injected departure delay and a capacity queue both affect arrival."
    elif direct_delay:
        impact_type = "direct_delay"
        explanation = "The injected departure delay carries through to arrival."
    elif arrival_change > 0:
        impact_type = "propagated_delay"
        explanation = "The service waits for capacity on a shared single-track segment."
    else:
        impact_type = "unaffected"
        explanation = "The scenario causes no measurable arrival change for this service."

    return ServiceImpact(
        train_code=plan.code,
        status="completed",
        impact_type=impact_type,
        direct_departure_delay_minutes=direct_delay,
        baseline_route_station_codes=baseline.route_station_codes,
        disrupted_route_station_codes=disrupted.route_station_codes,
        baseline_arrival_minute=baseline.simulated_arrival_minute,
        disrupted_arrival_minute=disrupted.simulated_arrival_minute,
        arrival_change_minutes=arrival_change,
        explanation=explanation,
    )
