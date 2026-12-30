"""
metadata.py - Read file and EXIF metadata and point out editing traces.

Metadata is easy to strip or forge, so these notes are context for a person
and never change the verdict.
"""

import hashlib
import io

from PIL import ExifTags, Image

EDITORS = ("photoshop", "gimp", "lightroom", "snapseed", "pixlr", "canva",
           "affinity", "paint.net", "picsart", "facetune")


def _coordinates(gps: dict) -> str:
    """Decimal "lat, lon" from the EXIF GPS block, or "" if absent or broken."""
    try:
        values = []
        for ref_tag, value_tag, negative in ((1, 2, "S"), (3, 4, "W")):
            degrees, minutes, seconds = (float(v) for v in gps[value_tag])
            number = degrees + minutes / 60 + seconds / 3600
            values.append(-number if str(gps.get(ref_tag, "")).upper() == negative else number)
        return f"{values[0]:.5f}, {values[1]:.5f}"
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return ""


def sha256_of(data: bytes) -> str:
    """Fingerprint of the exact bytes analysed."""
    return hashlib.sha256(data).hexdigest()


def read_metadata(data: bytes) -> dict:
    """
    Return {"info": {...}, "exif": {...}, "notes": [...]} for image bytes.
    """
    with Image.open(io.BytesIO(data)) as img:
        info = {
            "Format": img.format or "unknown",
            "Width": img.width,
            "Height": img.height,
            "Colour mode": img.mode,
            "File size (KB)": round(len(data) / 1024, 1),
        }
        raw = img.getexif()
        tags = dict(raw)
        tags.update(raw.get_ifd(ExifTags.IFD.Exif))
        gps = _coordinates(raw.get_ifd(ExifTags.IFD.GPSInfo))

    exif = {}
    for tag_id, value in tags.items():
        name = ExifTags.TAGS.get(tag_id, str(tag_id))
        if isinstance(value, bytes) or name in ("ExifOffset", "GPSInfo"):
            continue
        exif[name] = str(value)[:200]

    if gps:
        exif["GPS position"] = gps

    notes = []
    if gps:
        notes.append("The file records where it was taken. Reports include this position.")
    software = exif.get("Software", "")
    if any(editor in software.lower() for editor in EDITORS):
        notes.append(f"Saved by editing software: {software}.")
    taken, changed = exif.get("DateTimeOriginal"), exif.get("DateTime")
    if taken and changed and taken != changed:
        notes.append(f"File date ({changed}) differs from capture date ({taken}).")
    if not exif:
        notes.append("No EXIF data. Common for screenshots, messaging apps and edited exports.")

    return {"info": info, "exif": exif, "notes": notes}
