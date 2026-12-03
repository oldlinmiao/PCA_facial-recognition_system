from __future__ import annotations

from typing import Iterable, List, Tuple

import cv2
import numpy as np


def normalize_face_image(
    image: np.ndarray, size: Tuple[int, int] = (64, 64), equalize_hist: bool = True
) -> np.ndarray:
    """
    V1 preprocess:
    - grayscale
    - resize
    - optional histogram equalization
    - scale to [0, 1]
    """
    if image is None:
        raise ValueError("Input image is None.")

    gray = image
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    resized = cv2.resize(gray, size, interpolation=cv2.INTER_AREA)

    if equalize_hist:
        resized = cv2.equalizeHist(resized)

    normalized = resized.astype(np.float32) / 255.0
    return normalized


def preprocess_batch(
    images: Iterable[np.ndarray], size: Tuple[int, int] = (64, 64), equalize_hist: bool = True
) -> List[np.ndarray]:
    return [normalize_face_image(img, size=size, equalize_hist=equalize_hist) for img in images]


def to_column_matrix(images: Iterable[np.ndarray]) -> np.ndarray:
    """
    Stack flattened images into matrix X with shape (pixels, n_samples),
    where each column is one image vector.
    """
    vectors = [img.reshape(-1, 1) for img in images]
    if not vectors:
        raise ValueError("No images to stack.")
    return np.hstack(vectors)
