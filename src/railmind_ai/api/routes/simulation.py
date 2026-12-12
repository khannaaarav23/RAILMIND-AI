"""Read-only endpoint for the seeded synthetic timetable simulation."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.auth.security import get_current_user
from railmind_ai.persistence.database import get_session
from railmind_ai.schemas.simulation import SimulationResponse
from railmind_ai.simulation.engine import simulate_timetable

router = APIRouter(prefix="/api/v1", tags=["simulation"], dependencies=[Depends(get_current_user)])


@router.get("/simulation/demo", response_model=SimulationResponse)
def run_demo_simulation(session: Session = Depends(get_session)) -> SimulationResponse:
    """Run the active synthetic timetable and return its event timeline."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    result = simulate_timetable(stations, track_links, train_plans)
    return SimulationResponse.model_validate(result)
