"""Dataset pipeline command line.

Run from the repository root:

  python -m src.datasets.cli audit     --dataset coco --annotations instances_val2017.json
  python -m src.datasets.cli prepare   --dataset coco --annotations instances_train2017.json \
        --images data/raw/coco/train2017 --split train --max-images 5000 --seed 42 \
        --download-missing --out data/processed/coco_train5k
  python -m src.datasets.cli split     --prepared data/processed/coco_train5k \
        --holdout-fraction 0.1 --seed 42 \
        --keep-out data/processed/coco_train5k_tr --holdout-out data/processed/coco_train5k_va
  python -m src.datasets.cli export-yolo --train data/processed/coco_train5k_tr \
        --val data/processed/coco_train5k_va --test data/processed/coco_val1k \
        --out data/processed/yolo_coco_e1
  python -m src.datasets.cli visualize --prepared data/processed/coco_val1k --out docs/dataset_notes/img
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.datasets.adapters import SUPPORTED as ADAPTERS
from src.datasets.adapters import load_source
from src.datasets.audit import audit_source
from src.datasets.conversion.yolo import export_yolo
from src.datasets.prepare import PrepareOptions, build_records, save_prepared
from src.datasets.split import split_prepared
from src.datasets.taxonomy import load_taxonomy
from src.datasets.visualize import visualize



def cmd_audit(a: argparse.Namespace) -> None:
    tax = load_taxonomy(a.class_map)
    images, notes = load_source(a.dataset, a.annotations)
    text = audit_source(images, tax, a.dataset, a.annotations, notes)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


def cmd_prepare(a: argparse.Namespace) -> None:
    tax = load_taxonomy(a.class_map)
    mapping = tax.mapping_for(a.dataset)
    if mapping.status != "verified":
        print(f"WARNING: {a.dataset} mapping status is '{mapping.status}', not 'verified'. "
              "Run `audit` on this file and confirm the labels.", file=sys.stderr)
    images, _ = load_source(a.dataset, a.annotations)
    opts = PrepareOptions(
        dataset=a.dataset, split=a.split, images_root=Path(a.images),
        max_images=a.max_images, seed=a.seed, background_fraction=a.background_fraction,
        check_images=not a.no_image_check, download_missing=a.download_missing,
    )
    records, stats = build_records(images, tax, opts)
    out = save_prepared(a.out, records, stats, tax, opts, a.annotations)
    print((out / "report.md").read_text(encoding="utf-8"))
    print(f"Wrote {len(records)} records to {out}")


def cmd_split(a: argparse.Namespace) -> None:
    n_keep, n_hold = split_prepared(a.prepared, a.keep_out, a.holdout_out, a.holdout_fraction, a.seed, a.group_by)
    print(f"keep: {n_keep} images -> {a.keep_out}\nholdout: {n_hold} images -> {a.holdout_out}")


def cmd_export(a: argparse.Namespace) -> None:
    tax = load_taxonomy(a.class_map)
    splits = {k: Path(v) for k, v in (("train", a.train), ("val", a.val), ("test", a.test)) if v}
    if "train" not in splits or "val" not in splits:
        raise SystemExit("--train and --val are required")
    summary = export_yolo(splits, a.out, tax, link_mode=a.link_mode)
    for split, s in summary["splits"].items():
        print(f"{split}: {s['images']} images, {s['boxes']} boxes from {s['source']}")
    print(f"data.yaml written to {Path(a.out) / 'data.yaml'}")


def cmd_visualize(a: argparse.Namespace) -> None:
    sheet = visualize(a.prepared, a.out, n=a.n, seed=a.seed, images_root=a.images)
    print(f"contact sheet: {sheet}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m src.datasets.cli", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--class-map", default=None, help="path to class_map.yaml (default: configs/)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("audit", help="list source labels and how the class map treats them")
    s.add_argument("--dataset", choices=ADAPTERS, required=True)
    s.add_argument("--annotations", required=True)
    s.add_argument("--out", help="also write the audit as Markdown")
    s.set_defaults(func=cmd_audit)

    s = sub.add_parser("prepare", help="map, select, validate and save a canonical dataset")
    s.add_argument("--dataset", choices=ADAPTERS, required=True)
    s.add_argument("--annotations", required=True)
    s.add_argument("--images", required=True, help="folder the annotation file names are relative to")
    s.add_argument("--split", required=True, help="source split name, e.g. train or val")
    s.add_argument("--out", required=True)
    s.add_argument("--max-images", type=int, default=None)
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--background-fraction", type=float, default=0.0)
    s.add_argument("--download-missing", action="store_true", help="COCO: fetch selected images from coco_url")
    s.add_argument("--no-image-check", action="store_true", help="trust declared sizes; skip opening images")
    s.set_defaults(func=cmd_prepare)

    s = sub.add_parser("split", help="deterministically hold out part of a prepared dataset")
    s.add_argument("--prepared", required=True)
    s.add_argument("--holdout-fraction", type=float, required=True)
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--keep-out", required=True)
    s.add_argument("--holdout-out", required=True)
    s.add_argument("--group-by", choices=("image", "bdd100k_drive"), default="image",
                   help="keep images of one group on the same side (bdd100k_drive for BDD100K)")
    s.set_defaults(func=cmd_split)

    s = sub.add_parser("export-yolo", help="build an Ultralytics dataset folder + data.yaml")
    s.add_argument("--train", required=True)
    s.add_argument("--val", required=True)
    s.add_argument("--test")
    s.add_argument("--out", required=True)
    s.add_argument("--link-mode", choices=("copy", "hardlink", "symlink"), default="copy")
    s.set_defaults(func=cmd_export)

    s = sub.add_parser("visualize", help="draw boxes on random samples for a visual check")
    s.add_argument("--prepared", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--n", type=int, default=16)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--images", help="override the manifest's images_root")
    s.set_defaults(func=cmd_visualize)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
