"""Read-only endpoint for the nationwide station map and simulation subset."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from railmind_ai.auth.security import get_current_user
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import Station, TrackSegment, TrainService, TrainStop
from railmind_ai.schemas.network import (
    NationalCatalogSummaryResponse,
    NetworkResponse,
    StationResponse,
    TrainServiceResponse,
    TrainStopResponse,
)

router = APIRouter(prefix="/api/v1", tags=["network"], dependencies=[Depends(get_current_user)])


def _station_response(station: Station) -> StationResponse:
    return StationResponse(
        code=station.code,
        name=station.name,
        corridor_order=station.corridor_order,
        state=station.state,
        zone=station.zone,
        latitude=float(station.latitude) if station.latitude is not None else None,
        longitude=float(station.longitude) if station.longitude is not None else None,
        former_codes=station.former_codes.split(",") if station.former_codes else [],
    )


def _train_service_response(
    service: TrainService,
    stops: list[TrainStopResponse],
) -> TrainServiceResponse:
    metadata = TrainServiceResponse.model_validate(service).model_dump(exclude={"stops"})
    return TrainServiceResponse(**metadata, stops=stops)


@router.get("/network", response_model=NetworkResponse)
def read_network(session: Session = Depends(get_session)) -> NetworkResponse:
    """Return all imported stations/links and only the designated simulation trains."""
    services = session.scalars(
        select(TrainService).where(TrainService.is_active.is_(True)).order_by(TrainService.code)
    ).all()
    service_codes = [service.code for service in services]
    stops = (
        session.scalars(
            select(TrainStop)
            .where(TrainStop.train_service_code.in_(service_codes))
            .order_by(TrainStop.train_service_code, TrainStop.sequence)
        ).all()
        if service_codes
        else []
    )
    stops_by_service: dict[str, list[TrainStopResponse]] = {}
    for stop in stops:
        stops_by_service.setdefault(stop.train_service_code, []).append(
            TrainStopResponse.model_validate(stop)
        )

    station_count = session.scalar(select(func.count()).select_from(Station)) or 0
    link_count = session.scalar(select(func.count()).select_from(TrackSegment)) or 0
    service_count = session.scalar(select(func.count()).select_from(TrainService)) or 0
    stop_count = session.scalar(select(func.count()).select_from(TrainStop)) or 0
    snapshot_date = session.scalar(select(func.max(TrainService.schedule_as_of)))
    return NetworkResponse(
        stations=[
            _station_response(station)
            for station in session.scalars(select(Station).order_by(Station.corridor_order)).all()
        ],
        track_segments=session.scalars(select(TrackSegment).order_by(TrackSegment.code)).all(),
        train_services=[
            _train_service_response(service, stops_by_service.get(service.code, []))
            for service in services
        ],
        catalog=NationalCatalogSummaryResponse(
            snapshot_as_of=snapshot_date,
            station_count=station_count,
            model_link_count=link_count,
            train_schedule_count=service_count,
            timetable_stop_count=stop_count,
            simulation_service_count=len(services),
            dataset_source="https://github.com/datameet/railways",
            license="CC0 1.0 (DataMeet source repository)",
            data_note=(
                "This is the complete set of usable records in the downloaded public snapshot; "
                "it is not a guarantee that every Indian station or currently operating train "
                "is represented. The source has no live status or verified record validity dates."
            ),
            model_note=(
                "Map links are inferred from consecutive timetable stops. Link distances, speeds, "
                "track counts, and bidirectionality are illustrative, not surveyed infrastructure."
            ),
        ),
    )
