"""API response schemas for synthetic track inspection."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class BoundingBoxResponse(BaseModel):
    """Pixel-space coordinates for a detected candidate."""

    model_config = ConfigDict(from_attributes=True)

    x: int
    y: int
    width: int
    height: int


class InspectionFindingResponse(BaseModel):
    """A candidate from the baseline synthetic-image detector."""

    model_config = ConfigDict(from_attributes=True)

    category: str
    heuristic_score: float
    bounding_box: BoundingBoxResponse


class InspectionSampleResponse(BaseModel):
    """Detector result with sample provenance and limitations."""

    model_config = ConfigDict(from_attributes=True)

    sample_id: str
    expected_label: Literal["clear", "synthetic_dark_line"]
    source_type: Literal["synthetic"]
    source_reference: str
    detector_id: str
    image_width: int
    image_height: int
    findings: list[InspectionFindingResponse]
    limitations: list[str]


class InspectionDemoResponse(BaseModel):
    """Results from the generated clear and synthetic-line samples."""

    samples: list[InspectionSampleResponse]
    overall_limitations: list[str]
