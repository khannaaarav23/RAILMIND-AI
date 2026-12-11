"""Adapters from persisted synthetic records to simulation-domain inputs."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.persistence.models import Station, TrackSegment, TrainService
from railmind_ai.simulation.engine import StationNode, TrackLink, TrainPlan


def load_simulation_inputs(
    session: Session,
) -> tuple[tuple[StationNode, ...], tuple[TrackLink, ...], tuple[TrainPlan, ...]]:
    """Load and convert the stored corridor into immutable simulation inputs."""
    stations = session.scalars(select(Station).order_by(Station.code)).all()
    segments = session.scalars(select(TrackSegment).order_by(TrackSegment.code)).all()
    services = session.scalars(select(TrainService).order_by(TrainService.code)).all()
    return (
        tuple(StationNode(code=station.code) for station in stations),
        tuple(
            TrackLink(
                code=segment.code,
                from_station_code=segment.from_station_code,
                to_station_code=segment.to_station_code,
                distance_km=float(segment.distance_km),
                max_speed_kph=segment.max_speed_kph,
                bidirectional=segment.bidirectional,
                track_count=segment.track_count,
            )
            for segment in segments
        ),
        tuple(
            TrainPlan(
                code=service.code,
                origin_station_code=service.origin_station_code,
                destination_station_code=service.destination_station_code,
                scheduled_departure_minute=service.scheduled_departure_minute,
                scheduled_arrival_minute=service.scheduled_arrival_minute,
                is_active=service.is_active,
            )
            for service in services
        ),
    )
