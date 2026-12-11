"""API response schemas for the demo railway network."""

from pydantic import BaseModel, ConfigDict


class StationResponse(BaseModel):
    """Public station fields returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str


class TrackSegmentResponse(BaseModel):
    """Public track segment fields returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    from_station_code: str
    to_station_code: str
    distance_km: float
    max_speed_kph: int
    track_count: int
    bidirectional: bool


class TrainServiceResponse(BaseModel):
    """Public timetable fields returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    origin_station_code: str
    destination_station_code: str
    scheduled_departure_minute: int
    scheduled_arrival_minute: int
    is_active: bool


class NetworkResponse(BaseModel):
    """A read-only snapshot of the seeded network and timetable."""

    stations: list[StationResponse]
    track_segments: list[TrackSegmentResponse]
    train_services: list[TrainServiceResponse]
