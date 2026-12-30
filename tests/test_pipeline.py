"""End-to-end checks of analyze_image on real files."""

import os
import sys

import cv2
import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from main import analyze_image


def sample(*parts):
    return os.path.join(ROOT, "dataset", *parts)


def test_authentic_sample_is_not_flagged():
    assert analyze_image(sample("authentic", "scene_a.jpg"))["verdict"] == "AUTHENTIC"


def test_copy_move_sample_is_tampered():
    result = analyze_image(sample("tampered", "bricks_copymove.jpg"))
    assert result["verdict"] == "TAMPERED"
    assert result["reasons"]


def test_png_is_processed(tmp_path):
    path = str(tmp_path / "scene.png")
    cv2.imwrite(path, cv2.imread(sample("authentic", "scene_a.jpg")))
    assert analyze_image(path)["verdict"] in ("AUTHENTIC", "REVIEW", "TAMPERED")


def test_corrupt_file_raises(tmp_path):
    path = tmp_path / "broken.jpg"
    path.write_bytes(b"this is not an image")
    with pytest.raises(Exception):
        analyze_image(str(path))


def test_very_large_image_finishes(tmp_path):
    path = str(tmp_path / "large.jpg")
    image = np.zeros((4200, 4200, 3), dtype=np.uint8)
    cv2.circle(image, (2100, 2100), 500, (255, 200, 150), -1)
    cv2.imwrite(path, image)
    assert analyze_image(path)["original"].shape[:2] == (4200, 4200)
