"""Threshold selection on val, test metrics at that threshold, and the model card."""

from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np

from src.evaluation.model_card import write_model_card
from src.evaluation.thresholds import metrics_at_confidence, select_confidence

NAMES = ["person", "car", "bus", "truck", "motorcycle", "bicycle"]


def fake_box(peak_conf: float, classes=(0, 1)):
    """Curves over a 101-point confidence grid; F1 peaks at `peak_conf`."""
    px = np.linspace(0, 1, 101)
    f1 = np.vstack([1 - np.abs(px - peak_conf) for _ in classes])
    p = np.vstack([px for _ in classes])
    r = np.vstack([1 - px for _ in classes])
    return SimpleNamespace(px=px, f1_curve=f1, p_curve=p, r_curve=r, ap_class_index=np.array(classes))


def test_select_confidence_picks_val_f1_peak():
    assert select_confidence(fake_box(0.3)) == {"confidence": 0.3, "mean_f1": 1.0}


def test_test_metrics_read_at_val_threshold_not_test_peak():
    test_box = fake_box(0.8)  # test F1 would peak at 0.8 ...
    m = metrics_at_confidence(test_box, 0.3, NAMES)  # ... but we must report at val's 0.3
    assert m["confidence"] == 0.3
    assert m["precision"] == 0.3 and m["recall"] == 0.7 and m["f1"] == 0.5
    assert set(m["per_class"]) == {"person", "car"}
    assert m["classes_absent_from_split"] == ["bus", "truck", "motorcycle", "bicycle"]


def test_model_card_written(tmp_path):
    at = metrics_at_confidence(fake_box(0.3), 0.3, NAMES)
    data = {k: {"source": "coco", "source_split": "val", "images": 10, "records_sha256": "x",
                "class_annotations": {"person": 500}} for k in ("train_pool", "train", "val", "test")}
    record = {
        "experiment_id": "E1", "name": "coco_baseline", "created_at": "2026-12-08T10:00:00+00:00",
        "checkpoints": {"best": "/runs/E1/train/weights/best.pt", "best_sha256": "abc123"},
        "model": "yolo11n.pt", "environment": {"ultralytics": "8.4.229", "torch": "2.x"},
        "taxonomy_version": "1.0", "class_names": NAMES, "config": {"train": {"imgsz": 640}},
        "thresholds": {"confidence": 0.3, "mean_f1": 1.0, "selected_on": "val"},
        "test_metrics": {"map50": 0.5, "map50_95": 0.3, "at_recommended_conf": at},
        "evaluation_split": "test", "data": data,
    }
    card = write_model_card(tmp_path, record, ["Only 0 'bus' boxes in the test split."])
    assert card["classes"]["0"] == "person" and card["input_size"] == 640
    assert card["recommended_inference"]["conf"] == 0.3
    assert card["checkpoint_sha256"] == "abc123"
    assert json.loads((tmp_path / "model_card.json").read_text())["model_id"] == "E1-coco_baseline-2026-12-08"
    md = (tmp_path / "model_card.md").read_text()
    assert "conf=0.3" in md and "| person |" in md and "Only 0 'bus'" in md
