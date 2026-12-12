"""Typed API responses for the synthetic analytics demo."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from railmind_ai.schemas.disruptions import ServiceImpactResponse


class ServiceMetricResponse(BaseModel):
    """Schedule metric for one simulated service."""

    model_config = ConfigDict(from_attributes=True)

    train_code: str
    running_minutes: float
    schedule_deviation_minutes: float
    punctuality_status: Literal["early", "on_time", "late"]


class EventCountResponse(BaseModel):
    """Count of one event type in the run timeline."""

    event_type: str
    count: int


class SimulationMetricsResponse(BaseModel):
    """Aggregated metrics with service-level details."""

    service_count: int
    event_count: int
    average_running_minutes: float
    average_schedule_deviation_minutes: float
    average_absolute_schedule_deviation_minutes: float
    early_service_count: int
    on_time_service_count: int
    late_service_count: int
    punctuality_tolerance_minutes: float
    services: list[ServiceMetricResponse]
    event_counts: list[EventCountResponse]


class ImpactCountResponse(BaseModel):
    """Count of services with one disruption impact type."""

    impact_type: str
    count: int


class ScenarioAnalyticsResponse(BaseModel):
    """Metrics for one baseline-versus-disruption comparison."""

    name: str
    baseline: SimulationMetricsResponse
    disrupted: SimulationMetricsResponse
    completed_service_count: int
    cancelled_service_count: int
    average_arrival_change_minutes: float | None
    impact_counts: list[ImpactCountResponse]
    service_impacts: list[ServiceImpactResponse]


class AnalyticsDemoResponse(BaseModel):
    """Analytics over the public timetable snapshot and modeled results."""

    data_scope: Literal["public_timetable_and_simulated_results"] = (
        "public_timetable_and_simulated_results"
    )
    baseline: SimulationMetricsResponse
    disruption_scenarios: list[ScenarioAnalyticsResponse]
    limitations: list[str]
