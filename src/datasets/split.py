"""Deterministic hold-out splits of a prepared dataset.

COCO and BDD100K do not publish test labels, so the project uses the official
`val` split as the held-out test set and carves a validation set out of
`train` with this module (see docs/dataset_notes/split_policy.md).
"""

from __future__ import annotations

import random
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


def split_records(
    records: list[CanonicalImage], holdout_fraction: float, seed: int
) -> tuple[list[CanonicalImage], list[CanonicalImage]]:
    """Return (keep, holdout). Same inputs always give the same split."""
    if not 0.0 < holdout_fraction < 1.0:
        raise ValueError("holdout_fraction must be between 0 and 1")
    ordered = sorted(records, key=lambda r: r.image_id)
    random.Random(seed).shuffle(ordered)
    n_hold = max(1, int(round(len(ordered) * holdout_fraction)))
    hold = sorted(ordered[:n_hold], key=lambda r: r.image_id)
    keep = sorted(ordered[n_hold:], key=lambda r: r.image_id)
    return keep, hold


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
    holdout_fraction: float, seed: int,
) -> tuple[int, int]:
    prep_dir = Path(prep_dir)
    parent = read_manifest(prep_dir / "manifest.json")
    keep, hold = split_records(list(read_records(prep_dir / "records.jsonl")), holdout_fraction, seed)
    for out, recs, role in ((Path(keep_dir), keep, "keep"), (Path(holdout_dir), hold, "holdout")):
        out.mkdir(parents=True, exist_ok=True)
        write_records(out / "records.jsonl", recs)
        m = {k: v for k, v in parent.items() if k != "stats"}
        m.update(
            name=out.name,
            derived_from={"name": parent["name"], "records_sha256": parent.get("records_sha256"),
                          "role": role, "holdout_fraction": holdout_fraction, "seed": seed},
            split_counts=_counts(recs),
            records_sha256=sha256_file(out / "records.jsonl"),
        )
        write_manifest(out / "manifest.json", m)
    return len(keep), len(hold)
