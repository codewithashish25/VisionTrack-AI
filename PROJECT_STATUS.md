# VisionTrack AI — Project Status

Last updated: 2026-12-08
Current week: Not assessed
Overall status: Not assessed

## Completed
- [x] Initial project scaffold created on `codex/project-scaffold`.
- [x] Dev B: COCO class mapping verified from `instances_val2017.json` (DEC-001).
- [x] Dev B: dataset pipeline (COCO + BDD100K adapters, validation reports, YOLO export, leakage check), 15 unit tests passing.
- [x] Dev B: end-to-end CPU smoke run (real COCO subset → train 1 epoch → test eval → run record). Plumbing only; no results.

## In progress
- [ ] Select and pin compatible package versions.
- [ ] Set up the local backend and frontend environments.
- [x] Dev B: val-based threshold selection and model card for the backend handoff (DEC-007).
- [ ] Dev B: Colab GPU smoke test (`notebooks/00_colab_gpu_smoke_test.ipynb`).
- [ ] Dev B: E1 COCO baseline training in Colab (`experiments/configs/E1_coco_baseline.yaml`).
- [ ] Dev B: BDD100K registration + download, then label audit (needed for E2).

## Blocked
- None recorded.

## Decisions required
- Confirm dataset releases, access terms, and verified class mappings. (COCO done; BDD100K pending download.)
- DEC-003: BDD100K `rider` handling before E4 mixed training.
- How `best.pt` is shared with Dev A for backend integration (DEC-006).
- Select compatible dependency versions and the approved artifact storage location.

## Current branches / PRs
- Dev A: `codex/project-scaffold` (local; no PR recorded)
- Dev B: `feature/dev-b-dataset-pipeline` (dataset pipeline, training runner, Colab notebooks)
- Dev C: Not recorded

## Latest working artefacts
- Dataset manifest: Pipeline ready; first real manifests are produced by the E1 Colab run
- Model checkpoint: Not available
- Experiment report: Not available
- Demo: Not available

## Next milestone
- Target date: Not set
- Acceptance criteria: See the four-week plan in [docs/implementation.md](docs/implementation.md).
