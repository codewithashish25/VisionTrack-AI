# VisionTrack AI — Project Status

Last updated: 2026-12-11
Current week: Not assessed
Overall status: Amber — E1 results and a local checkpoint inference smoke check are recorded; video endpoint verification, BDD100K work, and full video/tracking integration remain outstanding.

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
- [x] Dev A: added `POST /api/jobs/video` with bounded multipart uploads and durable input storage, plus an atomic queued-job claim and private input-path helper for Dev C's worker.
- [x] Dev A: loaded the SHA-verified E1 checkpoint through the backend on Python 3.11.9, CPU PyTorch 2.15.0, and Ultralytics 8.4.229; a generated 640×480 image returned a valid `FrameDetections` response.
- [x] Dev B: COCO class mapping verified from `instances_val2017.json` (DEC-001).
- [x] Dev B: dataset pipeline (COCO + BDD100K adapters, validation reports, YOLO export, leakage check); 15 unit tests passing (PR #4).
- [x] Dev B: experiment runner, E1/E2 configs, and Colab notebooks added (PR #4).
- [x] Dev B: end-to-end CPU smoke run (real COCO subset → train 1 epoch → test eval → run record). Plumbing only; no results.
- [x] Dev B: validation-based confidence threshold selection and per-run model card handoff added (DEC-007; PR #8 merged).
- [x] Dev B: fixed the Colab training notebook to clone `main` after its feature branch was deleted (PR #8).
- [x] Dev B: Colab GPU smoke test on a T4 (14.6 GB; YOLO11n batch 16 peaks at 0.65 GB). Recorded in `docs/dataset_notes/colab_environment.md`; model size kept for E1 (DEC-008).
- [x] Dev B: E1 COCO baseline trained and evaluated: YOLO11n, 50 epochs; test (COCO val2017, 1,000 images) mAP@0.5 0.536, mAP@0.5:0.95 0.348; P 0.681 / R 0.453 at conf 0.342 chosen on val. Report: `docs/experiment_reports/E1_coco_baseline.md`.

## In progress
- [ ] Dev B → Dev A: hand over the E1 `best.pt` (Google Drive) with `model_card.json` and its sha256 for backend integration.
- [ ] Dev B: BDD100K registration + download, then label audit (needed for E2).
- [x] Dev A: retrieved `runs/E1_coco_baseline/train/weights/best.pt`, verified its SHA-256 against the run record/model card (`06cee94d685161658884d51e10eec3da13717f3378e1226179f5450f10ce028f`), and loaded/inferred with it locally. The checkpoint and model card are under ignored `artifacts/checkpoints/E1_coco_baseline/`.
- [ ] Dev A: exercise the video upload and atomic worker-claim path end to end; the route is registered in OpenAPI, but the upload lifecycle has not yet been run locally.
- [ ] Dev C: video worker processing, tracking, analytics, frontend integration, and demo. The worker can claim queued jobs and resolve uploads through the Dev A service helpers; result retrieval still needs Dev C's output artifact and metadata contract (no branch or PR recorded; current status needs confirmation).

## Decisions required
- Confirm BDD100K release/access details and verify its mappings after download.
- DEC-003: BDD100K `rider` handling before E4 mixed training.

## Current branches / PRs
- Dev A: PR #7 (model registry, model-card defaults, and SQLite job status API) merged into `main`; setup documentation branch: `codex/project-status-pr7-merged`.
- Dev A: API contracts in PR #2, image inference in PR #3, backend pins in PR #5, and frontend image workflow in PR #6 are merged.
- Dev B: dataset and training scaffolding merged in PR #4; threshold/model card handoff merged in PR #8; E1 results on `feature/dev-b-e1-results`.
- Dev C: no branch or PR recorded.

## Latest working artefacts
- Dataset manifest: E1 manifests and validation reports on Google Drive (`MyDrive/VisionTrack-AI/runs/E1_coco_baseline/data/`); split sizes and class counts in `experiments/reports/E1_coco_baseline/run_record.json`.
- Model checkpoint: E1 `best.pt` on Google Drive (sha256 `06cee94d…ce028f`); approved inference defaults in `experiments/reports/E1_coco_baseline/model_card.json`.
- Experiment report: [E1 COCO baseline](docs/experiment_reports/E1_coco_baseline.md).
- Demo: Not available.

## Next milestone
- Target date: Not set.
- Acceptance criteria: See the four-week plan in [docs/implementation.md](docs/implementation.md).
