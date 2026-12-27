"""Run one detection experiment end to end from a config file.

  python -m src.training.run_experiment --config experiments/configs/E1_coco_baseline.yaml \
      --data-root /content/drive/MyDrive/VisionTrack-AI/datasets \
      --runs-dir  /content/drive/MyDrive/VisionTrack-AI/runs \
      --work-dir  /content/work [--resume] [--skip-train]

Steps: prepare + validate data -> hold out a val split from train -> export
YOLO -> train -> pick the confidence threshold on val -> evaluate best.pt on
the held-out test split at that threshold -> write run_record.json (config,
data manifests, versions, hardware, metrics, checkpoint sha256) and
model_card.json/.md (the handoff for the backend).
`${DATA_ROOT}` in the config expands to --data-root.

Data manifests and runs go to --runs-dir (persistent, e.g. Google Drive);
the YOLO image copy goes to --work-dir (fast local disk).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from src.datasets.adapters import load_source
from src.datasets.conversion.yolo import export_yolo
from src.datasets.prepare import PrepareOptions, build_records, save_prepared, sha256_file
from src.datasets.split import split_prepared
from src.datasets.taxonomy import load_taxonomy
from src.evaluation.model_card import write_model_card
from src.evaluation.thresholds import metrics_at_confidence, select_confidence


def _expand(value: Any, data_root: str) -> Any:
    if isinstance(value, str):
        return os.path.expandvars(value.replace("${DATA_ROOT}", data_root))
    if isinstance(value, dict):
        return {k: _expand(v, data_root) for k, v in value.items()}
    if isinstance(value, list):
        return [_expand(v, data_root) for v in value]
    return value


def _prepare(spec: dict, taxonomy, out_dir: Path, seed: int) -> Path:
    if (out_dir / "manifest.json").is_file():
        print(f"reusing prepared data: {out_dir}")
        return out_dir
    raw, _ = load_source(spec["dataset"], spec["annotations"])
    opts = PrepareOptions(
        dataset=spec["dataset"], split=spec["split"], images_root=Path(spec["images"]),
        max_images=spec.get("max_images"), seed=seed,
        background_fraction=float(spec.get("background_fraction", 0.0)),
        download_missing=bool(spec.get("download_missing", False)),
    )
    records, stats = build_records(raw, taxonomy, opts)
    save_prepared(out_dir, records, stats, taxonomy, opts, spec["annotations"])
    print(f"prepared {len(records)} images -> {out_dir}")
    return out_dir


def _manifest(prep_dir: Path) -> dict[str, Any]:
    """Counts and checksum of one prepared split, for the run record."""
    m = json.loads((prep_dir / "manifest.json").read_text(encoding="utf-8"))
    counts = m.get("split_counts") or {
        "images": m["stats"]["images_kept"],
        "annotations": m["stats"]["annotations_kept"],
        "class_annotations": m["stats"]["class_annotations"],
        "class_images": m["stats"]["class_images"],
    }
    return {"source": m["source_dataset"], "source_split": m["source_split"],
            "records_sha256": m.get("records_sha256"), **counts}


def _limitations(cfg: dict[str, Any], record: dict[str, Any]) -> list[str]:
    """Limitations from the config plus ones the data itself shows."""
    out = list(cfg.get("known_limitations") or [])
    test = record["data"]["test"]
    counts = test.get("class_annotations", {})
    for name in record["class_names"]:
        n = counts.get(name, 0)
        if n < 100:
            out.append(f"Only {n} '{name}' box{'es' if n != 1 else ''} in the test split; "
                       "its per-class numbers are noisy.")
    conf = record["thresholds"]["confidence"]
    if conf < 0.1:
        out.append(f"Val-selected confidence is very low ({conf}); the model may be under-trained "
                   "and will return many low-score boxes. Review before serving.")
    out.append(f"Tested only on {test['source']} {test['source_split']} images; "
               "accuracy on other camera types (CCTV, drone, night) is unmeasured.")
    return out


def environment_info() -> dict[str, Any]:
    info: dict[str, Any] = {"python": platform.python_version(), "platform": platform.platform()}
    try:
        import torch
        info["torch"] = torch.__version__
        info["cuda_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            info["cuda"] = torch.version.cuda
            info["gpu"] = props.name
            info["gpu_vram_gb"] = round(props.total_memory / 1024**3, 1)
    except ImportError:
        info["torch"] = None
    try:
        import ultralytics
        info["ultralytics"] = ultralytics.__version__
    except ImportError:
        info["ultralytics"] = None
    try:
        import cv2
        info["opencv"] = cv2.__version__
    except ImportError:
        pass
    return info


def _metrics(results, names: list[str], conf: float) -> dict[str, Any]:
    """Threshold-free mAP plus precision/recall/F1 at the val-selected confidence."""
    box = results.box
    per_class_ap = {
        names[int(c)]: {"ap50": round(float(box.ap50[i]), 4), "ap50_95": round(float(box.ap[i]), 4)}
        for i, c in enumerate(box.ap_class_index)
    }
    return {
        "map50": round(float(box.map50), 4),
        "map50_95": round(float(box.map), 4),
        "per_class_ap": per_class_ap,
        "at_recommended_conf": metrics_at_confidence(box, conf, names),
    }


def run(config_path: Path, data_root: str, runs_dir: Path, work_dir: Path,
        resume: bool = False, skip_train: bool = False) -> dict[str, Any]:
    cfg_raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    cfg = _expand(cfg_raw, data_root)
    exp = f"{cfg['experiment_id']}_{cfg['name']}"
    taxonomy = load_taxonomy(cfg.get("taxonomy"))
    seed = int(cfg["data"].get("seed", 42))

    run_dir = runs_dir / exp
    data_dir = run_dir / "data"
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(config_path, run_dir / "config.yaml")

    # 1-2. data: prepare train pool + test, then hold out val from the train pool
    train_all = _prepare(cfg["data"]["train"], taxonomy, data_dir / "train_pool", seed)
    test = _prepare(cfg["data"]["test"], taxonomy, data_dir / "test", seed)
    tr, va = data_dir / "train", data_dir / "val"
    if not (va / "manifest.json").is_file():
        split_prepared(train_all, tr, va, float(cfg["data"]["val_holdout_fraction"]), seed,
                       cfg["data"].get("val_group_by", "image"))

    # 3. YOLO export on fast local disk
    yolo_dir = work_dir / exp
    if not (yolo_dir / "data.yaml").is_file():
        export_yolo({"train": tr, "val": va, "test": test}, yolo_dir, taxonomy)
    data_yaml = yolo_dir / "data.yaml"

    env = environment_info()
    print(json.dumps(env, indent=2))

    from ultralytics import YOLO  # imported late so data steps work without it

    train_dir = run_dir / "train"
    last = train_dir / "weights" / "last.pt"
    best = train_dir / "weights" / "best.pt"
    t0 = time.time()
    if not skip_train:
        if resume and last.is_file():
            YOLO(str(last)).train(resume=True)
        else:
            YOLO(cfg["model"]).train(
                data=str(data_yaml), project=str(run_dir), name="train", exist_ok=True,
                **cfg.get("train", {}),
            )
    train_seconds = round(time.time() - t0, 1)
    if not best.is_file():
        raise FileNotFoundError(f"no best checkpoint at {best}")

    imgsz = cfg.get("train", {}).get("imgsz", 640)
    model = YOLO(str(best))

    # 4. choose the confidence threshold on val (never on test)
    val_res = model.val(data=str(data_yaml), split="val", project=str(run_dir), name="val",
                        exist_ok=True, imgsz=imgsz, plots=True)
    thresholds = select_confidence(val_res.box)

    # 5. evaluate on the held-out test split; P/R/F1 read at the val-chosen threshold
    test_res = model.val(data=str(data_yaml), split="test", project=str(run_dir), name="test",
                         exist_ok=True, imgsz=imgsz, plots=True)

    record = {
        "experiment_id": cfg["experiment_id"],
        "name": cfg["name"],
        "description": cfg.get("description", ""),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": cfg_raw,
        "taxonomy_version": taxonomy.version,
        "class_names": taxonomy.names,
        "data": {k: _manifest(data_dir / k) for k in ("train_pool", "train", "val", "test")},
        "model": cfg["model"],
        "environment": env,
        "train_seconds_this_session": train_seconds if not skip_train else None,
        "checkpoints": {
            "best": str(best), "best_sha256": sha256_file(best),
            "last": str(last) if last.is_file() else None,
        },
        "thresholds": {**thresholds, "selected_on": "val"},
        "val_metrics": _metrics(val_res, taxonomy.names, thresholds["confidence"]),
        "test_metrics": _metrics(test_res, taxonomy.names, thresholds["confidence"]),
        "evaluation_split": "test (held out; official source val split, see docs/dataset_notes/split_policy.md)",
    }
    (run_dir / "run_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    write_model_card(run_dir, record, _limitations(cfg, record))
    print(json.dumps({"thresholds": record["thresholds"], "test": record["test_metrics"]}, indent=2))
    print(f"run record: {run_dir / 'run_record.json'}\nmodel card: {run_dir / 'model_card.md'}")
    return record


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", required=True, type=Path)
    p.add_argument("--data-root", required=True, help="where raw datasets live (expands ${DATA_ROOT})")
    p.add_argument("--runs-dir", required=True, type=Path, help="persistent output folder")
    p.add_argument("--work-dir", required=True, type=Path, help="fast scratch folder for the YOLO copy")
    p.add_argument("--resume", action="store_true", help="continue from train/weights/last.pt")
    p.add_argument("--skip-train", action="store_true", help="only (re)evaluate the existing best.pt")
    a = p.parse_args()
    run(a.config, a.data_root, a.runs_dir, a.work_dir, a.resume, a.skip_train)


if __name__ == "__main__":
    main()
