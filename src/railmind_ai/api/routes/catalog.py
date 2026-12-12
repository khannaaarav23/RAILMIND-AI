"""Paginated search and detail endpoints for the national static catalogue."""

import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from railmind_ai.api.routes.network import _station_response, _train_service_response
from railmind_ai.auth.security import get_current_user, require_admin
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import Station, TrackSegment, TrainService, TrainStop
from railmind_ai.schemas.network import (
    CatalogTrainItemResponse,
    CatalogTrainPageResponse,
    StationCatalogDetailResponse,
    StationServiceStopResponse,
    TrainServiceResponse,
    TrainStopResponse,
)

router = APIRouter(prefix="/api/v1/catalog", tags=["national catalogue"])


def _format_minute(value: int | None) -> str:
    if value is None:
        return ""
    day_offset, minute_of_day = divmod(value, 1440)
    clock = f"{minute_of_day // 60:02d}:{minute_of_day % 60:02d}"
    return f"{clock} (+{day_offset} day)" if day_offset else clock


@router.get(
    "/trains", response_model=CatalogTrainPageResponse, dependencies=[Depends(get_current_user)]
)
def search_train_catalog(
    q: str = Query(default="", max_length=100),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=60, ge=1, le=100),
    session: Session = Depends(get_session),
) -> CatalogTrainPageResponse:
    """Search public train numbers/names and return a bounded page."""
    statement = select(TrainService)
    if q.strip():
        term = q.strip().casefold()
        pattern = f"%{term}%"
        statement = statement.where(
            or_(
                func.lower(TrainService.code) == term,
                func.lower(TrainService.code).like(pattern),
                func.lower(TrainService.name).like(pattern),
                func.lower(TrainService.service_type).like(pattern),
                func.lower(TrainService.full_origin_name).like(pattern),
                func.lower(TrainService.full_destination_name).like(pattern),
            )
        )
    total = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    services = session.scalars(
        statement.order_by(TrainService.code).offset(offset).limit(limit)
    ).all()
    codes = [service.code for service in services]
    stop_counts = (
        {
            code: count
            for code, count in session.execute(
                select(TrainStop.train_service_code, func.count())
                .where(TrainStop.train_service_code.in_(codes))
                .group_by(TrainStop.train_service_code)
            ).all()
        }
        if codes
        else {}
    )
    return CatalogTrainPageResponse(
        items=[
            CatalogTrainItemResponse(
                code=service.code,
                name=service.name,
                service_type=service.service_type,
                full_origin_name=service.full_origin_name,
                full_destination_name=service.full_destination_name,
                origin_station_code=service.origin_station_code,
                destination_station_code=service.destination_station_code,
                scheduled_departure_minute=service.scheduled_departure_minute,
                scheduled_arrival_minute=service.scheduled_arrival_minute,
                schedule_as_of=service.schedule_as_of,
                is_partial_route=service.is_partial_route,
                stop_count=stop_counts.get(service.code, 0),
                is_simulation_example=service.is_active,
            )
            for service in services
        ],
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get(
    "/trains/{train_code}",
    response_model=TrainServiceResponse,
    dependencies=[Depends(get_current_user)],
)
def get_train_details(
    train_code: str,
    session: Session = Depends(get_session),
) -> TrainServiceResponse:
    """Return the complete stored timetable for one train number."""
    service = session.get(TrainService, train_code)
    if service is None:
        raise HTTPException(status_code=404, detail="Train number was not found in this snapshot.")
    stops = session.scalars(
        select(TrainStop)
        .where(TrainStop.train_service_code == train_code)
        .order_by(TrainStop.sequence)
    ).all()
    return _train_service_response(
        service,
        [TrainStopResponse.model_validate(stop) for stop in stops],
    )


@router.get(
    "/stations/{station_code}",
    response_model=StationCatalogDetailResponse,
    dependencies=[Depends(get_current_user)],
)
def get_station_details(
    station_code: str,
    service_offset: int = Query(default=0, ge=0),
    service_limit: int = Query(default=12, ge=1, le=100),
    session: Session = Depends(get_session),
) -> StationCatalogDetailResponse:
    """Return a station, its inferred links, and a small page of stopping trains."""
    station = session.get(Station, station_code.upper())
    if station is None:
        raise HTTPException(status_code=404, detail="Station code was not found in this snapshot.")
    links = session.scalars(
        select(TrackSegment)
        .where(
            or_(
                TrackSegment.from_station_code == station.code,
                TrackSegment.to_station_code == station.code,
            )
        )
        .order_by(TrackSegment.code)
    ).all()
    service_count = (
        session.scalar(
            select(func.count(func.distinct(TrainStop.train_service_code))).where(
                TrainStop.station_code == station.code
            )
        )
        or 0
    )
    rows = session.execute(
        select(TrainService, TrainStop)
        .join(TrainStop, TrainStop.train_service_code == TrainService.code)
        .where(TrainStop.station_code == station.code)
        .order_by(TrainService.code)
        .offset(service_offset)
        .limit(service_limit)
    ).all()
    services = [
        StationServiceStopResponse(
            code=service.code,
            name=service.name,
            service_type=service.service_type,
            arrival_minute=stop.arrival_minute,
            departure_minute=stop.departure_minute,
        )
        for service, stop in rows
    ]
    return StationCatalogDetailResponse(
        station=_station_response(station),
        model_link_count=len(links),
        service_count=service_count,
        service_offset=service_offset,
        service_limit=service_limit,
        model_links=links,
        scheduled_services=services,
    )


@router.get(
    "/admin/exports/timetable.csv",
    dependencies=[Depends(require_admin)],
)
def export_full_public_timetable(
    session: Session = Depends(get_session),
) -> StreamingResponse:
    """Stream the full public static timetable as a CSV for local admins."""
    columns = (
        "train_number",
        "train_name",
        "service_type",
        "published_origin",
        "published_destination",
        "snapshot_packaged",
        "source",
        "simulation_example",
        "stop_sequence",
        "station_code",
        "station_name",
        "arrival_time",
        "departure_time",
        "estimated_cumulative_distance_km",
    )

    def rows():
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer)
        writer.writerow(columns)
        yield "\ufeff" + buffer.getvalue()
        buffer.seek(0)
        buffer.truncate(0)

        statement = (
            select(TrainService, TrainStop, Station.name)
            .join(TrainStop, TrainStop.train_service_code == TrainService.code)
            .join(Station, Station.code == TrainStop.station_code)
            .order_by(TrainService.code, TrainStop.sequence)
        )
        result = session.execute(statement).yield_per(1500)
        for service, stop, station_name in result:
            writer.writerow(
                (
                    service.code,
                    service.name,
                    service.service_type,
                    service.full_origin_name,
                    service.full_destination_name,
                    service.schedule_as_of,
                    service.schedule_source,
                    "yes" if service.is_active else "no",
                    stop.sequence,
                    stop.station_code,
                    station_name,
                    _format_minute(stop.arrival_minute),
                    _format_minute(stop.departure_minute),
                    float(stop.cumulative_distance_km),
                )
            )
            yield buffer.getvalue()
            buffer.seek(0)
            buffer.truncate(0)

    return StreamingResponse(
        rows(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="railmind-national-timetable.csv"'},
    )
