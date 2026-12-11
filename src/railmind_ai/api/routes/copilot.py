"""Read-only question endpoint grounded in the synthetic demo run bundle."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from railmind_ai.analytics.demo import create_demo_run_bundle
from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.copilot.assistant import (
    COPILOT_DATA_SCOPE,
    COPILOT_LIMITATIONS,
    answer_demo_question,
)
from railmind_ai.persistence.database import get_session
from railmind_ai.schemas.copilot import CopilotDemoResponse

router = APIRouter(prefix="/api/v1", tags=["copilot"])


@router.get("/copilot/demo", response_model=CopilotDemoResponse)
def ask_demo_copilot(
    question: str = Query(min_length=3, max_length=200),
    session: Session = Depends(get_session),
) -> CopilotDemoResponse:
    """Answer a bounded question from the seeded synthetic run summaries."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    runs = create_demo_run_bundle(stations, track_links, train_plans)
    response = answer_demo_question(question, runs)
    return CopilotDemoResponse(
        question=question,
        answered=response.answered,
        intent=response.intent,
        answer=response.answer,
        evidence=list(response.evidence),
        data_scope=COPILOT_DATA_SCOPE,
        limitations=list(COPILOT_LIMITATIONS),
    )
