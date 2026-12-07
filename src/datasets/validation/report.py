"""Render a prepared dataset's manifest as a Markdown validation report."""

from __future__ import annotations

from typing import Any


def _table(rows: list[tuple[str, Any]], head: tuple[str, str]) -> str:
    lines = [f"| {head[0]} | {head[1]} |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in rows]
    return "\n".join(lines)


def render_report(m: dict[str, Any]) -> str:
    s = m["stats"]
    sel = m["selection"]
    parts = [
        f"# Dataset report: {m['name']}",
        "",
        f"- Source: **{m['source_dataset']}**, split `{m['source_split']}`",
        f"- Annotation file: `{m['source_annotation_file']}` (sha256 `{m['source_annotation_sha256'][:16]}…`)",
        f"- Taxonomy version: {m['taxonomy_version']}; mapping status: **{m['mapping_status']}**",
        f"- Selection: max_images={sel['max_images']}, seed={sel['seed']}, "
        f"background_fraction={sel['background_fraction']}, image checks={sel['check_images']}",
        f"- Created: {m['created_at']}; code commit: `{m.get('code_commit') or 'unknown'}`",
        "",
        "## Images",
        "",
        _table(
            [
                ("In source file", s["images_in_source"]),
                ("Selected for checking", s["images_considered"]),
                ("Kept", s["images_kept"]),
                ("Missing file", s["images_missing"]),
                ("Unreadable / corrupt", s["images_unreadable"]),
                ("Size differs from annotation", s["images_size_mismatch"]),
                ("Dropped: no valid target boxes left", s["images_without_targets"]),
                ("Duplicate image ids", s["duplicate_image_ids"]),
            ],
            ("Check", "Count"),
        ),
        "",
        "## Annotations",
        "",
        _table(
            [
                ("In source file (all images)", s["annotations_in_source"]),
                ("Kept", s["annotations_kept"]),
                ("Crowd regions skipped", s["crowd_skipped"]),
                ("Boxes clipped to image bounds", s["boxes_clipped"]),
            ]
            + [(f"Invalid box: {k}", v) for k, v in s["invalid_boxes"].items()],
            ("Check", "Count"),
        ),
        "",
        "## Per-class counts (kept)",
        "",
        "| Class | Annotations | Images |",
        "|---|---:|---:|",
    ]
    classes = sorted(set(m["mappings"].values()), key=lambda n: -s["class_annotations"].get(n, 0))
    for name in classes:
        parts.append(f"| {name} | {s['class_annotations'].get(name, 0)} | {s['class_images'].get(name, 0)} |")
    parts += [
        "",
        "## Source labels mapped",
        "",
        "| Source label | Unified class |",
        "|---|---|",
    ]
    parts += [f"| {k} | {v} |" for k, v in m["mappings"].items()]
    parts += ["", "## Excluded source labels (in kept images)", ""]
    if s["excluded_labels"]:
        ranked = sorted(s["excluded_labels"].items(), key=lambda kv: -kv[1])
        rows = ranked[:15]
        if len(ranked) > 15:
            rest = ranked[15:]
            rows.append((f"{len(rest)} other labels", sum(v for _, v in rest)))
        parts.append(_table(rows, ("Source label", "Annotations")))
        parts.append("\nFull counts are in manifest.json under stats.excluded_labels.")
    else:
        parts.append("None.")
    parts.append("")
    return "\n".join(parts)
