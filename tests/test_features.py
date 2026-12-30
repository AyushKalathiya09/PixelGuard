"""Tests for metadata, noise map, reports and EXIF orientation."""

import io
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import report
from main import analyze_image
from metadata import read_metadata, sha256_of
from noise import noise_map


def _jpeg(width=120, height=80, **exif_tags) -> bytes:
    pixels = np.random.default_rng(1).integers(0, 256, (height, width, 3), dtype=np.uint8)
    exif = Image.Exif()
    for tag, value in exif_tags.items():
        exif[{"orientation": 274, "software": 305}[tag]] = value
    out = io.BytesIO()
    Image.fromarray(pixels).save(out, "JPEG", exif=exif.tobytes())
    return out.getvalue()


def test_editing_software_is_noted():
    meta = read_metadata(_jpeg(software="Adobe Photoshop 25.0"))
    assert any("Photoshop" in note for note in meta["notes"])


def test_missing_exif_is_noted():
    assert any("No EXIF" in note for note in read_metadata(_jpeg())["notes"])


def test_rotated_photo_keeps_masks_aligned(tmp_path):
    path = tmp_path / "rotated.jpg"
    path.write_bytes(_jpeg(160, 100, orientation=6))
    result = analyze_image(str(path))
    assert result["original"].shape[:2] == (160, 100)
    assert result["ela_image"].shape[:2] == (160, 100)


def test_noise_map_matches_input_size():
    image = np.zeros((90, 130, 3), dtype=np.uint8)
    assert noise_map(image).shape == image.shape


def test_html_report_escapes_file_text():
    data = _jpeg(software="<script>x</script>")
    image = np.zeros((40, 40, 3), dtype=np.uint8)
    result = {"verdict": "AUTHENTIC", "reasons": [], "tampered_ratio": 0.0, "num_matches": 0,
              "original": image, "overlay": image, "ela_image": image, "cm_vis": image}
    record = report.build_record("<b>.jpg", sha256_of(data), result, {}, read_metadata(data))
    page = report.to_html(record, result)
    assert "<script>x" not in page and "<b>.jpg" not in page


def test_csv_blocks_formulas():
    assert "'=1+1.jpg" in report.to_csv([{"file": "=1+1.jpg"}])
