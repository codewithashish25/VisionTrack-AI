"""Inspect a source annotation file before mapping (no images needed).

Answers: which source labels really exist, how often, and how each one is
treated by the current class_map.yaml. Use this to verify a mapping before
changing its status to `verified`.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from src.datasets.adapters.base import RawImage
from src.datasets.taxonomy import Taxonomy


def audit_source(
    raw_images: list[RawImage], taxonomy: Taxonomy, dataset: str, source_file: str | Path,
    extra_notes: list[str] | None = None,
) -> str:
    mapping = taxonomy.mapping_for(dataset)
    ann, img, crowd = Counter(), Counter(), Counter()
    for r in raw_images:
        ann.update(a.source_label for a in r.annotations)
        img.update({a.source_label for a in r.annotations})
        crowd.update(a.source_label for a in r.annotations if a.is_crowd)
    sizes = Counter((r.width, r.height) for r in raw_images if r.width)

    lines = [
        f"# Source audit: {dataset}",
        "",
        f"- File: `{Path(source_file).name}`",
        f"- Images: {len(raw_images)}; annotations with boxes: {sum(ann.values())}; "
        f"images with no boxes: {sum(1 for r in raw_images if not r.annotations)}",
        f"- Mapping status in class_map.yaml: **{mapping.status}** (taxonomy {taxonomy.version})",
    ]
    if sizes:
        top = ", ".join(f"{w}x{h} ({n})" for (w, h), n in sizes.most_common(3))
        lines.append(f"- Most common declared image sizes: {top}")
    lines += extra_notes or []
    lines += [
        "",
        "| Source label | Annotations | Images | Crowd | Current treatment |",
        "|---|---:|---:|---:|---|",
    ]
    for label, n in ann.most_common():
        target = mapping.mappings.get(label)
        treat = f"-> {target}" if target else "excluded"
        lines.append(f"| {label} | {n} | {img[label]} | {crowd[label]} | {treat} |")

    missing = sorted(set(mapping.mappings) - set(ann))
    lines.append("")
    if missing:
        lines.append(
            f"**Warning:** mapped labels not found in this file: {', '.join(missing)}. "
            "Check the label names before training."
        )
    else:
        lines.append("Every mapped source label occurs in this file.")
    lines.append("")
    return "\n".join(lines)
