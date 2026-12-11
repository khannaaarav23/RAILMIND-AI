"""Read-only demo endpoints for synthetic disruption scenarios."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.disruptions.engine import (
    DEMO_DISRUPTION_SCENARIOS,
    run_disruption_scenario,
)
from railmind_ai.persistence.database import get_session
from railmind_ai.schemas.disruptions import (
    DisruptionDemoResponse,
    DisruptionScenarioResponse,
    ServiceImpactResponse,
)
from railmind_ai.schemas.simulation import SimulationResponse

router = APIRouter(prefix="/api/v1", tags=["disruptions"])


@router.get("/disruptions/demo", response_model=DisruptionDemoResponse)
def run_demo_disruptions(session: Session = Depends(get_session)) -> DisruptionDemoResponse:
    """Compare baseline runs with a propagated delay and a blocked segment."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    results = tuple(
        run_disruption_scenario(stations, track_links, train_plans, scenario)
        for scenario in DEMO_DISRUPTION_SCENARIOS
    )
    return DisruptionDemoResponse(
        scenarios=[
            DisruptionScenarioResponse(
                name=result.name,
                departure_delays_minutes=dict(result.departure_delays_minutes),
                blocked_segment_codes=list(result.blocked_segment_codes),
                baseline=SimulationResponse.model_validate(result.baseline),
                disrupted=SimulationResponse.model_validate(result.disrupted),
                impacts=[
                    ServiceImpactResponse.model_validate(impact)
                    for impact in result.impacts
                ],
            )
            for result in results
        ]
    )
