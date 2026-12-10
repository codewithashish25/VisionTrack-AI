# VisionTrack AI — Project Status

Last updated: 2026-12-10
Current week: Not assessed
Overall status: Amber — training results, checkpoint handoff, and full video/tracking integration remain outstanding.

## Completed
- [x] Initial project scaffold created and merged (PR #1).
- [x] Dev A: restored the root README with verified Windows backend and frontend setup steps.
- [x] Dev A: API contracts and image inference backend merged (PRs #2 and #3).
- [x] Dev A: backend runtime dependency pins merged (PR #5).
- [x] Dev A: image detection frontend connected to `POST /api/detect/image`; PR #6 merged (frontend production build passed).
- [x] Dev A: added `GET /api/models` to report configured checkpoint file availability without exposing its path (PR #7 merged).
- [x] Dev A: model registry route logic and OpenAPI registration checked under Python 3.11.9 with the pinned FastAPI, Pydantic, Uvicorn, python-multipart, and Pillow versions; unset, present, and missing checkpoint cases pass, with no local path returned.
- [x] Dev A: image inference reads the approved confidence, NMS IoU, and input size from a neighboring model card (DEC-007); missing cards retain library defaults, invalid settings fail closed.
- [x] Dev A: added the SQLite-backed `GET /api/jobs/{job_id}` status endpoint and documented its producer/worker interface for Dev C.
- [x] Dev B: COCO class mapping verified from `instances_val2017.json` (DEC-001).
- [x] Dev B: dataset pipeline (COCO + BDD100K adapters, validation reports, YOLO export, leakage check); 15 unit tests passing (PR #4).
- [x] Dev B: experiment runner, E1/E2 configs, and Colab notebooks added (PR #4).
- [x] Dev B: end-to-end CPU smoke run (real COCO subset → train 1 epoch → test eval → run record). Plumbing only; no results.
- [x] Dev B: validation-based confidence threshold selection and per-run model card handoff added (DEC-007; PR #8 merged).
- [x] Dev B: fixed the Colab training notebook to clone `main` after its feature branch was deleted (PR #8).

## In progress
- [ ] Dev B: Colab GPU smoke test (`notebooks/00_colab_gpu_smoke_test.ipynb`).
- [ ] Dev B: E1 COCO baseline training in Colab (`experiments/configs/E1_coco_baseline.yaml`).
- [ ] Dev B: BDD100K registration + download, then label audit (needed for E2).
- [ ] Dev C: video inference, tracking, analytics, frontend integration, and demo (no branch or PR recorded; current status needs confirmation).

## Decisions required
- Confirm BDD100K release/access details and verify its mappings after download.
- DEC-003: BDD100K `rider` handling before E4 mixed training.
- How Dev B will share the trained `best.pt` checkpoint and its run record with Dev A (DEC-006 storage location is Google Drive).

## Current branches / PRs
- Dev A: PR #7 (model registry, model-card defaults, and SQLite job status API) merged into `main`; setup documentation branch: `codex/project-status-pr7-merged`.
- Dev A: API contracts in PR #2, image inference in PR #3, backend pins in PR #5, and frontend image workflow in PR #6 are merged.
- Dev B: dataset and training scaffolding merged in PR #4; threshold/model card handoff merged in PR #8.
- Dev C: no branch or PR recorded.

## Latest working artefacts
- Dataset manifest: pipeline ready; first real manifests are produced by the E1 Colab run.
- Model checkpoint: Not available.
- Experiment report: Not available.
- Demo: Not available.

## Next milestone
- Target date: Not set.
- Acceptance criteria: See the four-week plan in [docs/implementation.md](docs/implementation.md).
