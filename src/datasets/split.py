"""Deterministic hold-out splits of a prepared dataset.

COCO and BDD100K do not publish test labels, so the project uses the official
`val` split as the held-out test set and carves a validation set out of
`train` with this module (see docs/dataset_notes/split_policy.md).
"""

from __future__ import annotations

import random
from typing import Callable
from collections import Counter
from pathlib import Path

from src.datasets.canonical import (
    CanonicalImage,
    read_manifest,
    read_records,
    write_manifest,
    write_records,
)
from src.datasets.prepare import sha256_file


def bdd100k_drive(record: CanonicalImage) -> str:
    """BDD100K image names are <drive>-<clip>; clips of one drive look alike."""
    return record.image_id.split(":", 1)[1].split("-", 1)[0]


# Group keys for split_records(group_by=...). Images sharing a key always land
# on the same side of the split, so near-duplicate frames cannot leak.
GROUPERS: dict[str, Callable[[CanonicalImage], str]] = {
    "image": lambda r: r.image_id,
    "bdd100k_drive": bdd100k_drive,
}


def split_records(
    records: list[CanonicalImage], holdout_fraction: float, seed: int,
    group_by: str = "image",
) -> tuple[list[CanonicalImage], list[CanonicalImage]]:
    """Return (keep, holdout). Same inputs always give the same split.

    Whole groups are held out (see GROUPERS) until the hold-out reaches
    `holdout_fraction` of the images; with the default "image" grouping this
    is a plain image-level split.
    """
    if not 0.0 < holdout_fraction < 1.0:
        raise ValueError("holdout_fraction must be between 0 and 1")
    key = GROUPERS[group_by]
    groups: dict[str, list[CanonicalImage]] = {}
    for r in sorted(records, key=lambda r: r.image_id):
        groups.setdefault(key(r), []).append(r)
    order = sorted(groups)
    random.Random(seed).shuffle(order)

    target = max(1, int(round(len(records) * holdout_fraction)))
    hold: list[CanonicalImage] = []
    keep: list[CanonicalImage] = []
    for g in order:
        (hold if len(hold) < target else keep).extend(groups[g])
    return sorted(keep, key=lambda r: r.image_id), sorted(hold, key=lambda r: r.image_id)


def _counts(records: list[CanonicalImage]) -> dict:
    ann, img = Counter(), Counter()
    for r in records:
        ann.update(a.class_name for a in r.annotations)
        img.update({a.class_name for a in r.annotations})
    return {
        "images": len(records),
        "annotations": sum(ann.values()),
        "class_annotations": dict(sorted(ann.items())),
        "class_images": dict(sorted(img.items())),
    }


def split_prepared(
    prep_dir: str | Path, keep_dir: str | Path, holdout_dir: str | Path,
    holdout_fraction: float, seed: int, group_by: str = "image",
) -> tuple[int, int]:
    prep_dir = Path(prep_dir)
    parent = read_manifest(prep_dir / "manifest.json")
    keep, hold = split_records(list(read_records(prep_dir / "records.jsonl")), holdout_fraction, seed, group_by)
    for out, recs, role in ((Path(keep_dir), keep, "keep"), (Path(holdout_dir), hold, "holdout")):
        out.mkdir(parents=True, exist_ok=True)
        write_records(out / "records.jsonl", recs)
        m = {k: v for k, v in parent.items() if k != "stats"}
        m.update(
            name=out.name,
            derived_from={"name": parent["name"], "records_sha256": parent.get("records_sha256"),
                          "role": role, "holdout_fraction": holdout_fraction, "seed": seed,
                          "group_by": group_by},
            split_counts=_counts(recs),
            records_sha256=sha256_file(out / "records.jsonl"),
        )
        write_manifest(out / "manifest.json", m)
    return len(keep), len(hold)
