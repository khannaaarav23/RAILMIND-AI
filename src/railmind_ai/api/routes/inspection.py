"""Read-only synthetic track-image inspection demonstration."""

from fastapi import APIRouter, Depends

from railmind_ai.auth.security import get_current_user
from railmind_ai.inspection.synthetic import (
    INSPECTION_LIMITATIONS,
    run_synthetic_inspection_demo,
)
from railmind_ai.schemas.inspection import (
    InspectionDemoResponse,
    InspectionSampleResponse,
)

router = APIRouter(prefix="/api/v1", tags=["inspection"], dependencies=[Depends(get_current_user)])


@router.get("/inspection/demo", response_model=InspectionDemoResponse)
def run_inspection_demo() -> InspectionDemoResponse:
    """Inspect generated grayscale samples without reading external files."""
    return InspectionDemoResponse(
        samples=[
            InspectionSampleResponse.model_validate(result)
            for result in run_synthetic_inspection_demo()
        ],
        overall_limitations=list(INSPECTION_LIMITATIONS),
    )
