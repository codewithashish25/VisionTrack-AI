# Changelog

## 2026-12-08

- Dev B: confidence threshold now chosen on val; test precision/recall/F1 reported at that threshold (DEC-007).
- Dev B: every training run writes `model_card.json` / `model_card.md` next to the checkpoint for the backend handoff.
- Dev B: training notebook now clones `main` (the merged feature branch no longer exists).

## 2026-12-07

- Dev A: added `GET /api/models` to report the configured checkpoint filename and whether its file exists, without exposing the local path.
- Dev B: added the dataset pipeline (`src/datasets`): COCO and BDD100K adapters, box validation with per-reason counts, reproducible subset selection, deterministic val hold-out, YOLO export with a leakage check, sample visualisation and label audits.
- Dev B: added the experiment runner (`src/training/run_experiment.py`), E1/E2/smoke configs, Colab notebooks, pinned `requirements-training.txt`, and `pytest.ini`.
- Dev B: verified and filled the COCO mapping in `configs/class_map.yaml`; added the BDD100K mapping as proposed. Recorded DEC-001 to DEC-006.

## 2026-12-06

- Added the initial project scaffold and a minimal FastAPI health endpoint.
- Moved the three project planning documents into `docs/` with canonical filenames and added a documentation index.
