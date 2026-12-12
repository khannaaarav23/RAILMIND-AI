"""API response schemas for the demo railway network."""

from pydantic import BaseModel, ConfigDict, Field


class StationResponse(BaseModel):
    """Public station fields returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    corridor_order: int
    state: str | None = None
    zone: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    former_codes: list[str] = Field(default_factory=list)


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


class TrainStopResponse(BaseModel):
    """A scheduled arrival/departure and published cumulative distance."""

    model_config = ConfigDict(from_attributes=True)

    sequence: int
    station_code: str
    arrival_minute: int | None
    departure_minute: int | None
    cumulative_distance_km: float


class TrainServiceResponse(BaseModel):
    """Public service identity and scheduled timetable fields returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    service_type: str
    full_origin_name: str
    full_destination_name: str
    is_partial_route: bool
    schedule_source: str
    schedule_as_of: str
    origin_station_code: str
    destination_station_code: str
    scheduled_departure_minute: int
    scheduled_arrival_minute: int
    is_active: bool
    stops: list[TrainStopResponse] = Field(default_factory=list)


class NationalCatalogSummaryResponse(BaseModel):
    """Counts and limits for the imported public snapshot."""

    snapshot_as_of: str | None
    station_count: int
    model_link_count: int
    train_schedule_count: int
    timetable_stop_count: int
    simulation_service_count: int
    dataset_source: str
    license: str
    data_note: str
    model_note: str


class CatalogTrainItemResponse(BaseModel):
    """Lightweight searchable item for the national train directory."""

    code: str
    name: str
    service_type: str
    full_origin_name: str
    full_destination_name: str
    origin_station_code: str
    destination_station_code: str
    scheduled_departure_minute: int
    scheduled_arrival_minute: int
    schedule_as_of: str
    is_partial_route: bool
    stop_count: int
    is_simulation_example: bool


class CatalogTrainPageResponse(BaseModel):
    items: list[CatalogTrainItemResponse]
    total: int
    offset: int
    limit: int


class StationServiceStopResponse(BaseModel):
    code: str
    name: str
    service_type: str
    arrival_minute: int | None
    departure_minute: int | None


class StationCatalogDetailResponse(BaseModel):
    station: StationResponse
    model_link_count: int
    service_count: int
    service_offset: int = 0
    service_limit: int = 12
    model_links: list[TrackSegmentResponse]
    scheduled_services: list[StationServiceStopResponse]


class NetworkResponse(BaseModel):
    """A read-only snapshot of the seeded network and timetable."""

    stations: list[StationResponse]
    track_segments: list[TrackSegmentResponse]
    train_services: list[TrainServiceResponse]
    catalog: NationalCatalogSummaryResponse
