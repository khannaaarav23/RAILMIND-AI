"""API response schemas for deterministic simulation runs."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class SimulationEventResponse(BaseModel):
    """One movement event from the simulation timeline."""

    model_config = ConfigDict(from_attributes=True)

    time_minute: float
    train_code: str
    event_type: Literal[
        "departure_delay",
        "departure",
        "segment_wait",
        "segment_entry",
        "segment_exit",
        "arrival",
    ]
    station_code: str | None
    from_station_code: str | None
    to_station_code: str | None
    segment_code: str | None
    delay_minutes: int | None


class TrainRunResponse(BaseModel):
    """Route and arrival summary for a simulated service."""

    model_config = ConfigDict(from_attributes=True)

    train_code: str
    route_station_codes: list[str]
    scheduled_departure_minute: int
    simulated_departure_minute: float
    injected_departure_delay_minutes: int
    scheduled_arrival_minute: int
    simulated_arrival_minute: float
    running_minutes: float
    schedule_deviation_minutes: float


class SimulationResponse(BaseModel):
    """Simulation results and their modeling assumptions."""

    model_config = ConfigDict(from_attributes=True)

    services: list[TrainRunResponse]
    events: list[SimulationEventResponse]
    assumptions: list[str]
