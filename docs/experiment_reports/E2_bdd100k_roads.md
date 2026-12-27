# E2: BDD100K road scenes (YOLO11n)

Status: Complete (2026-12-22)
Owner: Dev B
Config: [`experiments/configs/E2_bdd100k_roads.yaml`](../../experiments/configs/E2_bdd100k_roads.yaml)
Run files: [`experiments/reports/E2_bdd100k_roads/`](../../experiments/reports/E2_bdd100k_roads/) (`run_record.json`, `model_card.json`, `model_card.md`, data reports)
Comparison files: [`experiments/reports/E1_vs_E2/`](../../experiments/reports/E1_vs_E2/) (`comparison.md`, `comparison.json`)

## Purpose

To find out how much road-scene training data helps on road footage, compared with the general COCO baseline (E1). Settings match E1 exactly, so only the training data changes. Both models are then tested on both test sets, which shows what each gains and loses.

## Setup

| Item | Value |
|---|---|
| Model | YOLO11n, starting from COCO-pretrained `yolo11n.pt` (same as E1) |
| Classes (taxonomy 1.0) | 0 person, 1 car, 2 bus, 3 truck, 4 motorcycle, 5 bicycle |
| Training | 50 epochs max, imgsz 640, batch 16, seed 42, deterministic, patience 15 (same as E1) |
| Hardware | Google Colab, Tesla T4 (14.6 GB) |
| Software | Python 3.13.18, torch 2.14.1+cu130, Ultralytics 8.4.229, OpenCV 4.14.0 |
| Training time | 6,192 s (103 min) recorded in the session that finished training |
| Data | BDD100K 100K images with the 2018 per-image labels (DEC-009) |

## Data

All counts come from `run_record.json`. Splits follow [split_policy.md](../dataset_notes/split_policy.md).

| Split | Source | Images | Boxes | person | car | bus | truck | motorcycle | bicycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | BDD100K train subset | 7,200 | 88,929 | 9,245 | 74,476 | 1,151 | 3,045 | 299 | 713 |
| val | 10% held out by **whole drives** from the same pool (DEC-010) | 800 | 9,593 | 947 | 8,100 | 110 | 302 | 35 | 99 |
| **test** | **BDD100K official val** (never used for training or tuning) | 1,000 | 12,440 | 1,491 | 10,246 | 155 | 401 | 49 | 98 |

- The pool is 8,000 seeded images from the 70,000 train images. All 8,000 passed the image checks, with none missing, corrupt or the wrong size.
- `car` makes up 84% of the training boxes. This is the reverse of E1, where `person` was 77%.
- Excluded labels in the training pool: traffic sign (27,452), traffic light (21,350), rider (481) and train (18). Riders are left out on purpose (DEC-003).

## Protocol

- Same as E1 (DEC-007). The confidence threshold is chosen on val (best mean-over-classes F1), and test precision, recall and F1 are reported at that threshold. NMS IoU is the default 0.7.
- Cross-domain test (`src/evaluation/cross_eval.py`): E1 and E2 are each evaluated on both the COCO test set and the BDD100K test set. Each model keeps its **own** threshold, so nothing is tuned on a test set. mAP doesn't depend on a threshold, so it's the fairest number for comparing the two models.

## Results (BDD100K test split, 1,000 images)

**mAP@0.5 = 0.452 · mAP@0.5:0.95 = 0.271**

At the recommended confidence of **0.205**: precision **0.537**, recall **0.444**, F1 **0.478**.

| Class | AP@0.5 | AP@0.5:0.95 | Precision | Recall | F1 | Test boxes |
|---|---:|---:|---:|---:|---:|---:|
| person | 0.484 | 0.213 | 0.563 | 0.472 | 0.513 | 1,491 |
| car | 0.721 | 0.440 | 0.633 | 0.712 | 0.670 | 10,246 |
| bus | 0.464 | 0.369 | 0.553 | 0.452 | 0.497 | 155 |
| truck | 0.485 | 0.347 | 0.505 | 0.488 | 0.496 | 401 |
| motorcycle | 0.258 | 0.110 | 0.514 | 0.245 | 0.332 | 49 |
| bicycle | 0.300 | 0.146 | 0.456 | 0.296 | 0.359 | 98 |

The **val** split gave mAP@0.5 0.462 and F1 0.480, very close to test. E1's val-to-test gap was much larger (0.603 to 0.536). Holding out whole drives (DEC-010) kept near-duplicate frames out of val, so val is now an honest preview of test.

## E1 vs E2 on both test sets

### mAP@0.5 (mAP@0.5:0.95)

| Model | COCO test | BDD100K test |
|---|---:|---:|
| E1 (COCO) | **0.536** (0.348) | 0.248 (0.142) |
| E2 (BDD100K) | 0.253 (0.155) | **0.452** (0.271) |

### Per-class AP@0.5 on the BDD100K test set

| Class | E1 | E2 | Change |
|---|---:|---:|---:|
| person | 0.379 | 0.484 | +0.105 |
| car | 0.477 | 0.721 | +0.244 |
| bus | 0.246 | 0.464 | +0.218 |
| truck | 0.173 | 0.485 | +0.312 |
| motorcycle | 0.076 | 0.258 | +0.181 |
| bicycle | 0.138 | 0.300 | +0.162 |

### Precision / recall / F1 at each model's own threshold

| Model | conf | COCO test | BDD100K test |
|---|---:|---:|---:|
| E1 | 0.342 | 0.681 / 0.453 / 0.537 | 0.581 / 0.211 / 0.281 |
| E2 | 0.205 | 0.309 / 0.309 / 0.291 | 0.537 / 0.444 / 0.478 |

## Findings

1. **Road data nearly doubles accuracy on road footage.** On the BDD100K test set, mAP@0.5 goes from 0.248 (E1) to 0.452 (E2), and recall from 0.21 to 0.44. E1 misses most road objects. At its threshold it found only 36% of cars, 4% of motorcycles and 6% of bicycles.
2. **Every class improves, vehicles most.** Truck (+0.31), car (+0.24) and bus (+0.22) gain the most AP. Car is now E2's strongest class (AP 0.72, recall 0.71) because it has 74k training boxes.
3. **The gain doesn't carry over to general photos.** On COCO, E2 drops to 0.253 mAP@0.5, against E1's 0.536. Person (0.719 → 0.266) and motorcycle (0.588 → 0.107) fall the most. Each model is good at the camera view it was trained on, and neither is a general model.
4. **Two-wheelers are still weak.** Motorcycle (AP 0.26, recall 0.24) and bicycle (AP 0.30, recall 0.30) score lowest. Their training boxes are few (299 and 713). Riders are unlabelled in BDD100K (DEC-003), and that probably causes confusion on exactly these scenes. Test numbers rest on only 49 and 98 boxes, so they're noisy.
5. **The threshold is lower than E1's.** E2's val-chosen confidence is 0.205, against E1's 0.342. The two models' scores aren't on the same scale, so the backend must use each model's own `model_card.json` and not one shared threshold.

## Limitations

- BDD100K is front-facing dashcam footage. Fixed overhead CCTV, traffic cameras and drone views **have not been measured**.
- The test set mixes day, night and weather, and results aren't broken down by those conditions.
- Frames are 1280×720 but training ran at 640 px (kept equal to E1), so many distant cars are only a few pixels tall.
- Riders are unlabelled. A rider detected as `person` counts as a false positive.
- A single run with one seed, so there are no confidence intervals.

## Recommendations

- **For road and traffic video, use E2.** For general images, keep E1. Dev A's model selector already lets the user choose. A sensible default for the Video Lab would be E2, but that's Dev A's call.
- **E4 (mixed COCO + BDD100K)** is the natural next experiment, to get one model that keeps most of both. It first needs the DEC-003 decision on riders.
- To lift motorcycle and bicycle, try a larger input size (960 or 1280, which suits 720p frames) or **YOLO11s**. The T4 used only 0.65 GB for YOLO11n at batch 16, so there's room.
- Before trusting E2 on Dev A's CCTV-style clip, look at a few annotated frames. Road footage from a fixed camera is still a different view from dashcam.

## Checkpoint and handoff (for Dev A)

| Item | Value |
|---|---|
| Checkpoint | `best.pt` (not in Git; DEC-006) |
| Location | Google Drive, `MyDrive/VisionTrack-AI/runs/E2_bdd100k_roads/train/weights/best.pt` (Dev B's Drive) |
| sha256 | `2853397ef4eb17a727e4ed5b2207640f6a30ca5f9ca74739037a390a57c91d99` |
| Model card | [`model_card.json`](../../experiments/reports/E2_bdd100k_roads/model_card.json): place it next to `best.pt` so the backend picks up conf 0.205, iou 0.7 and imgsz 640 |
| Evaluation tab | `experiments/reports/E2_bdd100k_roads/model_card.json` is picked up by `/api/experiments` with no code change (checked locally: E1 and E2 both listed) |

Before loading, check the file with `sha256sum best.pt` (or `Get-FileHash best.pt` on Windows) and compare it with the value above. Give the checkpoint a folder of its own (for example `artifacts/checkpoints/E2_bdd100k_roads/`) so its model card doesn't overwrite E1's.
