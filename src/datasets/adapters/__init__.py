"""Source-specific dataset adapters."""

from __future__ import annotations

from pathlib import Path

from src.datasets.adapters.base import RawAnnotation, RawImage

SUPPORTED = ("coco", "bdd100k")


def load_source(dataset: str, path: str | Path) -> tuple[list[RawImage], list[str]]:
    """Parse a source annotation file. Returns (raw_images, audit notes)."""
    if dataset == "coco":
        from src.datasets.adapters.coco import load_coco

        images, cats = load_coco(path)
        return images, [f"- Categories in file: {len(cats)}"]
    if dataset == "bdd100k":
        from src.datasets.adapters.bdd100k import load_bdd100k

        images, no_box = load_bdd100k(path)
        return images, [f"- Labels without box2d (skipped): {no_box}"]
    raise ValueError(f"unsupported dataset '{dataset}' (supported: {', '.join(SUPPORTED)})")


__all__ = ["RawAnnotation", "RawImage", "SUPPORTED", "load_source"]
