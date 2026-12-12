"""Bounded, read-only answers over the fixed synthetic demo run bundle."""

import re
from dataclasses import dataclass
from typing import Literal

from railmind_ai.analytics.demo import DemoRunBundle
from railmind_ai.analytics.metrics import summarize_simulation
from railmind_ai.schemas.network import NetworkResponse

CopilotIntent = Literal[
    "service_count",
    "punctuality",
    "delay_propagation",
    "segment_closure",
    "station_details",
    "train_details",
    "network_overview",
    "data_provenance",
    "unsupported",
]

COPILOT_DATA_SCOPE = (
    "Public timetable snapshot plus deterministic educational runs on the modeled corridor."
)
COPILOT_LIMITATIONS = (
    "This prototype uses fixed, rule-based question matching; it does not use a language model.",
    "Public timetable snapshots have mixed dates and may be stale; "
    "this app does not read live train status.",
    "Simulated results omit real operating, signalling, dwell, and safety constraints.",
)


@dataclass(frozen=True, slots=True)
class CopilotAnswer:
    """Safe answer and supporting facts for one question."""

    answered: bool
    intent: CopilotIntent
    answer: str
    evidence: tuple[str, ...]


def answer_demo_question(
    question: str,
    runs: DemoRunBundle,
    network: NetworkResponse | None = None,
    *,
    station_service_count: int | None = None,
    station_service_names: tuple[str, ...] | None = None,
) -> CopilotAnswer:
    """Answer bounded questions using only supplied timetable and simulation facts."""
    normalized = " ".join(question.casefold().split())
    if any(
        term in normalized
        for term in ("block", "closure", "cancel", "seg-rkmp-vglj", "seg-agc-gwl")
    ):
        return _answer_closure(runs)
    if any(term in normalized for term in ("propagat", "20-minute", "injected")) or (
        "delay" in normalized and any(code in normalized for code in ("20171", "20172"))
    ):
        return _answer_delay(runs)
    if network is not None:
        service_code = next(
            (
                service.code
                for service in network.train_services
                if re.search(
                    rf"(?<![\w-]){re.escape(service.code.casefold())}(?![\w-])",
                    normalized,
                )
            ),
            None,
        )
        if service_code is not None and any(
            term in normalized
            for term in ("train", "service", "route", "stop", "schedule", "tell me")
        ):
            return _answer_train_details(network, service_code)

        station = match_station(question, network)
        if station is not None and (
            any(
                term in normalized
                for term in ("station", "stop", "train", "service", "route", "detail", "tell me")
            )
            or re.search(r"\bat\b", normalized) is not None
        ):
            return _answer_station_details(
                network,
                station.code,
                service_count=station_service_count,
                service_names=station_service_names,
            )
        if any(
            term in normalized
            for term in ("source", "snapshot", "published", "provenance", "data date")
        ):
            return _answer_provenance(network)
        if any(
            term in normalized
            for term in (
                "corridor",
                "network",
                "how many",
                "count",
                "total",
                "stations",
                "services",
                "trains",
            )
        ):
            return _answer_network_overview(network)
    if any(
        term in normalized
        for term in ("late", "early", "schedule", "punctual", "on time", "deviation", "delay")
    ):
        return _answer_punctuality(runs)
    if any(term in normalized for term in ("how many", "count", "number of", "total")):
        metrics = summarize_simulation(runs.baseline)
        return CopilotAnswer(
            answered=True,
            intent="service_count",
            answer=(
                f"The synthetic baseline contains {metrics.service_count} train services "
                f"and {metrics.event_count} simulation events."
            ),
            evidence=(
                f"Baseline service count: {metrics.service_count}.",
                f"Baseline event count: {metrics.event_count}.",
            ),
        )
    return CopilotAnswer(
        answered=False,
        intent="unsupported",
        answer=(
            "Try asking about a station or train, network totals, data sources, modeled delay or "
            "closure scenarios, or baseline schedule deviation."
        ),
        evidence=(),
    )


_GENERIC_STATION_TOKENS = frozenset(
    {"junction", "cantt", "central", "station", "road", "city", "town"}
)


def _code_matches_question(code: str, raw_question: str, normalized: str) -> bool:
    if len(code) <= 3:
        # Short station codes (e.g. AT, AND, THE) must be uppercase to avoid English-word hits.
        return re.search(rf"(?<![\w-]){re.escape(code.upper())}(?![\w-])", raw_question) is not None
    if code.casefold() in _GENERIC_STATION_TOKENS:
        return re.search(rf"(?<![\w-]){re.escape(code.upper())}(?![\w-])", raw_question) is not None
    return re.search(rf"(?<![\w-]){re.escape(code.casefold())}(?![\w-])", normalized) is not None


def match_station(question: str, network: NetworkResponse):
    normalized = " ".join(question.casefold().replace(".", "").split())
    scored: list[tuple[tuple[int, int, int], object]] = []
    for station in network.stations:
        code_hit = _code_matches_question(station.code, question, normalized) or any(
            _code_matches_question(former, question, normalized)
            for former in station.former_codes
        )
        clean_name = " ".join(station.name.casefold().replace(".", "").split())
        name_hit = (
            re.search(rf"(?<![\w-]){re.escape(clean_name)}(?![\w-])", normalized) is not None
        )
        tokens = [
            token
            for token in clean_name.split()
            if len(token) >= 4 and token not in _GENERIC_STATION_TOKENS
        ]
        token_hits = sum(
            1
            for token in tokens
            if re.search(rf"(?<![\w-]){re.escape(token)}(?![\w-])", normalized)
        )
        if code_hit:
            scored.append(((3, token_hits, len(station.name)), station))
        elif name_hit:
            scored.append(((2, token_hits, len(station.name)), station))
        elif token_hits > 0:
            scored.append(((1, token_hits, len(station.name)), station))
    return max(scored, key=lambda item: item[0], default=(None, None))[1]


def _answer_train_details(network: NetworkResponse, code: str) -> CopilotAnswer:
    service = next(item for item in network.train_services if item.code == code)
    names = {station.code: station.name for station in network.stations}
    route = " → ".join(names.get(stop.station_code, stop.station_code) for stop in service.stops)
    scope_note = (
        "The stored stops are a study-corridor slice; "
        "the full published endpoints are shown separately."
        if service.is_partial_route
        else "The stored stops cover the full route available in this snapshot."
    )
    return CopilotAnswer(
        True,
        "train_details",
        (
            f"{service.code} {service.name} is listed as {service.service_type}. "
            "Published endpoints: "
            f"{service.full_origin_name} to {service.full_destination_name}. "
            "The modeled slice runs "
            f"{names.get(service.origin_station_code, service.origin_station_code)} to "
            f"{names.get(service.destination_station_code, service.destination_station_code)} with "
            f"{len(service.stops)} stored stops. {scope_note}"
        ),
        (
            f"Timetable snapshot date: {service.schedule_as_of}.",
            f"Stops in this project: {route}.",
            f"Source: {service.schedule_source}",
        ),
    )


def _answer_station_details(
    network: NetworkResponse,
    code: str,
    *,
    service_count: int | None = None,
    service_names: tuple[str, ...] | None = None,
) -> CopilotAnswer:
    station = next(item for item in network.stations if item.code == code)
    services = [
        service
        for service in network.train_services
        if any(stop.station_code == code for stop in service.stops)
    ]
    links = [
        segment
        for segment in network.track_segments
        if code in (segment.from_station_code, segment.to_station_code)
    ]
    names_text = (
        ", ".join(
            service_names
            if service_names is not None
            else tuple(f"{item.code} {item.name}" for item in services[:8])
        )
        or "none listed"
    )
    total_service_count = len(services) if service_count is None else service_count
    neighbors = sorted(
        {
            segment.to_station_code
            if segment.from_station_code == code
            else segment.from_station_code
            for segment in links
        }
    )
    return CopilotAnswer(
        True,
        "station_details",
        (
            f"{station.name} ({station.code}) is in {station.state or 'state not listed'} "
            f"with {total_service_count} scheduled services and {len(links)} modeled links "
            "in this snapshot."
        ),
        (
            f"Zone: {station.zone or 'not listed'}; former codes: "
            f"{', '.join(station.former_codes) or 'none listed'}.",
            f"Neighboring station codes in the model: {', '.join(neighbors) or 'none'}.",
            f"Services stopping here (sample): {names_text}.",
        ),
    )


def _answer_network_overview(network: NetworkResponse) -> CopilotAnswer:
    catalog = network.catalog
    return CopilotAnswer(
        True,
        "network_overview",
        (
            f"The imported public catalogue contains {catalog.station_count:,} station records, "
            f"{catalog.train_schedule_count:,} train schedules, and "
            f"{catalog.timetable_stop_count:,} timetable stop rows. "
            f"{catalog.simulation_service_count} selected services are enabled for the simulator."
        ),
        (
            "Track speeds, capacities, and simulation outcomes are "
            "model assumptions or calculations.",
            catalog.data_note,
            "The catalogue contains static schedules only, with no live train running status.",
        ),
    )


def _answer_provenance(network: NetworkResponse) -> CopilotAnswer:
    dates = sorted({service.schedule_as_of for service in network.train_services})
    sources = sorted({service.schedule_source for service in network.train_services})
    return CopilotAnswer(
        True,
        "data_provenance",
        (
            f"The schedules in this study come from dated static public timetable snapshots "
            f"({', '.join(dates)}). This project does not fetch live positions or running status."
        ),
        tuple(f"Source: {source}" for source in sources[:6]),
    )


def _answer_punctuality(runs: DemoRunBundle) -> CopilotAnswer:
    metrics = summarize_simulation(runs.baseline)
    most_deviated = max(
        metrics.services,
        key=lambda service: abs(service.schedule_deviation_minutes),
        default=None,
    )
    if most_deviated is None:
        answer = "The synthetic baseline contains no service runs to assess."
        evidence = ("Baseline service count: 0.",)
    elif metrics.late_service_count == 0:
        deviation_description = (
            f"{abs(most_deviated.schedule_deviation_minutes):.2f} minutes early"
            if most_deviated.punctuality_status == "early"
            else "within the five-minute on-time tolerance"
        )
        answer = (
            f"No baseline service is more than 5 minutes late. There are "
            f"{metrics.early_service_count} early and {metrics.on_time_service_count} "
            f"on-time services. {most_deviated.train_code} has the largest absolute "
            f"schedule deviation: {deviation_description}."
        )
        evidence = (
            f"Late services: {metrics.late_service_count}.",
            f"Early services: {metrics.early_service_count}.",
            f"{most_deviated.train_code} schedule deviation: "
            f"{most_deviated.schedule_deviation_minutes:.2f} minutes.",
        )
    else:
        latest = max(
            (service for service in metrics.services if service.punctuality_status == "late"),
            key=lambda service: service.schedule_deviation_minutes,
        )
        answer = (
            f"{metrics.late_service_count} baseline service(s) are more than 5 minutes late. "
            f"{latest.train_code} is latest at {latest.schedule_deviation_minutes:.2f} minutes."
        )
        evidence = (
            f"Late services: {metrics.late_service_count}.",
            f"{latest.train_code} schedule deviation: "
            f"{latest.schedule_deviation_minutes:.2f} minutes.",
        )
    return CopilotAnswer(True, "punctuality", answer, evidence)


def _answer_delay(runs: DemoRunBundle) -> CopilotAnswer:
    scenario = next(item for item in runs.disruption_scenarios if item.departure_delays_minutes)
    direct_impacts = [
        impact for impact in scenario.impacts if impact.direct_departure_delay_minutes > 0
    ]
    propagated_impacts = [
        impact for impact in scenario.impacts if impact.impact_type == "propagated_delay"
    ]
    evidence = [scenario.name]
    evidence.extend(
        f"{impact.train_code} direct departure delay: "
        f"{impact.direct_departure_delay_minutes} minutes."
        for impact in direct_impacts
    )
    evidence.extend(
        f"{impact.train_code} arrival change: {impact.arrival_change_minutes:.2f} minutes; "
        f"impact type: {impact.impact_type}."
        for impact in scenario.impacts
        if impact.arrival_change_minutes is not None
    )
    if propagated_impacts:
        propagated = propagated_impacts[0]
        answer = (
            f"In the {scenario.name} scenario, {propagated.train_code}'s arrival changed by "
            f"{propagated.arrival_change_minutes:.2f} minutes because it waited for shared "
            "single-track capacity. This is the demo's modeled propagation result."
        )
    else:
        direct = direct_impacts[0] if direct_impacts else None
        unaffected = next(
            (
                impact
                for impact in scenario.impacts
                if impact.direct_departure_delay_minutes == 0 and impact.arrival_change_minutes == 0
            ),
            None,
        )
        answer = f"The {scenario.name} scenario produced no propagated delay in this run."
        if direct is not None:
            answer += (
                f" Train {direct.train_code} carries the direct "
                f"{direct.direct_departure_delay_minutes}-minute modeled delay."
            )
        if unaffected is not None:
            answer += f" Train {unaffected.train_code} is unaffected in this timetable snapshot."
    return CopilotAnswer(True, "delay_propagation", answer, tuple(evidence))


def _answer_closure(runs: DemoRunBundle) -> CopilotAnswer:
    scenario = next(item for item in runs.disruption_scenarios if item.blocked_segment_codes)
    cancelled = [impact.train_code for impact in scenario.impacts if impact.status == "cancelled"]
    completed = [impact.train_code for impact in scenario.impacts if impact.status == "completed"]
    blocked = ", ".join(scenario.blocked_segment_codes)
    answer = (
        f"Blocking {blocked} cancels {', '.join(cancelled)}. "
        f"{', '.join(completed)} completes in the modeled scenario."
        if cancelled
        else f"Blocking {blocked} does not cancel any service in the modeled scenario."
    )
    evidence = [scenario.name]
    evidence.extend(
        f"{impact.train_code}: {impact.status}; {impact.explanation}" for impact in scenario.impacts
    )
    return CopilotAnswer(True, "segment_closure", answer, tuple(evidence))
