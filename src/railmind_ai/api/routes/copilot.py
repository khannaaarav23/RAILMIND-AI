"""Read-only question endpoint grounded in the synthetic demo run bundle."""

import re

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from railmind_ai.analytics.demo import create_demo_run_bundle
from railmind_ai.api.routes.network import _train_service_response, read_network
from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.auth.security import get_current_user
from railmind_ai.copilot.assistant import (
    COPILOT_DATA_SCOPE,
    COPILOT_LIMITATIONS,
    answer_demo_question,
    match_station,
)
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import TrainService, TrainStop
from railmind_ai.schemas.copilot import CopilotDemoResponse
from railmind_ai.schemas.network import TrainStopResponse

router = APIRouter(prefix="/api/v1", tags=["copilot"], dependencies=[Depends(get_current_user)])


@router.get("/copilot/demo", response_model=CopilotDemoResponse)
def ask_demo_copilot(
    question: str = Query(min_length=3, max_length=200),
    session: Session = Depends(get_session),
) -> CopilotDemoResponse:
    """Answer a bounded question from the seeded synthetic run summaries."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    runs = create_demo_run_bundle(stations, track_links, train_plans)
    network = read_network(session)
    train_match = re.search(r"(?<!\w)(\d{4,6})(?!\w)", question)
    if train_match:
        train_code = train_match.group(1)
        service = session.get(TrainService, train_code)
        if service and all(item.code != train_code for item in network.train_services):
            stops = session.scalars(
                select(TrainStop)
                .where(TrainStop.train_service_code == train_code)
                .order_by(TrainStop.sequence)
            ).all()
            network.train_services.append(
                _train_service_response(
                    service,
                    [TrainStopResponse.model_validate(stop) for stop in stops],
                )
            )

    station_service_count: int | None = None
    station_service_names: tuple[str, ...] | None = None
    station = match_station(question, network)
    if station:
        station_service_count = session.scalar(
            select(func.count(func.distinct(TrainStop.train_service_code))).where(
                TrainStop.station_code == station.code
            )
        ) or 0
        station_service_names = tuple(
            f"{code} {name}"
            for code, name in session.execute(
                select(TrainService.code, TrainService.name)
                .join(TrainStop, TrainStop.train_service_code == TrainService.code)
                .where(TrainStop.station_code == station.code)
                .distinct()
                .order_by(TrainService.code)
                .limit(8)
            ).all()
        )
    response = answer_demo_question(
        question,
        runs,
        network,
        station_service_count=station_service_count,
        station_service_names=station_service_names,
    )
    return CopilotDemoResponse(
        question=question,
        answered=response.answered,
        intent=response.intent,
        answer=response.answer,
        evidence=list(response.evidence),
        data_scope=COPILOT_DATA_SCOPE,
        limitations=list(COPILOT_LIMITATIONS),
    )
