# Agent Handoff

Date: 2026-12-07
Developer: Dev B
Agent/task: Dataset pipeline, training runner and Colab notebooks (Week 1 + start of Week 2)
Task ID: DEV-B-W1-DATA
Branch: feature/dev-b-dataset-pipeline (from `main` at ee3ce8a)

## Objective
Give Dev B a reproducible path from raw COCO/BDD100K annotations to a validated YOLO dataset, a trained checkpoint and a test-set run record, with every dropped label counted.

## Repository state inspected
`main` at ee3ce8a: docs/AGENT.md, docs/architecture.md, docs/implementation.md, PROJECT_STATUS.md, DECISIONS.md, configs/class_map.yaml, backend/app (schemas, detector service). No `dev` branch exists; no requirements file existed.

## Changes made
- File: `src/datasets/` (taxonomy, canonical, prepare, split, audit, visualize, download, cli, adapters/{base,coco,bdd100k}, conversion/yolo, validation/{boxes,report})
  - Change: new dataset pipeline.
  - Reason: Week 1–2 Dev B deliverables.
- File: `src/training/run_experiment.py`
  - Change: config-driven train + test-eval + run record.
  - Reason: reproducibility (architecture §6.3), model handoff (implementation §5.3).
- File: `configs/class_map.yaml`
  - Change: COCO mapping filled (verified); BDD100K mapping added (proposed); `status`/`verified_from` fields.
  - Reason: DEC-001, DEC-002. Class IDs unchanged.
- File: `experiments/configs/{E1_coco_baseline,E2_bdd100k_roads,smoke_cpu}.yaml`, `notebooks/00_colab_gpu_smoke_test.ipynb`, `notebooks/03_baseline_training.ipynb`
  - Change: new. Reason: Colab training workflow.
- File: `tests/datasets/`, `pytest.ini`, `requirements-training.txt`
  - Change: 15 unit tests; pytest path config; pinned versions.
- File: `docs/dataset_notes/*`, `DECISIONS.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`
  - Change: dataset notes, DEC-001..006, Dev B status.

## Current implementation facts
- COCO 2017 category ids/names for the 6 classes were read from the official `instances_val2017.json` (sha256 starts `e8c7f7908f1d7278`).
- `prepare` on 300 real val2017 images (seed 42): 300 kept, 0 missing/corrupt/size mismatch, 0 invalid boxes, 20 crowd regions skipped, 1351 boxes kept. Boxes visually checked on 8 samples.
- Ultralytics 8.4.229 loaded the exported dataset with 0 corrupt labels; `data.yaml` without a `path` key resolved correctly.
- BDD100K adapter is tested only on a synthetic fixture. No BDD100K data has been downloaded.

## Commands and checks
- Command: `pytest -q` — Result: 15 passed.
- Command: `python -m src.datasets.cli audit|prepare|visualize|split|export-yolo` on real COCO val2017 — Result: as above.
- Command: `python -m src.training.run_experiment --config experiments/configs/smoke_cpu.yaml ...` (CPU, 80 train-pool images from train2017, 20 test images) — Result: completed in ~31 s, run_record.json written; `--skip-train` re-evaluation reproduced identical metrics. Metrics are plumbing output only; not results.
- Not run: anything on a GPU / Colab (no GPU here); BDD100K on real data (not downloaded).

## Decisions made
DEC-001, DEC-002, DEC-004, DEC-005, DEC-006 accepted by Dev B under implementation authority Dev A delegated on 2026-12-07 (relayed by Dev B, not written by Dev A). DEC-003 proposed.

## Assumptions / unknowns
- BDD100K label file names/paths in E2 config follow documentation, not a download.
- BDD100K licence wording read from mirrors quoting it; official page not reachable on 2026-12-07.
- Pins verified on Python 3.13 locally; Colab Python/torch versions not yet checked.

## Outstanding issues
- Issue: BDD100K requires manual registration/download. Impact: blocks E2. Suggested owner: Dev B.
- Issue: DEC-003 rider handling. Impact: E4 label conflict. Suggested owner: Dev A + Dev B.
- Issue: checkpoint sharing method with Dev A. Impact: backend integration. Suggested owner: Dev A.

## Integration notes
- Trained checkpoints: `MyDrive/VisionTrack-AI/runs/<exp>/train/weights/best.pt`; sha256, class names, imgsz and metrics are in `run_record.json` next to it.
- Class order in every checkpoint = taxonomy v1.0 ids 0–5 (person, car, bus, truck, motorcycle, bicycle), matching `backend/app/schemas`. `VISIONTRACK_MODEL_PATH` can point straight at `best.pt`.
- New deps for Dev B work only: `requirements-training.txt`.

## Next recommended action
Run `notebooks/00_colab_gpu_smoke_test.ipynb`, then `notebooks/03_baseline_training.ipynb` with E1.

## Do not assume
- No real E1/E2 training has happened; no metric in this branch is an experiment result.
- BDD100K mapping is not verified.
