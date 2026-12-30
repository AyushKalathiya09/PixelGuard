"""
noise.py - Block-wise noise level map.

A region pasted from another photo often carries a different amount of sensor
noise. This map is a visual aid only and does not affect the verdict.
"""

import cv2
import numpy as np


def noise_map(image_rgb: np.ndarray, block: int = 16) -> np.ndarray:
    """
    Return an RGB heatmap (same size as the input) of local noise strength.

    Teal marks low noise, cream medium and coral high.
    """
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    residual = np.abs(gray - cv2.medianBlur(gray, 3))

    h, w = gray.shape
    small = cv2.resize(residual, (max(1, w // block), max(1, h // block)),
                       interpolation=cv2.INTER_AREA)
    top = float(np.percentile(small, 98)) or 1.0
    level = np.clip(small / top, 0.0, 1.0)

    stops = [0.0, 0.5, 1.0]
    colours = np.array([[14, 79, 74], [241, 238, 232], [255, 111, 94]], np.float32)
    heat = np.dstack([np.interp(level, stops, colours[:, c]) for c in range(3)])

    return cv2.resize(heat.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
