"""API response schemas for synthetic disruption comparisons."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from railmind_ai.schemas.simulation import SimulationResponse


class ServiceImpactResponse(BaseModel):
    """Baseline-to-disrupted impact for one synthetic train service."""

    model_config = ConfigDict(from_attributes=True)

    train_code: str
    status: Literal["completed", "cancelled"]
    impact_type: Literal[
        "direct_delay",
        "propagated_delay",
        "combined_delay",
        "rerouted",
        "cancelled",
        "unaffected",
    ]
    direct_departure_delay_minutes: int
    baseline_route_station_codes: list[str]
    disrupted_route_station_codes: list[str] | None
    baseline_arrival_minute: float
    disrupted_arrival_minute: float | None
    arrival_change_minutes: float | None
    explanation: str


class DisruptionScenarioResponse(BaseModel):
    """Baseline and disrupted runs for a named demo scenario."""

    name: str
    departure_delays_minutes: dict[str, int]
    blocked_segment_codes: list[str]
    baseline: SimulationResponse
    disrupted: SimulationResponse
    impacts: list[ServiceImpactResponse]


class DisruptionDemoResponse(BaseModel):
    """The built-in delay-propagation and segment-closure demonstrations."""

    scenarios: list[DisruptionScenarioResponse]
