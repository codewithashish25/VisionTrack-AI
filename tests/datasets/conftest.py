"""Tiny synthetic COCO / BDD100K fixtures (fake data, for unit tests only)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from src.datasets.taxonomy import load_taxonomy


@pytest.fixture
def taxonomy():
    return load_taxonomy()


def _img(path: Path, size: tuple[int, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, "gray").save(path)


@pytest.fixture
def coco_files(tmp_path: Path) -> tuple[Path, Path]:
    images = tmp_path / "coco_images"
    _img(images / "1.jpg", (100, 50))
    _img(images / "2.jpg", (100, 50))
    _img(images / "3.jpg", (100, 50))  # only a dog -> no target objects
    (images / "4.jpg").write_bytes(b"not an image")
    data = {
        "images": [
            {"id": 1, "file_name": "1.jpg", "width": 100, "height": 50},
            {"id": 2, "file_name": "2.jpg", "width": 100, "height": 50},
            {"id": 3, "file_name": "3.jpg", "width": 100, "height": 50},
            {"id": 4, "file_name": "4.jpg", "width": 100, "height": 50},
            {"id": 5, "file_name": "missing.jpg", "width": 100, "height": 50},
        ],
        "categories": [
            {"id": 1, "name": "person"}, {"id": 3, "name": "car"},
            {"id": 18, "name": "dog"},
        ],
        "annotations": [
            {"id": 10, "image_id": 1, "category_id": 1, "bbox": [10, 5, 20, 30], "iscrowd": 0},
            {"id": 11, "image_id": 1, "category_id": 3, "bbox": [90, 40, 30, 30], "iscrowd": 0},  # clipped
            {"id": 12, "image_id": 1, "category_id": 18, "bbox": [0, 0, 5, 5], "iscrowd": 0},   # excluded
            {"id": 13, "image_id": 2, "category_id": 1, "bbox": [0, 0, 100, 50], "iscrowd": 1},  # crowd
            {"id": 14, "image_id": 2, "category_id": 3, "bbox": [5, 5, 0, 10], "iscrowd": 0},   # zero width
            {"id": 15, "image_id": 2, "category_id": 3, "bbox": [40, 10, 10, 10], "iscrowd": 0},
            {"id": 16, "image_id": 3, "category_id": 18, "bbox": [1, 1, 5, 5], "iscrowd": 0},
            {"id": 17, "image_id": 4, "category_id": 1, "bbox": [1, 1, 5, 5], "iscrowd": 0},
            {"id": 18, "image_id": 5, "category_id": 1, "bbox": [1, 1, 5, 5], "iscrowd": 0},
        ],
    }
    ann = tmp_path / "instances_fake.json"
    ann.write_text(json.dumps(data))
    return ann, images


@pytest.fixture
def bdd_files(tmp_path: Path) -> tuple[Path, Path]:
    images = tmp_path / "bdd_images"
    _img(images / "a.jpg", (128, 72))
    frames = [
        {
            "name": "a.jpg",
            "attributes": {"weather": "clear"},
            "labels": [
                {"id": "1", "category": "pedestrian", "box2d": {"x1": 10, "y1": 10, "x2": 19, "y2": 29}},
                {"id": "2", "category": "rider", "box2d": {"x1": 30, "y1": 10, "x2": 39, "y2": 29}},
                {"id": "3", "category": "traffic sign", "box2d": {"x1": 50, "y1": 5, "x2": 55, "y2": 9}},
                {"id": "4", "category": "car", "box2d": {"x1": 100, "y1": 40, "x2": 127, "y2": 71}},
                {"id": "5", "category": "drivable area", "poly2d": []},
            ],
        }
    ]
    ann = tmp_path / "det_fake.json"
    ann.write_text(json.dumps(frames))
    return ann, images
