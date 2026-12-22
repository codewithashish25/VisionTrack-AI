# VisionTrack AI — Project Status

Last updated: 2026-12-22
Current week: Not assessed
Overall status: Amber — E1 and E2 are trained and evaluated; Dev A's integrated image/video application, experiment view, local model selection, and video progress reporting are pushed. The generated-clip workflow completed locally, but track crossings have not been validated on real moving-object footage. A project demo remains outstanding.

## Completed

- [x] Initial project scaffold created and merged (PR #1).
- [x] Dev A: API contracts, image inference backend, pinned runtime, image frontend, and `/api/models` endpoint merged (PRs #2, #3, #5, #6, and #7).
- [x] Dev A: image inference applies the checkpoint model card's confidence, NMS IoU, and input size; invalid settings fail closed.
- [x] Dev A: SQLite-backed video job status and bounded video upload endpoints implemented.
- [x] Dev A: video worker processes queued clips with YOLO and ByteTrack, writes annotated MP4 results, and reports frame, detection, track, class-count, and directional line-crossing metrics.
- [x] Dev A: React Video Lab supports upload, job progress, a configurable horizontal count line, annotated playback, and metrics.
- [x] Dev A: `/api/experiments` and Evaluation tab expose validated held-out and per-class metrics from report cards and the configured checkpoint sidecar.
- [x] Dev A: `/api/models` discovers configured and local checkpoints; both image and video labs let users select an available model by safe ID. Video jobs persist the selected model for the worker.
- [x] Dev A: video job status records processed and total frame counts; the Video Lab displays frame progress when the input reports a total.
- [x] Dev A: verified the E1 checkpoint SHA-256 (`06cee94d685161658884d51e10eec3da13717f3378e1226179f5450f10ce028f`) and loaded it for local image inference.
- [x] Dev A: generated four-frame MP4 completed the local upload → queue claim → worker → result metadata → video retrieval smoke workflow. It produced a valid video with zero detections; this did not validate real-object tracking or line crossings.
- [x] Dev A: Python backend compilation and frontend production builds pass for the latest code.
- [x] Dev B: COCO class mapping verified from `instances_val2017.json` (DEC-001); dataset pipeline and training runner added (PR #4).
- [x] Dev B: Colab GPU smoke test recorded; E1 COCO baseline trained and evaluated for 50 epochs. Report and model card are in `docs/experiment_reports/E1_coco_baseline.md` and `experiments/reports/E1_coco_baseline/` (PR #10 merged).
- [x] Dev B: BDD100K downloaded from the official server (no registration needed), all 80,000 train/val labels audited, mapping verified visually (DEC-009); drive-grouped val hold-out (DEC-010); E2 config, Colab notebook and E1-vs-E2 cross-evaluation ready and tested on real BDD100K data on CPU.
- [x] Dev B: E2 BDD100K run trained on a Colab T4 and evaluated (2026-12-22): BDD100K test mAP@0.5 0.452 vs E1's 0.248; E1 vs E2 compared on both test sets. Report in `docs/experiment_reports/E2_bdd100k_roads.md`; files in `experiments/reports/E2_bdd100k_roads/` and `experiments/reports/E1_vs_E2/`. E2 is listed by `/api/experiments` without code changes.

## In progress

- [ ] Dev A: validate line-crossing counts and end-to-end UI behavior on a representative real video with detected moving objects.
- [ ] Dev A: have another team member follow the setup instructions from a clean environment and record any issues.
- [ ] Team: record a project demo with image inference and real video tracking. No demo artifact is recorded yet.
- [ ] Dev C: confirm any remaining independent work; no separate Dev C branch/PR is recorded here. Dev A's current branch contains the integrated video worker and UI.

## Decisions required

- DEC-003: decide BDD100K `rider` handling before any E4 mixed training.

## Current branches / PRs

- Dev A: `codex/project-status-pr7-merged` is pushed through `416868d` (`feat: report video processing progress`). Recent commits include local model selection (`fca6faf`) and experiment report discovery (`200fd54`); a current PR state is not recorded here.
- Dev B: dataset and training scaffolding (PR #4), threshold/model-card handoff (PR #8), E1 results (PR #10) and BDD100K/E2 setup (PR #21) are merged. E2 results are on `feature/dev-b-e2-results`.
- Dev C: no separate branch or PR recorded.

## Latest working artefacts

- E1 dataset records and split details: `experiments/reports/E1_coco_baseline/run_record.json`.
- E2 report: [E2 BDD100K road scenes](docs/experiment_reports/E2_bdd100k_roads.md). E2 `best.pt` is on Dev B's Drive (`MyDrive/VisionTrack-AI/runs/E2_bdd100k_roads/train/weights/best.pt`, sha256 `2853397ef4eb17a727e4ed5b2207640f6a30ca5f9ca74739037a390a57c91d99`).
- E1 report: [E1 COCO baseline](docs/experiment_reports/E1_coco_baseline.md).
- E1 checkpoint: `best.pt` remains outside Git under ignored `artifacts/checkpoints/E1_coco_baseline/`; its SHA-256 was verified against the run record and model card, which is stored beside the checkpoint.
- Demo: not available.

## Next milestone

- Target date: Not set.
- Acceptance criteria: validate image and video workflows through the UI with a real clip; confirm track IDs and line counts; record a demo; have another team member reproduce setup. See [the four-week plan](docs/implementation.md).
