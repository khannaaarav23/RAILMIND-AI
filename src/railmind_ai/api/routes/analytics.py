"""Read-only analytics over the seeded synthetic simulation and disruptions."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from railmind_ai.analytics.demo import create_demo_run_bundle
from railmind_ai.analytics.metrics import (
    PUNCTUALITY_TOLERANCE_MINUTES,
    SimulationMetrics,
    summarize_disruption,
    summarize_simulation,
)
from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.auth.security import get_current_user
from railmind_ai.persistence.database import get_session
from railmind_ai.schemas.analytics import (
    AnalyticsDemoResponse,
    EventCountResponse,
    ImpactCountResponse,
    ScenarioAnalyticsResponse,
    ServiceMetricResponse,
    SimulationMetricsResponse,
)
from railmind_ai.schemas.disruptions import ServiceImpactResponse
from railmind_ai.simulation.engine import SimulationResult

router = APIRouter(prefix="/api/v1", tags=["analytics"], dependencies=[Depends(get_current_user)])

ANALYTICS_LIMITATIONS = [
    (
        "Schedule comparisons use static public timetable snapshots without verified "
        "record-level validity dates (packaged 10 Sep 2026 / 11 Dec 2026); this is not live status."
    ),
    (
        "A schedule deviation within plus or minus five minutes is classified as on time "
        "for this project."
    ),
    "The simulation omits real railway operating, signalling, dwell, and safety constraints.",
]


def _metrics_response(result: SimulationResult) -> SimulationMetricsResponse:
    metrics: SimulationMetrics = summarize_simulation(result)
    return SimulationMetricsResponse(
        service_count=metrics.service_count,
        event_count=metrics.event_count,
        average_running_minutes=metrics.average_running_minutes,
        average_schedule_deviation_minutes=metrics.average_schedule_deviation_minutes,
        average_absolute_schedule_deviation_minutes=(
            metrics.average_absolute_schedule_deviation_minutes
        ),
        early_service_count=metrics.early_service_count,
        on_time_service_count=metrics.on_time_service_count,
        late_service_count=metrics.late_service_count,
        punctuality_tolerance_minutes=PUNCTUALITY_TOLERANCE_MINUTES,
        services=[ServiceMetricResponse.model_validate(service) for service in metrics.services],
        event_counts=[
            EventCountResponse(event_type=event_type, count=count)
            for event_type, count in metrics.event_counts
        ],
    )


@router.get("/analytics/demo", response_model=AnalyticsDemoResponse)
def run_demo_analytics(session: Session = Depends(get_session)) -> AnalyticsDemoResponse:
    """Return baseline KPIs and summaries for the fixed disruption examples."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    runs = create_demo_run_bundle(stations, track_links, train_plans)
    scenarios: list[ScenarioAnalyticsResponse] = []
    for result in runs.disruption_scenarios:
        summary = summarize_disruption(result)
        scenarios.append(
            ScenarioAnalyticsResponse(
                name=result.name,
                baseline=_metrics_response(result.baseline),
                disrupted=_metrics_response(result.disrupted),
                completed_service_count=summary.completed_service_count,
                cancelled_service_count=summary.cancelled_service_count,
                average_arrival_change_minutes=summary.average_arrival_change_minutes,
                impact_counts=[
                    ImpactCountResponse(impact_type=impact_type, count=count)
                    for impact_type, count in summary.impact_counts
                ],
                service_impacts=[
                    ServiceImpactResponse.model_validate(impact) for impact in result.impacts
                ],
            )
        )
    return AnalyticsDemoResponse(
        baseline=_metrics_response(runs.baseline),
        disruption_scenarios=scenarios,
        limitations=ANALYTICS_LIMITATIONS,
    )
