"""Dashboard-ready metrics over deterministic, synthetic simulation results."""

from collections import Counter
from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

from railmind_ai.disruptions.engine import DisruptionResult
from railmind_ai.simulation.engine import SimulationResult

PUNCTUALITY_TOLERANCE_MINUTES = 5.0
PunctualityStatus = Literal["early", "on_time", "late"]


@dataclass(frozen=True, slots=True)
class ServiceMetric:
    """Calculated schedule and running-time values for one service."""

    train_code: str
    running_minutes: float
    schedule_deviation_minutes: float
    punctuality_status: PunctualityStatus


@dataclass(frozen=True, slots=True)
class SimulationMetrics:
    """Compact aggregate metrics plus per-service values for charts and answers."""

    service_count: int
    event_count: int
    average_running_minutes: float
    average_schedule_deviation_minutes: float
    average_absolute_schedule_deviation_minutes: float
    early_service_count: int
    on_time_service_count: int
    late_service_count: int
    services: tuple[ServiceMetric, ...]
    event_counts: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class ScenarioMetrics:
    """Aggregated completion and impact values for one disruption scenario."""

    service_count: int
    completed_service_count: int
    cancelled_service_count: int
    average_arrival_change_minutes: float | None
    impact_counts: tuple[tuple[str, int], ...]


def summarize_simulation(result: SimulationResult) -> SimulationMetrics:
    """Aggregate train runs with explicit early/on-time/late thresholds."""
    frame = pd.DataFrame.from_records(
        [
            {
                "train_code": run.train_code,
                "running_minutes": run.running_minutes,
                "schedule_deviation_minutes": run.schedule_deviation_minutes,
            }
            for run in result.services
        ],
        columns=("train_code", "running_minutes", "schedule_deviation_minutes"),
    )

    if frame.empty:
        services: tuple[ServiceMetric, ...] = ()
        average_running_minutes = 0.0
        average_deviation_minutes = 0.0
        average_absolute_deviation_minutes = 0.0
    else:
        deviations = frame["schedule_deviation_minutes"].to_numpy(dtype=np.float64)
        statuses = np.select(
            [deviations < -PUNCTUALITY_TOLERANCE_MINUTES,
             deviations > PUNCTUALITY_TOLERANCE_MINUTES],
            ["early", "late"],
            default="on_time",
        )
        frame["punctuality_status"] = statuses
        services = tuple(
            ServiceMetric(
                train_code=str(row.train_code),
                running_minutes=round(float(row.running_minutes), 2),
                schedule_deviation_minutes=round(
                    float(row.schedule_deviation_minutes), 2
                ),
                punctuality_status=row.punctuality_status,
            )
            for row in frame.itertuples(index=False)
        )
        average_running_minutes = round(
            float(np.mean(frame["running_minutes"].to_numpy(dtype=np.float64))), 2
        )
        average_deviation_minutes = round(float(np.mean(deviations)), 2)
        average_absolute_deviation_minutes = round(float(np.mean(np.abs(deviations))), 2)

    status_counts = Counter(service.punctuality_status for service in services)
    event_counts = tuple(sorted(Counter(event.event_type for event in result.events).items()))
    return SimulationMetrics(
        service_count=len(services),
        event_count=len(result.events),
        average_running_minutes=average_running_minutes,
        average_schedule_deviation_minutes=average_deviation_minutes,
        average_absolute_schedule_deviation_minutes=average_absolute_deviation_minutes,
        early_service_count=status_counts["early"],
        on_time_service_count=status_counts["on_time"],
        late_service_count=status_counts["late"],
        services=services,
        event_counts=event_counts,
    )


def summarize_disruption(result: DisruptionResult) -> ScenarioMetrics:
    """Summarize service completion and arrival changes for a disruption."""
    impact_counts = Counter(impact.impact_type for impact in result.impacts)
    arrival_changes = [
        impact.arrival_change_minutes
        for impact in result.impacts
        if impact.arrival_change_minutes is not None
    ]
    average_arrival_change = (
        round(float(np.mean(np.asarray(arrival_changes, dtype=np.float64))), 2)
        if arrival_changes
        else None
    )
    cancelled_count = sum(impact.status == "cancelled" for impact in result.impacts)
    return ScenarioMetrics(
        service_count=len(result.impacts),
        completed_service_count=len(result.impacts) - cancelled_count,
        cancelled_service_count=cancelled_count,
        average_arrival_change_minutes=average_arrival_change,
        impact_counts=tuple(sorted(impact_counts.items())),
    )
