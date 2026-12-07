"""COCO 2017 instances JSON -> RawImage entries.

Source format (verified on instances_val2017.json, 2026-12-07):
  images[]:      id, file_name, width, height, coco_url, ...
  annotations[]: id, image_id, category_id, bbox [x, y, w, h] (pixels), iscrowd
  categories[]:  id, name, supercategory
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from src.datasets.adapters.base import RawAnnotation, RawImage


def load_coco(annotations_json: str | Path) -> tuple[list[RawImage], dict[int, str]]:
    """Parse a COCO instances file. Returns (images, category_id -> name)."""
    data = json.loads(Path(annotations_json).read_text(encoding="utf-8"))
    categories = {int(c["id"]): str(c["name"]) for c in data["categories"]}

    anns_by_image: dict[int, list[RawAnnotation]] = defaultdict(list)
    for a in data["annotations"]:
        x, y, w, h = (float(v) for v in a["bbox"])
        anns_by_image[int(a["image_id"])].append(
            RawAnnotation(
                source_label=categories[int(a["category_id"])],
                bbox_xyxy=(x, y, x + w, y + h),
                source_annotation_id=str(a["id"]),
                is_crowd=bool(a.get("iscrowd", 0)),
            )
        )

    images = [
        RawImage(
            source_image_id=f"coco:{img['id']}",
            file_name=str(img["file_name"]),
            width=int(img["width"]),
            height=int(img["height"]),
            url=img.get("coco_url"),
            annotations=anns_by_image.get(int(img["id"]), []),
        )
        for img in data["images"]
    ]
    return images, categories
