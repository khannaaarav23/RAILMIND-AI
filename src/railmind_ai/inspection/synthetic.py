"""Runtime-generated synthetic track samples and a transparent baseline detector."""

from dataclasses import dataclass
from typing import Literal

import numpy as np

SampleLabel = Literal["clear", "synthetic_dark_line"]
DETECTOR_ID = "numpy-dark-line-heuristic-v1"
INSPECTION_LIMITATIONS = (
    "Samples are generated patterns, not photographs of real railway tracks.",
    "The dark-line score is a heuristic score, not a calibrated probability.",
    "This demo cannot assess real infrastructure or support maintenance decisions.",
)


@dataclass(frozen=True, slots=True)
class BoundingBox:
    """Pixel-space box around a synthetic candidate."""

    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class InspectionFinding:
    """A transparent candidate returned by the baseline image rule."""

    category: str
    heuristic_score: float
    bounding_box: BoundingBox


@dataclass(frozen=True, slots=True)
class SyntheticTrackSample:
    """An in-memory grayscale sample with explicit synthetic provenance."""

    sample_id: str
    expected_label: SampleLabel
    source_reference: str
    image: np.ndarray


@dataclass(frozen=True, slots=True)
class InspectionSampleResult:
    """Detector output and provenance for one synthetic sample."""

    sample_id: str
    expected_label: SampleLabel
    source_type: Literal["synthetic"]
    source_reference: str
    detector_id: str
    image_width: int
    image_height: int
    findings: tuple[InspectionFinding, ...]
    limitations: tuple[str, ...] = INSPECTION_LIMITATIONS


def create_synthetic_track_samples() -> tuple[SyntheticTrackSample, ...]:
    """Create a clear rail-like tile and one tile with a known dark-line pattern."""
    height, width = 128, 128
    rows, columns = np.indices((height, width))
    texture = ((rows * 3 + columns * 5) % 13).astype(np.uint8)
    image = 72 + texture
    image[:, 42:86] = 138 + texture[:, 42:86] * 2
    image[:, 46:50] = 205
    image[:, 78:82] = 205

    clear_image = image.copy()
    defect_image = image.copy()
    defect_image[46:84, 63:65] = 24

    return (
        SyntheticTrackSample(
            sample_id="track-clear-v1",
            expected_label="clear",
            source_reference="generated:railmind-synthetic-track-v1/track-clear-v1",
            image=clear_image,
        ),
        SyntheticTrackSample(
            sample_id="track-dark-line-v1",
            expected_label="synthetic_dark_line",
            source_reference="generated:railmind-synthetic-track-v1/track-dark-line-v1",
            image=defect_image,
        ),
    )


def inspect_synthetic_sample(sample: SyntheticTrackSample) -> InspectionSampleResult:
    """Find a narrow dark line in the central synthetic rail region."""
    image = sample.image
    if image.ndim != 2 or image.dtype != np.uint8:
        raise ValueError("The baseline detector requires a 2D uint8 grayscale image.")
    height, width = image.shape
    roi_x, roi_y = 42, 20
    roi = image[roi_y : height - 20, roi_x : min(86, width)]
    dark_pixels = np.argwhere(roi < 40)
    findings: tuple[InspectionFinding, ...] = ()

    if dark_pixels.size:
        top, left = dark_pixels.min(axis=0)
        bottom, right = dark_pixels.max(axis=0)
        box_width = int(right - left + 1)
        box_height = int(bottom - top + 1)
        pixel_count = int(dark_pixels.shape[0])
        if box_width <= 5 and box_height >= 8 and pixel_count >= 8:
            score = round(min(0.99, 0.80 + pixel_count / 200), 2)
            findings = (
                InspectionFinding(
                    category="synthetic_dark_line_candidate",
                    heuristic_score=score,
                    bounding_box=BoundingBox(
                        x=roi_x + int(left),
                        y=roi_y + int(top),
                        width=box_width,
                        height=box_height,
                    ),
                ),
            )

    return InspectionSampleResult(
        sample_id=sample.sample_id,
        expected_label=sample.expected_label,
        source_type="synthetic",
        source_reference=sample.source_reference,
        detector_id=DETECTOR_ID,
        image_width=width,
        image_height=height,
        findings=findings,
    )


def run_synthetic_inspection_demo() -> tuple[InspectionSampleResult, ...]:
    """Run the deterministic detector against both generated sample patterns."""
    return tuple(inspect_synthetic_sample(sample) for sample in create_synthetic_track_samples())
