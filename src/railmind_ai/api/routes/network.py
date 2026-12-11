"""Read-only endpoints for the seeded synthetic network."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import Station, TrackSegment, TrainService
from railmind_ai.schemas.network import NetworkResponse

router = APIRouter(prefix="/api/v1", tags=["network"])


@router.get("/network", response_model=NetworkResponse)
def read_network(session: Session = Depends(get_session)) -> NetworkResponse:
    """Return the stations, track segments, and services in the database."""
    return NetworkResponse(
        stations=session.scalars(select(Station).order_by(Station.code)).all(),
        track_segments=session.scalars(select(TrackSegment).order_by(TrackSegment.code)).all(),
        train_services=session.scalars(select(TrainService).order_by(TrainService.code)).all(),
    )
