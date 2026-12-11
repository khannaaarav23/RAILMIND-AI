"""Optional OpenCV image decoding adapter for future public or synthetic samples."""

import numpy as np


class ImageDecodeError(ValueError):
    """Raised when an image cannot be decoded or exceeds configured limits."""


def decode_grayscale_image(image_bytes: bytes, max_pixels: int = 12_000_000) -> np.ndarray:
    """Decode encoded image bytes to grayscale, requiring the optional vision extra."""
    if not image_bytes:
        raise ImageDecodeError("Image data is empty.")
    try:
        import cv2
    except ImportError as error:
        raise RuntimeError(
            "OpenCV is optional; install the project vision extra to decode image files."
        ) from error

    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise ImageDecodeError("The input is not a supported encoded image.")
    if image.shape[0] * image.shape[1] > max_pixels:
        raise ImageDecodeError(f"Image dimensions exceed the {max_pixels}-pixel limit.")
    return image
