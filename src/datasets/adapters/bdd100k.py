"""BDD100K detection labels -> RawImage entries.

Two layouts are accepted, both verified against real files:

1. 2018 release, one JSON per image (what the official download server
   currently serves as `bdd100k_labels.zip`; checked 2026-12-14). Pass the
   folder, e.g. `.../100k/val`:
     { "name": "c3fd58b6-04bcbef3", "attributes": {weather, scene, timeofday},
       "frames": [ { "timestamp": 10000, "objects": [
           { "category": "car", "id": 0, "attributes": {...},
             "box2d": {"x1": .., "y1": .., "x2": .., "y2": ..} }, ... ] } ] }
   `name` has no extension; the image is `<name>.jpg`. Categories in this
   release: car, person, rider, bus, truck, bike, motor, train,
   traffic light, traffic sign. Objects without box2d (lanes, drivable
   area) are skipped and counted.

2. A single JSON list of frames (2020 det_20 `det_train.json`, or the 2018
   combined `bdd100k_labels_images_train.json`), each with `name` and
   `labels` of the same shape.

Scalabel box2d is pixel-inclusive (the box contains the pixel at x2, y2), so
the exclusive xyxy box is (x1, y1, x2 + 1, y2 + 1); the 2018 coordinates are
sub-pixel floats, so this is at most a 1 px difference.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.datasets.adapters.base import RawAnnotation, RawImage


def _frames(path: Path) -> list[dict]:
    """Normalise either layout to a list of {name, labels, size?} dicts."""
    if path.is_dir():
        frames = []
        for p in sorted(path.glob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            objects = []
            for fr in d.get("frames") or []:
                objects.extend(fr.get("objects") or [])
            name = str(d.get("name") or p.stem)
            if not Path(name).suffix:
                name += ".jpg"
            frames.append({"name": name, "labels": objects, "attributes": d.get("attributes")})
        return frames
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "frames" in data:  # Scalabel dataset wrapper
        data = data["frames"]
    return data


def load_bdd100k(labels: str | Path) -> tuple[list[RawImage], int]:
    """Parse BDD100K detection labels (a per-image folder or one JSON file).

    Returns (images, labels_without_box2d). Image sizes come from the frame's
    optional `size` field, otherwise they are read from the image file later.
    """
    images: list[RawImage] = []
    no_box = 0
    for frame in _frames(Path(labels)):
        anns: list[RawAnnotation] = []
        for lab in frame.get("labels") or []:
            box = lab.get("box2d")
            if not box:
                no_box += 1
                continue
            anns.append(
                RawAnnotation(
                    source_label=str(lab["category"]),
                    bbox_xyxy=(
                        float(box["x1"]),
                        float(box["y1"]),
                        float(box["x2"]) + 1.0,
                        float(box["y2"]) + 1.0,
                    ),
                    source_annotation_id=str(lab["id"]) if "id" in lab else None,
                    is_crowd=bool((lab.get("attributes") or {}).get("crowd", False)),
                )
            )
        size = frame.get("size") or {}
        name = str(frame["name"])
        images.append(
            RawImage(
                source_image_id=f"bdd100k:{Path(name).stem}",
                file_name=name,
                width=int(size["width"]) if "width" in size else None,
                height=int(size["height"]) if "height" in size else None,
                annotations=anns,
            )
        )
    return images, no_box
