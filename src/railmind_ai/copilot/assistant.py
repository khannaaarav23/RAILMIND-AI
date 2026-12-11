"""Bounded, read-only answers over the fixed synthetic demo run bundle."""

from dataclasses import dataclass
from typing import Literal

from railmind_ai.analytics.demo import DemoRunBundle
from railmind_ai.analytics.metrics import summarize_simulation

CopilotIntent = Literal[
    "service_count",
    "punctuality",
    "delay_propagation",
    "segment_closure",
    "unsupported",
]

COPILOT_DATA_SCOPE = (
    "Only the project's seeded synthetic corridor and deterministic demo runs."
)
COPILOT_LIMITATIONS = (
    "This prototype uses fixed, rule-based question matching; it does not use a language model.",
    "It cannot read live railway logs, external systems, or arbitrary database queries.",
    "Its results are educational simulation outputs, not operational advice.",
)


@dataclass(frozen=True, slots=True)
class CopilotAnswer:
    """Safe answer and supporting facts for one question."""

    answered: bool
    intent: CopilotIntent
    answer: str
    evidence: tuple[str, ...]


def answer_demo_question(question: str, runs: DemoRunBundle) -> CopilotAnswer:
    """Answer only supported questions using results in the supplied demo bundle."""
    normalized = " ".join(question.casefold().split())
    if any(term in normalized for term in ("block", "closure", "cancel", "seg-a-b")):
        return _answer_closure(runs)
    if any(term in normalized for term in ("propagat", "svc-001", "20-minute", "injected")):
        return _answer_delay(runs)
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
            "I can answer questions about the demo service count, baseline punctuality, "
            "the SVC-001 delay propagation, or the SEG-A-B closure."
        ),
        evidence=(),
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
    scenario = next(
        item for item in runs.disruption_scenarios if item.departure_delays_minutes
    )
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
        for impact in propagated_impacts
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
        answer = f"The {scenario.name} scenario produced no propagated delay in this run."
    return CopilotAnswer(True, "delay_propagation", answer, tuple(evidence))


def _answer_closure(runs: DemoRunBundle) -> CopilotAnswer:
    scenario = next(
        item for item in runs.disruption_scenarios if item.blocked_segment_codes
    )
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
        f"{impact.train_code}: {impact.status}; {impact.explanation}"
        for impact in scenario.impacts
    )
    return CopilotAnswer(True, "segment_closure", answer, tuple(evidence))
