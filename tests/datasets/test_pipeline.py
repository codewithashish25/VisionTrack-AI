"""Unit tests for taxonomy, adapters, box validation, splitting and YOLO export."""

from __future__ import annotations


import pytest
import yaml

from src.datasets.adapters.bdd100k import load_bdd100k
from src.datasets.adapters.coco import load_coco
from src.datasets.canonical import CanonicalAnnotation, read_manifest
from src.datasets.conversion.yolo import LeakageError, export_yolo, to_yolo_line
from src.datasets.prepare import PrepareOptions, build_records, save_prepared
from src.datasets.split import split_prepared, split_records
from src.datasets.taxonomy import TaxonomyError, load_taxonomy
from src.datasets.validation.boxes import sanitize_box


# --- taxonomy -------------------------------------------------------------

def test_taxonomy_matches_agreed_ids(taxonomy):
    assert taxonomy.version == "1.0"
    assert taxonomy.names == ["person", "car", "bus", "truck", "motorcycle", "bicycle"]
    assert taxonomy.unified("coco", "motorcycle") == (4, "motorcycle")
    assert taxonomy.unified("coco", "dog") is None
    assert taxonomy.unified("bdd100k", "rider") is None  # deliberately unmapped


def test_taxonomy_rejects_mapping_to_unknown_class(tmp_path):
    bad = tmp_path / "map.yaml"
    bad.write_text(yaml.safe_dump({
        "taxonomy_version": "1",
        "classes": [{"id": 0, "name": "person"}],
        "datasets": {"x": {"mappings": {"pedestrian": "human"}}},
    }))
    with pytest.raises(TaxonomyError):
        load_taxonomy(bad)


# --- boxes ----------------------------------------------------------------

@pytest.mark.parametrize("box,reason", [
    ((5, 5, 5, 10), "non_positive_size"),
    ((float("nan"), 0, 5, 5), "non_finite"),
    ((200, 10, 210, 20), "outside_image"),
    ((10, 10, 10.5, 20), "too_small"),
])
def test_sanitize_box_rejects(box, reason):
    assert sanitize_box(*box, 100, 50)[:2] == (None, reason)


def test_sanitize_box_clips():
    box, reason, clipped = sanitize_box(90, 40, 120, 70, 100, 50)
    assert box == [90.0, 40.0, 100.0, 50.0] and reason is None and clipped


# --- adapters + prepare ---------------------------------------------------

def test_coco_bbox_converted_to_xyxy(coco_files):
    images, cats = load_coco(coco_files[0])
    assert cats[3] == "car"
    first = next(i for i in images if i.source_image_id == "coco:1")
    assert first.annotations[0].bbox_xyxy == (10.0, 5.0, 30.0, 35.0)


def test_prepare_coco_counts_every_drop(coco_files, taxonomy):
    ann, root = coco_files
    images, _ = load_coco(ann)
    recs, stats = build_records(images, taxonomy, PrepareOptions("coco", "val", root))
    assert [r.image_id for r in recs] == ["coco:1", "coco:2"]
    assert stats.images_missing == 1 and stats.images_unreadable == 1
    assert stats.crowd_skipped == 1
    assert stats.invalid_boxes == {"non_positive_size": 1}
    assert stats.boxes_clipped == 1
    assert stats.excluded_labels == {"dog": 1}
    r1 = recs[0]
    assert r1.annotations[1].bbox_xyxy == [90.0, 40.0, 100.0, 50.0]
    assert r1.annotations[0].source_label == "person"


def test_prepare_background_images(coco_files, taxonomy):
    ann, root = coco_files
    images, _ = load_coco(ann)
    opts = PrepareOptions("coco", "val", root, background_fraction=1.0)
    recs, _ = build_records(images, taxonomy, opts)
    assert any(r.image_id == "coco:3" and not r.annotations for r in recs)


def test_prepare_is_reproducible(coco_files, taxonomy):
    ann, root = coco_files
    images, _ = load_coco(ann)
    a = build_records(images, taxonomy, PrepareOptions("coco", "val", root, max_images=2, seed=7))[0]
    b = build_records(images, taxonomy, PrepareOptions("coco", "val", root, max_images=2, seed=7))[0]
    assert [r.image_id for r in a] == [r.image_id for r in b]


def test_bdd_inclusive_boxes_and_mapping(bdd_files, taxonomy):
    ann, root = bdd_files
    images, no_box = load_bdd100k(ann)
    assert no_box == 1
    recs, stats = build_records(images, taxonomy, PrepareOptions("bdd100k", "val", root))
    (rec,) = recs
    assert (rec.width, rec.height) == (128, 72)  # read from the image file
    by_label = {a.source_label: a for a in rec.annotations}
    assert by_label["pedestrian"].class_name == "person"
    assert by_label["pedestrian"].bbox_xyxy == [10.0, 10.0, 20.0, 30.0]
    assert by_label["car"].bbox_xyxy == [100.0, 40.0, 128.0, 72.0]
    assert stats.excluded_labels == {"rider": 1, "traffic sign": 1}


# --- YOLO export + split ---------------------------------------------------

def test_yolo_line_normalised():
    ann = CanonicalAnnotation(1, "car", [10, 5, 30, 35], "car")
    assert to_yolo_line(ann, 100, 50) == "1 0.200000 0.400000 0.200000 0.600000"


def test_split_is_disjoint_and_deterministic(coco_files, taxonomy):
    ann, root = coco_files
    images, _ = load_coco(ann)
    recs, _ = build_records(images, taxonomy, PrepareOptions("coco", "val", root))
    keep, hold = split_records(recs, 0.5, seed=1)
    assert {r.image_id for r in keep}.isdisjoint({r.image_id for r in hold})
    assert [r.image_id for r in hold] == [r.image_id for r in split_records(recs, 0.5, seed=1)[1]]


def test_end_to_end_export(coco_files, taxonomy, tmp_path):
    ann, root = coco_files
    images, _ = load_coco(ann)
    opts = PrepareOptions("coco", "val", root)
    recs, stats = build_records(images, taxonomy, opts)
    prep = save_prepared(tmp_path / "prep", recs, stats, taxonomy, opts, ann)
    assert read_manifest(prep / "manifest.json")["stats"]["images_kept"] == 2
    assert "Missing file | 1" in (prep / "report.md").read_text()

    split_prepared(prep, tmp_path / "tr", tmp_path / "va", 0.5, seed=0)
    out = tmp_path / "yolo"
    summary = export_yolo({"train": tmp_path / "tr", "val": tmp_path / "va"}, out, taxonomy)
    assert summary["splits"]["train"]["images"] + summary["splits"]["val"]["images"] == 2
    data = yaml.safe_load((out / "data.yaml").read_text())
    assert data["names"][0] == "person" and "path" not in data
    labels = list((out / "labels").rglob("*.txt"))
    assert len(labels) == 2 and all(p.read_text().strip() for p in labels)
    assert len(list((out / "images").rglob("*.jpg"))) == 2

    with pytest.raises(LeakageError):
        export_yolo({"train": tmp_path / "tr", "val": prep}, tmp_path / "leak", taxonomy)
