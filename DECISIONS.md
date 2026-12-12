# VisionTrack AI — Decisions

The current project direction is described in [docs/architecture.md](docs/architecture.md); exact dependency versions, dataset releases, and class mappings remain open until verified and recorded.

Use this template for accepted decisions:

```markdown
## DEC-XXX: Short decision title

Date:
Status: Proposed / Accepted / Rejected / Superseded
Owner:
Context:
Options considered:
Decision:
Reason:
Impact:
Follow-up tasks:
```

## DEC-001: COCO 2017 → unified class mapping

Date: 2026-12-07
Status: Accepted
Owner: Dev B (implementation authority delegated by Dev A, 2026-12-07)
Context: Taxonomy v1.0 needs source mappings read from real annotation metadata.
Options considered: map by COCO category id; map by category name.
Decision: Map by name, verified against `instances_val2017.json`: person(1)→person, car(3)→car, bus(6)→bus, truck(8)→truck, motorcycle(4)→motorcycle, bicycle(2)→bicycle. Skip `iscrowd=1` regions. Exclude the other 74 categories.
Reason: Names are read from the file at load time, so non-contiguous COCO ids cannot be mis-typed. Crowd boxes cover groups, not single objects.
Impact: `configs/class_map.yaml` coco mapping `status: verified`. Evidence: `docs/dataset_notes/coco.md`, `coco_val2017_audit.md`.
Follow-up tasks: None.

## DEC-002: BDD100K `pedestrian` → `person`

Date: 2026-12-07
Status: Accepted (mapping status stays `proposed` until checked on the downloaded label file)
Owner: Dev B (delegated authority)
Context: BDD100K has no `person` class; `pedestrian` is a person on foot.
Decision: Map `pedestrian` to `person`. Map car, bus, truck, motorcycle, bicycle by identical name. Exclude train, traffic light, traffic sign.
Reason: `pedestrian` is a strict subset of COCO's `person`, so the mapping is semantically safe.
Impact: E2 trains on 6 classes.
Follow-up tasks: run `audit` on det_20 labels after download; set status to verified.

## DEC-003: BDD100K `rider` (open)

Date: 2026-12-07
Status: Proposed — decide before E4 (mixed COCO + BDD100K)
Owner: Dev B
Context: architecture §5.4 says not to map `rider` to `person` automatically. COCO labels riders as `person`.
Options considered: (a) exclude `rider` (current default); (b) map `rider`→`person` for all BDD experiments; (c) drop BDD images containing riders.
Decision: (a) for now.
Reason: follows the architecture rule; E2 alone is not harmed much.
Impact: in E4, riders would be `person` in COCO images and unlabelled background in BDD images — conflicting supervision. Option (b) is the recommended fix for E4 if the team agrees.
Follow-up tasks: decide with Dev A before E4.

## DEC-004: Splits — official val is the test set

Date: 2026-12-07
Status: Accepted
Owner: Dev B (delegated authority)
Context: COCO and BDD100K do not publish test labels.
Decision: test = official `val`; val = seeded 10% hold-out of the official `train` subset. Details in `docs/dataset_notes/split_policy.md`.
Reason: keeps the test set fully independent of anything used for training or checkpoint selection.
Impact: reported test metrics are on official val images; this must be stated with every result.
Follow-up tasks: None.

## DEC-005: Training stack pins and starting model

Date: 2026-12-07
Status: Accepted for the first runs; revisit after the Colab GPU smoke test
Owner: Dev B (delegated authority)
Decision: `ultralytics==8.4.229`, start from COCO-pretrained `yolo11n.pt`, imgsz 640, seed 42, deterministic. Pins in `requirements-training.txt`; torch left to the Colab CUDA build.
Reason: smallest model fits free Colab; verified end to end on CPU with these pins.
Impact: E1/E2 configs use these values; `run_record.json` records actual runtime versions.
Follow-up tasks: run `notebooks/00_colab_gpu_smoke_test.ipynb`; consider `yolo11s` if VRAM allows.

## DEC-006: Dataset and checkpoint storage

Date: 2026-12-07
Status: Accepted (Dev B workspace); team-wide sharing method still to agree
Owner: Dev B
Decision: raw datasets, prepared manifests and training runs live on Google Drive under `MyDrive/VisionTrack-AI/` (`datasets/`, `runs/`). Git holds code, configs, reports and run records only.
Reason: no local GPU; Colab disk is temporary; datasets and weights must stay out of Git.
Impact: Dev A receives checkpoints as a Drive path/share link plus sha256 (implementation.md §5.3).
Follow-up tasks: agree with Dev A how `best.pt` is shared for backend integration.

## DEC-007: Confidence threshold chosen on val; test P/R/F1 reported at that threshold

Date: 2026-12-08
Status: Accepted
Owner: Dev B (delegated authority)
Context: Ultralytics' summary precision/recall use the confidence that maximises F1 on the split being evaluated, which tunes on test when run on test. The backend also needs an approved confidence default.
Decision: Pick the confidence with the best mean-over-classes F1 on the val split. Report test precision/recall/F1 at that same confidence; mAP stays threshold-free. NMS IoU stays at the Ultralytics default 0.7 (not tuned). Ship both in `model_card.json` next to `best.pt`.
Reason: keeps the test set out of every choice, and gives Dev A a documented default instead of library defaults.
Impact: `run_record.json` gains `thresholds` and `val_metrics`; `test_metrics` changes shape (`at_recommended_conf`, `per_class_ap`).
Follow-up tasks: Dev A reads `recommended_inference.conf` / `.iou` and `input_size` from the model card when serving.

## DEC-008: Keep YOLO11n at batch 16 for the E1 baseline

Date: 2026-12-10
Status: Accepted
Owner: Dev B (delegated authority)
Context: The Colab GPU smoke test (DEC-005 follow-up) measured 0.65 GB peak memory for YOLO11n at imgsz 640, batch 16, on a 14.6 GB T4 ([colab_environment.md](docs/dataset_notes/colab_environment.md)).
Decision: Run E1 unchanged: YOLO11n, imgsz 640, batch 16.
Reason: E1 is the baseline the later experiments are compared against, so it should be the small, fast model. On Colab the 2 CPU cores that prepare images are the likelier bottleneck, so a larger batch alone would not save much time.
Impact: E1 results ([E1_coco_baseline.md](docs/experiment_reports/E1_coco_baseline.md)) are for YOLO11n. Memory is not a constraint for larger models.
Follow-up tasks: if vehicle recall on E2 stays low, run YOLO11s as a separate experiment.

