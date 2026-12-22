"""Cross-domain comparison: every model on every test set.

E1 (COCO) and E2 (BDD100K) each report a score on their own test set, but
those two numbers answer different questions and cannot be compared. This
runs each model's best.pt on each run's held-out test split, so the
comparison is like for like:

                  COCO test      BDD100K test
    E1 (COCO)     in-domain      cross-domain
    E2 (BDD100K)  cross-domain   in-domain

Nothing is tuned here. Each model keeps the confidence threshold chosen on
its own val split (model_card.json); precision/recall/F1 are read at that
threshold, and mAP is threshold-free. Test splits are the ones the runs
already used (data/test in each run folder), never seen in training.

    python -m src.evaluation.cross_eval \
        --run /content/drive/MyDrive/VisionTrack-AI/runs/E1_coco_baseline \
        --run /content/drive/MyDrive/VisionTrack-AI/runs/E2_bdd100k_roads \
        --work-dir /content/work/cross --out experiments/reports/E1_vs_E2

If a test set's images moved since its run, point at them with
--images <source_dataset>=<folder>, e.g. --images bdd100k=/content/datasets/bdd100k/images/100k/val
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from src.datasets.canonical import read_manifest
from src.datasets.conversion.yolo import export_yolo
from src.datasets.taxonomy import load_taxonomy
from src.evaluation.thresholds import metrics_at_confidence


def _export_test(run_dir: Path, work: Path, taxonomy, images_root: str | None) -> tuple[str, Path]:
    """Export a run's test split to YOLO; returns (source_dataset, data.yaml)."""
    test_dir = run_dir / "data" / "test"
    source = read_manifest(test_dir / "manifest.json")["source_dataset"]
    out = work / f"test_{source}"
    if not (out / "data.yaml").is_file():
        roots = {"test": Path(images_root)} if images_root else None
        export_yolo({"test": test_dir}, out, taxonomy, images_roots=roots)
        data = yaml.safe_load((out / "data.yaml").read_text(encoding="utf-8"))
        data["train"] = data["val"] = data["test"]  # Ultralytics wants train/val keys
        (out / "data.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return source, out / "data.yaml"


def cross_evaluate(run_dirs: list[Path], work_dir: Path, images: dict[str, str]) -> dict[str, Any]:
    from ultralytics import YOLO

    taxonomy = load_taxonomy()
    tests: dict[str, Path] = {}
    for rd in run_dirs:
        source, data_yaml = _export_test(rd, work_dir, taxonomy, None)
        if source in images:  # re-export from the moved image folder
            source, data_yaml = _export_test(rd, work_dir / "moved", taxonomy, images[source])
        tests.setdefault(source, data_yaml)

    results: dict[str, Any] = {"created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                               "test_sets": {k: str(v.parent) for k, v in tests.items()}, "models": {}}
    for rd in run_dirs:
        card = json.loads((rd / "model_card.json").read_text(encoding="utf-8"))
        if card["taxonomy_version"] != taxonomy.version:
            raise ValueError(f"{rd.name}: taxonomy {card['taxonomy_version']} != {taxonomy.version}")
        conf = float(card["recommended_inference"]["conf"])
        model = YOLO(str(rd / "train" / "weights" / "best.pt"))
        per_test = {}
        for source, data_yaml in tests.items():
            res = model.val(data=str(data_yaml), split="test", imgsz=card["input_size"],
                            project=str(work_dir / "val"), name=f"{rd.name}__{source}",
                            exist_ok=True, plots=False, verbose=False)
            box = res.box
            per_test[source] = {
                "map50": round(float(box.map50), 4),
                "map50_95": round(float(box.map), 4),
                "per_class_ap50": {taxonomy.names[int(c)]: round(float(box.ap50[i]), 4)
                                   for i, c in enumerate(box.ap_class_index)},
                "at_model_conf": metrics_at_confidence(box, conf, taxonomy.names),
            }
        results["models"][card["model_id"]] = {
            "experiment": card["experiment"]["id"], "trained_on": rd.name,
            "conf": conf, "input_size": card["input_size"], "tests": per_test,
        }
    return results


def render(results: dict[str, Any]) -> str:
    tests = list(results["test_sets"])
    lines = ["# Cross-domain comparison", "",
             f"Generated {results['created_at']} by `src/evaluation/cross_eval.py`. Each model is "
             "evaluated on every run's held-out test split; P/R/F1 use the model's own val-chosen "
             "confidence, mAP is threshold-free.", "",
             "## mAP@0.5 (mAP@0.5:0.95)", "",
             "| Model | " + " | ".join(f"{t} test" for t in tests) + " |",
             "|---|" + "---:|" * len(tests)]
    for m in results["models"].values():
        cells = [f"{m['tests'][t]['map50']} ({m['tests'][t]['map50_95']})" for t in tests]
        lines.append(f"| {m['trained_on']} | " + " | ".join(cells) + " |")
    lines += ["", "## Precision / recall / F1 at each model's own threshold", "",
              "| Model | conf | " + " | ".join(f"{t} test" for t in tests) + " |",
              "|---|---:|" + "---:|" * len(tests)]
    for m in results["models"].values():
        cells = []
        for t in tests:
            a = m["tests"][t]["at_model_conf"]
            cells.append(f"{a['precision']} / {a['recall']} / {a['f1']}")
        lines.append(f"| {m['trained_on']} | {m['conf']} | " + " | ".join(cells) + " |")
    for t in tests:
        classes = sorted({c for m in results["models"].values() for c in m["tests"][t]["per_class_ap50"]})
        lines += ["", f"## Per-class AP@0.5 on the {t} test set", "",
                  "| Class | " + " | ".join(m["trained_on"] for m in results["models"].values()) + " |",
                  "|---|" + "---:|" * len(results["models"])]
        for c in classes:
            vals = [str(m["tests"][t]["per_class_ap50"].get(c, "—")) for m in results["models"].values()]
            lines.append(f"| {c} | " + " | ".join(vals) + " |")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", action="append", required=True, type=Path,
                    help="a run folder from run_experiment (repeat for each model)")
    ap.add_argument("--work-dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path, help="folder for comparison.json and comparison.md")
    ap.add_argument("--images", action="append", default=[],
                    help="source_dataset=folder, when a test set's images moved since its run")
    a = ap.parse_args()
    images = dict(x.split("=", 1) for x in a.images)
    results = cross_evaluate(a.run, a.work_dir, images)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "comparison.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    (a.out / "comparison.md").write_text(render(results), encoding="utf-8")
    print(render(results))


if __name__ == "__main__":
    main()
