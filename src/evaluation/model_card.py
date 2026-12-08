"""Model handoff card (docs/implementation.md §5.3), written next to best.pt.

`model_card.json` is what Dev A needs to serve a checkpoint: class ids and
names, input size, recommended thresholds, checksum, metrics and limitations.
`model_card.md` is the same content for people.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Ultralytics' predict() default NMS IoU. Not tuned by this project.
DEFAULT_NMS_IOU = 0.7


def build_model_card(record: dict[str, Any], limitations: list[str]) -> dict[str, Any]:
    ckpt = record["checkpoints"]
    thr = record["thresholds"]
    test = record["test_metrics"]
    return {
        "model_id": f"{record['experiment_id']}-{record['name']}-{record['created_at'][:10]}",
        "checkpoint_file": Path(ckpt["best"]).name,
        "checkpoint_sha256": ckpt["best_sha256"],
        "base_model": record["model"],
        "framework": {"ultralytics": record["environment"].get("ultralytics"),
                      "torch": record["environment"].get("torch")},
        "taxonomy_version": record["taxonomy_version"],
        "classes": {str(i): n for i, n in enumerate(record["class_names"])},
        "input_size": record["config"].get("train", {}).get("imgsz", 640),
        "recommended_inference": {
            "conf": thr["confidence"],
            "iou": DEFAULT_NMS_IOU,
            "conf_selected_on": "val split, max mean-over-classes F1",
            "iou_note": "Ultralytics default; not tuned",
        },
        "test_metrics": {
            "map50": test["map50"],
            "map50_95": test["map50_95"],
            "at_recommended_conf": test["at_recommended_conf"],
            "evaluation_split": record["evaluation_split"],
            "test_images": record["data"]["test"]["images"],
        },
        "training_data": {k: {"source": v["source"], "images": v["images"], "records_sha256": v["records_sha256"]}
                          for k, v in record["data"].items()},
        "experiment": {"id": record["experiment_id"], "name": record["name"],
                       "run_record": "run_record.json (same run folder)"},
        "known_limitations": limitations,
    }


def render_model_card(card: dict[str, Any]) -> str:
    t = card["test_metrics"]
    a = t["at_recommended_conf"]
    rec = card["recommended_inference"]
    lines = [
        f"# Model card: {card['model_id']}",
        "",
        f"- Checkpoint: `{card['checkpoint_file']}` — sha256 `{card['checkpoint_sha256']}`",
        f"- Base model: {card['base_model']}; Ultralytics {card['framework']['ultralytics']}",
        f"- Taxonomy {card['taxonomy_version']}: "
        + ", ".join(f"{i}={n}" for i, n in card["classes"].items()),
        f"- Input size: {card['input_size']}",
        f"- Recommended inference: conf={rec['conf']} ({rec['conf_selected_on']}), iou={rec['iou']} ({rec['iou_note']})",
        "",
        "## Test metrics",
        "",
        f"- Split: {t['evaluation_split']}; {t['test_images']} images",
        f"- mAP@0.5: {t['map50']} · mAP@0.5:0.95: {t['map50_95']}",
        f"- At conf={a['confidence']}: precision {a['precision']}, recall {a['recall']}, F1 {a['f1']}",
        "",
        "| Class | Precision | Recall | F1 |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {n} | {m['precision']} | {m['recall']} | {m['f1']} |" for n, m in a["per_class"].items()]
    if a["classes_absent_from_split"]:
        lines.append(f"\nNot present in the test split: {', '.join(a['classes_absent_from_split'])}.")
    lines += ["", "## Known limitations", ""]
    lines += [f"- {x}" for x in card["known_limitations"]] or ["- None recorded."]
    lines.append("")
    return "\n".join(lines)


def write_model_card(run_dir: Path, record: dict[str, Any], limitations: list[str]) -> dict[str, Any]:
    card = build_model_card(record, limitations)
    (run_dir / "model_card.json").write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
    (run_dir / "model_card.md").write_text(render_model_card(card), encoding="utf-8")
    return card
