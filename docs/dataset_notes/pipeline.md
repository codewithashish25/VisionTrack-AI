# Dataset and training pipeline — how to run

Owner: Dev B. Code: `src/datasets/`, `src/training/`. Configs: `configs/class_map.yaml`, `experiments/configs/`.

## Setup (local, CPU)

```bash
python -m venv .venv && .venv\Scripts\activate        # Windows (source .venv/bin/activate on Linux/macOS)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-training.txt
pytest tests/datasets
```

## Flow

```text
source annotations ──audit──▶ label check (no images needed)
        │
        └─prepare──▶ records.jsonl + manifest.json + report.md   (map labels, pick seeded subset,
                         │                                        open every image, validate boxes)
                         ├─split──▶ train / val hold-out
                         ├─visualize──▶ boxes drawn on random samples (visual check)
                         └─export-yolo──▶ images/ labels/ data.yaml export.json
                                              │
                    src.training.run_experiment ──▶ train → test eval → run_record.json
```

## Commands

```bash
# 1. Which labels exist and how they are mapped
python -m src.datasets.cli audit --dataset coco --annotations D:/datasets/coco/annotations/instances_val2017.json

# 2. Prepare a reproducible, validated subset (COCO can download just the selected images)
python -m src.datasets.cli prepare --dataset coco --split val \
  --annotations D:/datasets/coco/annotations/instances_val2017.json \
  --images D:/datasets/coco/val2017 --max-images 300 --seed 42 --download-missing \
  --out data/processed/coco_val300

# 3. Look at the boxes
python -m src.datasets.cli visualize --prepared data/processed/coco_val300 --out data/processed/coco_val300/vis

# 4. Hold out val, export YOLO
python -m src.datasets.cli split --prepared data/processed/coco_train5k --holdout-fraction 0.1 \
  --keep-out data/processed/coco_tr --holdout-out data/processed/coco_va
python -m src.datasets.cli export-yolo --train data/processed/coco_tr --val data/processed/coco_va \
  --test data/processed/coco_val300 --out data/processed/yolo_coco

# 5. Whole experiment (what the Colab notebook runs)
python -m src.training.run_experiment --config experiments/configs/smoke_cpu.yaml \
  --data-root D:/datasets --runs-dir artifacts/runs --work-dir data/processed/work
```

`data/processed/` and `artifacts/checkpoints/` are git-ignored. Commit only configs, `report.md` / `manifest.json` summaries and `run_record.json` files.

## Colab

- `notebooks/00_colab_gpu_smoke_test.ipynb` — record GPU/VRAM/versions and a speed number first.
- `notebooks/03_baseline_training.ipynb` — runs an experiment config; everything persistent goes to `MyDrive/VisionTrack-AI/`; re-running resumes from `last.pt`.

## What each output proves

| Output | Proves |
|---|---|
| `report.md` | every dropped image/box is counted with a reason; per-class counts |
| `manifest.json` | source file sha256, taxonomy version, selection seed, code commit, records sha256 |
| `export.json` | per-split counts in the YOLO folder and which manifest each came from |
| `run_record.json` | config, data checksums, versions, hardware, checkpoint sha256, val-chosen threshold, val and test metrics |
| `model_card.json` / `.md` | the backend handoff: class ids, input size, recommended conf/iou, sha256, test metrics, known limitations |
