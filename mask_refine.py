"""
mask_refine.py - Grow the copy-move mask from matched keypoints to the whole
copied region.

Keypoints only sit on corners and texture, so their hull covers part of a
patch. With the transform between the two copies known, every pixel near the
matches can be tested for "does it reappear at the other place?".
"""

import cv2
import numpy as np


def _oriented(pairs):
    """Order each pair so that all displacements point the same way."""
    out = []
    for a, b in pairs:
        dx, dy = b[0] - a[0], b[1] - a[1]
        primary = dx if abs(dx) >= abs(dy) else dy
        out.append((a, b) if primary >= 0 else (b, a))
    return np.float32([p[0] for p in out]), np.float32([p[1] for p in out])


def _side(gray, matrix, points, margin, limit):
    """Pixels near *points* that equal their mapped counterpart."""
    h, w = gray.shape
    near = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(near, cv2.convexHull(points.astype(np.int32)), 255)
    near = cv2.dilate(near, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (margin, margin)))

    mapped = cv2.warpAffine(gray, matrix, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    difference = cv2.blur(cv2.absdiff(gray, mapped), (7, 7))
    same = np.where((difference < limit) & (near > 0), 255, 0).astype(np.uint8)
    same = cv2.morphologyEx(same, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    same = cv2.morphologyEx(same, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))

    # Keep only blobs that contain a matched point
    _, labels = cv2.connectedComponents(same)
    wanted = {labels[int(min(y, h - 1)), int(min(x, w - 1))] for x, y in points} - {0}
    return np.where(np.isin(labels, list(wanted)), 255, 0).astype(np.uint8)


def refine_mask(gray: np.ndarray, pairs: list, hull_mask: np.ndarray,
                margin: int = 61, limit: int = 8) -> np.ndarray:
    """
    Return a mask covering both copies, or *hull_mask* when the transform
    cannot be estimated reliably.
    """
    if len(pairs) < 4:
        return hull_mask
    source, target = _oriented(pairs)
    matrix, inliers = cv2.estimateAffinePartial2D(source, target, method=cv2.RANSAC,
                                                  ransacReprojThreshold=3.0)
    if matrix is None or inliers is None:
        return hull_mask
    keep = inliers.ravel().astype(bool)
    if keep.sum() < 4:
        return hull_mask

    inverse = cv2.invertAffineTransform(matrix)
    grown = cv2.bitwise_or(_side(gray, matrix, source[keep], margin, limit),
                           _side(gray, inverse, target[keep], margin, limit))
    if cv2.countNonZero(grown) < 0.5 * cv2.countNonZero(hull_mask):
        return hull_mask
    return cv2.bitwise_or(grown, hull_mask)
