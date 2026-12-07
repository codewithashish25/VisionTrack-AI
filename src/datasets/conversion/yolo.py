"""Export prepared canonical datasets to an Ultralytics YOLO dataset folder.

Layout written:
  <out>/images/{train,val,test}/<name>.jpg
  <out>/labels/{train,val,test}/<name>.txt   "class_id xc yc w h" normalised to [0, 1]
  <out>/data.yaml                            no `path` key, so Ultralytics resolves
                                             splits relative to this file (portable)
  <out>/export.json                          provenance and per-split counts
"""

from __future__ import annotations

import json
import os
import shutil
from collections import Counter
from pathlib import Path

import yaml

from src.datasets.canonical import CanonicalAnnotation, read_manifest, read_records
from src.datasets.taxonomy import Taxonomy


class LeakageError(ValueError):
    """Raised when the same source image appears in more than one split."""


def to_yolo_line(ann: CanonicalAnnotation, width: int, height: int) -> str:
    x1, y1, x2, y2 = ann.bbox_xyxy
    xc = (x1 + x2) / 2.0 / width
    yc = (y1 + y2) / 2.0 / height
    bw = (x2 - x1) / width
    bh = (y2 - y1) / height
    vals = [min(1.0, max(0.0, v)) for v in (xc, yc, bw, bh)]
    return f"{ann.class_id} " + " ".join(f"{v:.6f}" for v in vals)


def _place(src: Path, dst: Path, mode: str) -> None:
    if dst.exists():
        return
    if mode == "copy":
        shutil.copy2(src, dst)
    elif mode == "hardlink":
        os.link(src, dst)
    elif mode == "symlink":
        dst.symlink_to(src.resolve())
    else:
        raise ValueError(f"unknown link mode: {mode}")


def export_yolo(
    splits: dict[str, Path],
    out_dir: str | Path,
    taxonomy: Taxonomy,
    link_mode: str = "copy",
    images_roots: dict[str, Path] | None = None,
) -> dict:
    """Export {split_name: prepared_dir} to YOLO format. Returns the export summary."""
    out = Path(out_dir)
    images_roots = images_roots or {}
    seen: dict[str, str] = {}
    summary: dict = {"taxonomy_version": taxonomy.version, "names": taxonomy.names, "splits": {}}

    for split, prep_dir in splits.items():
        prep_dir = Path(prep_dir)
        manifest = read_manifest(prep_dir / "manifest.json")
        if manifest["taxonomy_version"] != taxonomy.version:
            raise ValueError(
                f"{prep_dir}: taxonomy {manifest['taxonomy_version']} != {taxonomy.version}"
            )
        root = Path(images_roots.get(split) or manifest["images_root"])
        img_dir, lab_dir = out / "images" / split, out / "labels" / split
        img_dir.mkdir(parents=True, exist_ok=True)
        lab_dir.mkdir(parents=True, exist_ok=True)

        n_img, n_box, per_class = 0, 0, Counter()
        for rec in read_records(prep_dir / "records.jsonl"):
            if rec.image_id in seen and seen[rec.image_id] != split:
                raise LeakageError(f"{rec.image_id} is in both '{seen[rec.image_id]}' and '{split}'")
            seen[rec.image_id] = split
            src = root / rec.image_path
            stem = f"{rec.source_dataset}__{Path(rec.image_path).stem}"
            _place(src, img_dir / f"{stem}{Path(rec.image_path).suffix.lower()}", link_mode)
            lines = [to_yolo_line(a, rec.width, rec.height) for a in rec.annotations]
            (lab_dir / f"{stem}.txt").write_text(
                "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8"
            )
            n_img += 1
            n_box += len(lines)
            per_class.update(a.class_name for a in rec.annotations)

        summary["splits"][split] = {
            "source": manifest["name"],
            "source_dataset": manifest["source_dataset"],
            "records_sha256": manifest.get("records_sha256"),
            "images": n_img,
            "boxes": n_box,
            "per_class": dict(sorted(per_class.items())),
        }

    data_yaml = {split: f"images/{split}" for split in splits}
    data_yaml["names"] = {i: n for i, n in enumerate(taxonomy.names)}
    (out / "data.yaml").write_text(yaml.safe_dump(data_yaml, sort_keys=False), encoding="utf-8")
    (out / "export.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary
