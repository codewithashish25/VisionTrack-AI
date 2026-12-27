"""Turn adapter output into a validated canonical dataset (records + manifest + report)."""

from __future__ import annotations

import hashlib
import platform
import random
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image

from src.datasets.adapters.base import RawImage
from src.datasets.canonical import (
    CanonicalAnnotation,
    CanonicalImage,
    write_manifest,
    write_records,
)
from src.datasets.download import download_files
from src.datasets.taxonomy import Taxonomy
from src.datasets.validation.boxes import ImportStats, sanitize_box
from src.datasets.validation.report import render_report


@dataclass
class PrepareOptions:
    dataset: str
    split: str
    images_root: Path
    max_images: int | None = None  # None = every image with a target object
    seed: int = 0
    background_fraction: float = 0.0  # extra images with no target objects, as a fraction of positives
    check_images: bool = True  # open every selected image to confirm it exists and decodes
    download_missing: bool = False  # fetch missing images from the source URL (COCO only)


def sha256_file(path: str | Path) -> str:
    """sha256 of a file, or of a folder of label files (each file's relative
    path and bytes, in sorted order, so the same folder always hashes the same)."""
    path = Path(path)
    h = hashlib.sha256()
    files = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
    for p in files:
        if path.is_dir():
            h.update(p.relative_to(path).as_posix().encode() + b"\0")
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def _git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True,
            cwd=Path(__file__).resolve().parent,
        )
        return out.stdout.strip()
    except Exception:
        return None


def _image_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) or None if the file cannot be decoded."""
    try:
        with Image.open(path) as im:
            size = im.size
            im.verify()
        return size
    except Exception:
        return None


def build_records(
    raw_images: list[RawImage], taxonomy: Taxonomy, opts: PrepareOptions
) -> tuple[list[CanonicalImage], ImportStats]:
    """Map labels, select a reproducible subset, check images and boxes."""
    mapping = taxonomy.mapping_for(opts.dataset)
    stats = ImportStats(images_in_source=len(raw_images))
    stats.annotations_in_source = sum(len(r.annotations) for r in raw_images)

    seen: set[str] = set()
    unique: list[RawImage] = []
    for r in raw_images:
        if r.source_image_id in seen:
            stats.duplicate_image_ids += 1
            continue
        seen.add(r.source_image_id)
        unique.append(r)

    def has_target(r: RawImage) -> bool:
        return any(
            a.source_label in mapping.mappings and not (a.is_crowd and mapping.skip_crowd)
            for a in r.annotations
        )

    positives = sorted((r for r in unique if has_target(r)), key=lambda r: r.source_image_id)
    negatives = sorted((r for r in unique if not has_target(r)), key=lambda r: r.source_image_id)
    rng = random.Random(opts.seed)
    rng.shuffle(positives)
    rng.shuffle(negatives)
    if opts.max_images is not None:
        positives = positives[: opts.max_images]
    n_background = int(round(len(positives) * opts.background_fraction))
    selected = [(r, True) for r in positives] + [(r, False) for r in negatives[:n_background]]
    stats.images_considered = len(selected)

    if opts.download_missing:
        jobs = [(r.url, opts.images_root / r.file_name) for r, _ in selected if r.url]
        errors = download_files(jobs)
        for dest, err in errors.items():
            print(f"download failed: {dest.name}: {err}")

    records: list[CanonicalImage] = []
    for raw, is_positive in selected:
        path = opts.images_root / raw.file_name
        width, height = raw.width, raw.height
        if opts.check_images:
            if not path.is_file():
                stats.images_missing += 1
                continue
            size = _image_size(path)
            if size is None:
                stats.images_unreadable += 1
                continue
            if width is not None and (width, height) != size:
                stats.images_size_mismatch += 1
                continue
            width, height = size
        elif width is None or height is None:
            raise ValueError(
                f"{raw.source_image_id}: image size unknown; run with image checks enabled"
            )

        anns: list[CanonicalAnnotation] = []
        for a in raw.annotations:
            target = taxonomy.unified(opts.dataset, a.source_label)
            if target is None:
                stats.excluded_labels[a.source_label] += 1
                continue
            if a.is_crowd and mapping.skip_crowd:
                stats.crowd_skipped += 1
                continue
            box, reason, clipped = sanitize_box(*a.bbox_xyxy, width, height)
            if box is None:
                stats.invalid_boxes[reason] += 1
                continue
            stats.boxes_clipped += int(clipped)
            anns.append(
                CanonicalAnnotation(
                    class_id=target[0],
                    class_name=target[1],
                    bbox_xyxy=[round(v, 2) for v in box],
                    source_label=a.source_label,
                    source_annotation_id=a.source_annotation_id,
                )
            )

        if is_positive and not anns:
            stats.images_without_targets += 1
            continue

        stats.images_kept += 1
        stats.annotations_kept += len(anns)
        for a in anns:
            stats.class_annotations[a.class_name] += 1
        for name in {a.class_name for a in anns}:
            stats.class_images[name] += 1
        records.append(
            CanonicalImage(
                image_id=raw.source_image_id,
                image_path=raw.file_name,
                source_dataset=opts.dataset,
                source_split=opts.split,
                width=int(width),
                height=int(height),
                annotations=anns,
            )
        )

    records.sort(key=lambda r: r.image_id)
    return records, stats


def save_prepared(
    out_dir: str | Path,
    records: list[CanonicalImage],
    stats: ImportStats,
    taxonomy: Taxonomy,
    opts: PrepareOptions,
    source_file: str | Path,
    extra: dict[str, Any] | None = None,
) -> Path:
    """Write records.jsonl, manifest.json and report.md into out_dir."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_records(out / "records.jsonl", records)
    mapping = taxonomy.mapping_for(opts.dataset)
    manifest: dict[str, Any] = {
        "name": out.name,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_dataset": opts.dataset,
        "source_split": opts.split,
        "source_annotation_file": Path(source_file).name,
        "source_annotation_sha256": sha256_file(source_file),
        "images_root": str(Path(opts.images_root).resolve()),
        "taxonomy_version": taxonomy.version,
        "mapping_status": mapping.status,
        "mappings": mapping.mappings,
        "skip_crowd": mapping.skip_crowd,
        "selection": {
            "max_images": opts.max_images,
            "seed": opts.seed,
            "background_fraction": opts.background_fraction,
            "check_images": opts.check_images,
        },
        "stats": stats.to_dict(),
        "records_file": "records.jsonl",
        "records_sha256": sha256_file(out / "records.jsonl"),
        "code_commit": _git_commit(),
        "python": platform.python_version(),
    }
    if extra:
        manifest.update(extra)
    write_manifest(out / "manifest.json", manifest)
    (out / "report.md").write_text(render_report(manifest), encoding="utf-8")
    return out
