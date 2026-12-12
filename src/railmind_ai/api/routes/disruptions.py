"""Fixed demo scenarios and admin-only in-memory what-if runs."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.auth.security import get_current_user, require_admin
from railmind_ai.disruptions.engine import (
    DEMO_DISRUPTION_SCENARIOS,
    DisruptionInputError,
    DisruptionScenario,
    run_disruption_scenario,
)
from railmind_ai.persistence.database import get_session
from railmind_ai.schemas.disruptions import (
    DisruptionDemoResponse,
    DisruptionRunRequest,
    DisruptionScenarioResponse,
    ServiceImpactResponse,
)
from railmind_ai.schemas.simulation import SimulationResponse

router = APIRouter(prefix="/api/v1", tags=["disruptions"], dependencies=[Depends(get_current_user)])


@router.get("/disruptions/demo", response_model=DisruptionDemoResponse)
def run_demo_disruptions(session: Session = Depends(get_session)) -> DisruptionDemoResponse:
    """Compare baseline runs with a modeled delay and a blocked segment."""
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
                impacts=[ServiceImpactResponse.model_validate(impact) for impact in result.impacts],
            )
            for result in results
        ]
    )


@router.post(
    "/disruptions/run",
    response_model=DisruptionScenarioResponse,
    dependencies=[Depends(require_admin)],
)
def run_custom_disruption(
    request: DisruptionRunRequest,
    session: Session = Depends(get_session),
) -> DisruptionScenarioResponse:
    """Run an administrator-defined what-if in memory without writing to the timetable."""
    stations, track_links, train_plans = load_simulation_inputs(session)
    scenario = DisruptionScenario(
        name=request.name,
        departure_delays_minutes=tuple(request.departure_delays_minutes.items()),
        blocked_segment_codes=tuple(request.blocked_segment_codes),
    )
    try:
        result = run_disruption_scenario(stations, track_links, train_plans, scenario)
    except DisruptionInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return DisruptionScenarioResponse(
        name=result.name,
        departure_delays_minutes=dict(result.departure_delays_minutes),
        blocked_segment_codes=list(result.blocked_segment_codes),
        baseline=SimulationResponse.model_validate(result.baseline),
        disrupted=SimulationResponse.model_validate(result.disrupted),
        impacts=[ServiceImpactResponse.model_validate(impact) for impact in result.impacts],
    )
