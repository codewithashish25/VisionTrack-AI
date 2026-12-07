"""BDD100K detection labels (Scalabel format) -> RawImage entries.

Source format, from https://doc.bdd100k.com/format.html and
https://doc.scalabel.ai/format.html (not yet checked against a downloaded file):
  [ { "name": "<image file>", "attributes": {...}, "labels": [
        { "id": "...", "category": "car", "attributes": {...},
          "box2d": {"x1": .., "y1": .., "x2": .., "y2": ..} }, ... ] }, ... ]

Scalabel box2d is pixel-inclusive (the box contains the pixel at x2, y2), so
the exclusive xyxy box is (x1, y1, x2 + 1, y2 + 1). Labels without box2d
(e.g. lane or drivable-area polygons in older combined files) are skipped.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.datasets.adapters.base import RawAnnotation, RawImage


def load_bdd100k(labels_json: str | Path) -> tuple[list[RawImage], int]:
    """Parse a BDD100K detection label file.

    Returns (images, labels_without_box2d). Image sizes come from the frame's
    optional `size` field, otherwise they are read from the image file later.
    """
    frames = json.loads(Path(labels_json).read_text(encoding="utf-8"))
    if isinstance(frames, dict) and "frames" in frames:  # Scalabel dataset wrapper
        frames = frames["frames"]

    images: list[RawImage] = []
    no_box = 0
    for frame in frames:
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
