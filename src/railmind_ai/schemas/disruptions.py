"""API response schemas for synthetic disruption comparisons."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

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


class DisruptionRunRequest(BaseModel):
    """Bounded administrator input for a one-off local what-if run."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=3, max_length=80)
    departure_delays_minutes: dict[str, int] = Field(default_factory=dict, max_length=2)
    blocked_segment_codes: list[str] = Field(default_factory=list, max_length=4)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Scenario name must contain at least three non-space characters.")
        return cleaned

    @field_validator("blocked_segment_codes")
    @classmethod
    def validate_unique_segments(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Blocked segment codes must be unique.")
        return value
