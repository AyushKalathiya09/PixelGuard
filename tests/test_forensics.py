"""Tests for the inspection tools, provenance checks, mask growth and evaluator."""

import io
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from credentials import read_credentials, summarise
from evaluate_folder import summarise as score
from forensics import GHOST_QUALITIES, jpeg_ghosts, luminance_gradient, thumbnail_check
from main import analyze_image
from metadata import read_metadata


def _noise(height=96, width=128):
    return np.random.default_rng(3).integers(0, 256, (height, width, 3), dtype=np.uint8)


def _jpeg(exif=None) -> bytes:
    out = io.BytesIO()
    Image.fromarray(_noise()).save(out, "JPEG", **({"exif": exif.tobytes()} if exif else {}))
    return out.getvalue()


def test_ghosts_cover_every_quality():
    views = jpeg_ghosts(_noise())
    assert set(views) == set(GHOST_QUALITIES)
    assert views[75].shape == (96, 128, 3)


def test_gradient_keeps_size():
    assert luminance_gradient(_noise()).shape == (96, 128, 3)


def test_no_thumbnail_is_not_a_mismatch():
    assert thumbnail_check(_jpeg())["mismatch"] is False


def test_gps_is_converted():
    exif = Image.Exif()
    exif[0x8825] = {1: "N", 2: (23.0, 30.0, 0.0), 3: "W", 4: (72.0, 15.0, 0.0)}
    assert read_metadata(_jpeg(exif))["exif"]["GPS position"] == "23.50000, -72.25000"


def test_plain_file_has_no_credentials():
    assert read_credentials(_jpeg(), ".jpg")["status"] == "none"
    assert read_credentials(b"x", ".bmp")["status"] == "unsupported"


def test_credential_summary_flags_ai():
    store = {"active_manifest": "m", "manifests": {"m": {
        "signature_info": {"issuer": "Test"},
        "assertions": [{"label": "c2pa.actions.v2", "data": {"actions": [
            {"action": "c2pa.created",
             "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"}]}}]}}}
    result = summarise(store, "Valid")
    assert result["issuer"] == "Test" and result["ai_generated"]


def test_copy_move_mask_covers_the_pasted_patch():
    truth = cv2.imread(os.path.join(ROOT, "dataset", "synthetic_gt", "bricks_copymove.png"), 0) > 127
    result = analyze_image(os.path.join(ROOT, "dataset", "synthetic", "bricks_copymove.jpg"))
    mask = result["final_mask"] > 127
    assert (mask & truth).sum() / truth.sum() > 0.9


def test_scoring():
    r = score(["AUTHENTIC", "REVIEW"], ["TAMPERED", "AUTHENTIC"], ("TAMPERED",))
    assert (r["tp"], r["fn"], r["fp"], r["tn"]) == (1, 1, 0, 2)
