"""
forensics.py - Extra inspection views: JPEG ghosts, luminance gradient and
embedded-thumbnail comparison.

These are aids for a person looking at the image. None of them changes the
verdict.
"""

import io

import cv2
import numpy as np
from PIL import ExifTags, Image, ImageOps

GHOST_QUALITIES = tuple(range(50, 96, 5))


def _ramp(level: np.ndarray) -> np.ndarray:
    """Map values in [0, 1] to teal -> cream -> coral."""
    colours = np.array([[14, 79, 74], [241, 238, 232], [255, 111, 94]], np.float32)
    return np.dstack([np.interp(level, [0, 0.5, 1], colours[:, c]) for c in range(3)]).astype(np.uint8)


def jpeg_ghosts(image_rgb: np.ndarray, qualities=GHOST_QUALITIES, block: int = 16) -> dict:
    """
    Re-save at several JPEG qualities and map the difference for each.

    An area saved earlier at one of these qualities changes less at that
    quality than its surroundings, showing up as a teal "ghost" (Farid, 2009).

    Returns {quality: RGB heatmap}.
    """
    original = image_rgb.astype(np.float32)
    h, w = image_rgb.shape[:2]
    errors = []
    for quality in qualities:
        buffer = io.BytesIO()
        Image.fromarray(image_rgb).save(buffer, "JPEG", quality=int(quality))
        resaved = np.asarray(Image.open(buffer).convert("RGB"), np.float32)
        error = ((original - resaved) ** 2).mean(axis=2)
        errors.append(cv2.blur(error, (block, block)))

    stack = np.stack(errors)
    low, high = stack.min(axis=0), stack.max(axis=0)
    scaled = (stack - low) / np.maximum(high - low, 1e-6)
    size = (min(w, 900), max(1, round(h * min(w, 900) / w)))
    return {q: _ramp(cv2.resize(level, size, interpolation=cv2.INTER_AREA))
            for q, level in zip(qualities, scaled)}


def luminance_gradient(image_rgb: np.ndarray) -> np.ndarray:
    """
    Colour each pixel by the direction of its brightness change.

    Pasted objects often show lighting that runs differently from the scene.
    """
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    dx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    strength = np.hypot(dx, dy)
    top = float(np.percentile(strength, 99)) or 1.0
    unit = np.maximum(strength, 1e-6)
    red = 127.5 + 127.5 * dx / unit * np.clip(strength / top, 0, 1)
    green = 127.5 + 127.5 * dy / unit * np.clip(strength / top, 0, 1)
    blue = 255 * np.clip(strength / top, 0, 1)
    return np.dstack([red, green, blue]).astype(np.uint8)


def thumbnail_check(data: bytes, limit: float = 18.0) -> dict:
    """
    Compare the EXIF thumbnail with the picture itself.

    Some editors change the picture and leave the old thumbnail behind.
    Returns {"thumbnail": RGB array or None, "difference": float or None,
    "mismatch": bool}.
    """
    nothing = {"thumbnail": None, "difference": None, "mismatch": False}
    try:
        with Image.open(io.BytesIO(data)) as img:
            raw = img.info.get("exif", b"")
            ifd = img.getexif().get_ifd(ExifTags.IFD.IFD1)
            offset, length = ifd.get(513), ifd.get(514)
            if not (raw and offset and length):
                return nothing
            # Offsets count from the TIFF header, after the "Exif\0\0" prefix
            start = offset + (6 if raw.startswith(b"Exif\0\0") else 0)
            with Image.open(io.BytesIO(raw[start:start + length])) as thumb_file:
                thumb = thumb_file.convert("RGB")
            full = ImageOps.exif_transpose(img).convert("RGB")
            if img.getexif().get(274) in (5, 6, 7, 8) and thumb.width > thumb.height and full.height > full.width:
                thumb = thumb.transpose(Image.Transpose.ROTATE_270)
    except Exception:
        return nothing

    reference = full.resize(thumb.size)
    difference = float(np.mean(np.abs(np.asarray(thumb, np.float32) - np.asarray(reference, np.float32))))
    return {"thumbnail": np.asarray(thumb), "difference": round(difference, 1),
            "mismatch": difference > limit}
