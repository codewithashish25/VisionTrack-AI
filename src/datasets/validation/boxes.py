"""Bounding-box sanitising and per-import statistics."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

# Boxes narrower or shorter than this (pixels, after clipping) are dropped.
MIN_BOX_SIDE_PX = 1.0


@dataclass
class ImportStats:
    """Counts every reason an image or annotation was kept or dropped."""

    images_in_source: int = 0
    images_considered: int = 0
    images_kept: int = 0
    images_missing: int = 0
    images_unreadable: int = 0
    images_size_mismatch: int = 0
    images_without_targets: int = 0
    duplicate_image_ids: int = 0
    annotations_in_source: int = 0
    annotations_kept: int = 0
    crowd_skipped: int = 0
    boxes_clipped: int = 0
    excluded_labels: Counter = field(default_factory=Counter)
    invalid_boxes: Counter = field(default_factory=Counter)
    class_annotations: Counter = field(default_factory=Counter)
    class_images: Counter = field(default_factory=Counter)

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in self.__dict__.items():
            out[k] = dict(sorted(v.items())) if isinstance(v, Counter) else v
        return out


def sanitize_box(
    x1: float, y1: float, x2: float, y2: float, width: int, height: int
) -> tuple[list[float] | None, str | None, bool]:
    """Validate an absolute xyxy box against the image size.

    Returns (box, reason, clipped). `box` is None when the box is unusable and
    `reason` says why. Boxes partly outside the image are clipped to it.
    """
    vals = (x1, y1, x2, y2)
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in vals):
        return None, "non_finite", False
    if x2 <= x1 or y2 <= y1:
        return None, "non_positive_size", False

    cx1, cy1 = max(0.0, float(x1)), max(0.0, float(y1))
    cx2, cy2 = min(float(width), float(x2)), min(float(height), float(y2))
    clipped = (cx1, cy1, cx2, cy2) != tuple(float(v) for v in vals)
    if cx2 <= cx1 or cy2 <= cy1:
        return None, "outside_image", clipped
    if (cx2 - cx1) < MIN_BOX_SIDE_PX or (cy2 - cy1) < MIN_BOX_SIDE_PX:
        return None, "too_small", clipped
    return [cx1, cy1, cx2, cy2], None, clipped
