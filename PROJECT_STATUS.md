# VisionTrack AI — Project Status

Last updated: 2026-12-07
Current week: Not assessed
Overall status: Amber — model training and full video/tracking integration remain outstanding.

## Completed
- [x] Initial project scaffold created on `codex/project-scaffold`.
- [x] Dev B: COCO class mapping verified from `instances_val2017.json` (DEC-001).
- [x] Dev B: dataset pipeline (COCO + BDD100K adapters, validation reports, YOLO export, leakage check), 15 unit tests passing.
- [x] Dev B: end-to-end CPU smoke run (real COCO subset → train 1 epoch → test eval → run record). Plumbing only; no results.
- [x] Dependency versions pinned for backend and training environments.
- [x] Dev A: image detection frontend connected to `POST /api/detect/image`; PR #6 merged to `main` (frontend production build passed).

## In progress
- [ ] Dev A: validate the new `GET /api/models` endpoint in a Python runtime (branch: `codex/model-registry-endpoint`; runtime unavailable in this workspace).
- [ ] Set up and verify the local backend environment; Python is not installed in the current workspace.
- [ ] Dev B: Colab GPU smoke test (`notebooks/00_colab_gpu_smoke_test.ipynb`).
- [ ] Dev B: E1 COCO baseline training in Colab (`experiments/configs/E1_coco_baseline.yaml`).
- [ ] Dev B: BDD100K registration + download, then label audit (needed for E2).
- [ ] Dev C: video inference, tracking, analytics and UI work (branch/status not recorded).

## Blocked
- None recorded.

## Decisions required
- Confirm BDD100K release/access details and verify its mappings after download.
- DEC-003: BDD100K `rider` handling before E4 mixed training.
- How Dev B will share the trained `best.pt` checkpoint and its run record with Dev A (DEC-006 storage location is Google Drive).

## Current branches / PRs
- Dev A: `codex/model-registry-endpoint` (in progress; based on current `main`)
- Dev A: frontend image workflow merged in PR #6 (`codex/frontend-image-workflow`, commit `942bc30`).
- Dev B: dataset pipeline merged in PR #4; training/checkpoint work remains outstanding.
- Dev B: backend runtime dependency pins merged in PR #5.
- Dev C: Not recorded

## Latest working artefacts
- Dataset manifest: Pipeline ready; first real manifests are produced by the E1 Colab run
- Model checkpoint: Not available
- Experiment report: Not available
- Demo: Not available

## Next milestone
- Target date: Not set
- Acceptance criteria: See the four-week plan in [docs/implementation.md](docs/implementation.md).
