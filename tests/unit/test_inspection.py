import numpy as np
import pytest

from railmind_ai.inspection.opencv import ImageDecodeError, decode_grayscale_image
from railmind_ai.inspection.synthetic import (
    DETECTOR_ID,
    create_synthetic_track_samples,
    inspect_synthetic_sample,
    run_synthetic_inspection_demo,
)


def test_synthetic_demo_detects_only_the_known_dark_line() -> None:
    clear_result, line_result = run_synthetic_inspection_demo()

    assert clear_result.expected_label == "clear"
    assert clear_result.findings == ()
    assert line_result.expected_label == "synthetic_dark_line"
    assert line_result.detector_id == DETECTOR_ID
    assert len(line_result.findings) == 1
    finding = line_result.findings[0]
    assert finding.category == "synthetic_dark_line_candidate"
    assert finding.heuristic_score == 0.99
    assert finding.bounding_box.x == 63
    assert finding.bounding_box.y == 46
    assert finding.bounding_box.height == 38
    assert "not a calibrated probability" in " ".join(line_result.limitations)


def test_detector_rejects_non_grayscale_samples() -> None:
    sample = create_synthetic_track_samples()[0]
    invalid_sample = sample.__class__(
        sample_id=sample.sample_id,
        expected_label=sample.expected_label,
        source_reference=sample.source_reference,
        image=np.zeros((16, 16, 3), dtype=np.uint8),
    )

    with pytest.raises(ValueError, match="2D uint8 grayscale"):
        inspect_synthetic_sample(invalid_sample)


def test_opencv_decoder_rejects_empty_input_without_optional_dependency() -> None:
    with pytest.raises(ImageDecodeError, match="empty"):
        decode_grayscale_image(b"")
