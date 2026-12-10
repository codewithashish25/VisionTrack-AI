# E1: COCO baseline (YOLO11n)

Status: Complete (2026-12-10)
Owner: Dev B
Config: [`experiments/configs/E1_coco_baseline.yaml`](../../experiments/configs/E1_coco_baseline.yaml)
Run files: [`experiments/reports/E1_coco_baseline/`](../../experiments/reports/E1_coco_baseline/) (`run_record.json`, `model_card.json`, `model_card.md`)

## Purpose

A general-purpose baseline for the six VisionTrack classes, trained only on COCO. Later experiments (E2 BDD100K, E4 mixed) are compared against it.

## Setup

| Item | Value |
|---|---|
| Model | YOLO11n, starting from COCO-pretrained `yolo11n.pt` |
| Classes (taxonomy 1.0) | 0 person, 1 car, 2 bus, 3 truck, 4 motorcycle, 5 bicycle |
| Training | 50 epochs, imgsz 640, batch 16, seed 42, deterministic, patience 15 |
| Hardware | Google Colab, Tesla T4 (14.6 GB) |
| Software | Python 3.13.18, torch 2.14.1+cu130, Ultralytics 8.4.229, OpenCV 4.14.0 |
| Training time | 4,496 s (75 min), excluding the one-time image download |

## Data

All counts come from `run_record.json`. Splits follow [split_policy.md](../dataset_notes/split_policy.md).

| Split | Source | Images | Boxes | person | car | bus | truck | motorcycle | bicycle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | COCO train2017 subset | 7,560 | 34,018 | 26,309 | 4,505 | 622 | 997 | 841 | 744 |
| val | 10% held out from the same pool | 840 | 3,843 | 3,047 | 480 | 61 | 117 | 81 | 57 |
| **test** | **COCO val2017** (official val, never used for training or tuning) | 1,000 | 4,622 | 3,535 | 592 | 87 | 137 | 164 | 107 |

The training pool is 8,000 images that contain at least one target class, plus 5% background images. `person` makes up 77% of the training boxes.

## Protocol

- The confidence threshold is chosen on **val** (best mean-over-classes F1), and test precision, recall and F1 are reported at that same threshold (DEC-007). mAP doesn't depend on a threshold.
- NMS IoU is the Ultralytics default of 0.7 and wasn't tuned.
- The test split was used once, after training, to evaluate `best.pt`.

## Results (test split, 1,000 images)

**mAP@0.5 = 0.536 · mAP@0.5:0.95 = 0.348**

At the recommended confidence of **0.342**: precision **0.681**, recall **0.453**, F1 **0.537**.

| Class | AP@0.5 | AP@0.5:0.95 | Precision | Recall | F1 | Test boxes |
|---|---:|---:|---:|---:|---:|---:|
| person | 0.719 | 0.471 | 0.787 | 0.611 | 0.688 | 3,535 |
| car | 0.500 | 0.297 | 0.681 | 0.399 | 0.503 | 592 |
| bus | 0.647 | 0.561 | 0.675 | 0.621 | 0.647 | 87 |
| truck | 0.373 | 0.257 | 0.599 | 0.299 | 0.399 | 137 |
| motorcycle | 0.588 | 0.294 | 0.660 | 0.469 | 0.549 | 164 |
| bicycle | 0.392 | 0.206 | 0.686 | 0.318 | 0.434 | 107 |

For comparison, the **val** split gave mAP@0.5 0.603 and F1 0.611 at the same threshold. Val comes from the same COCO train pool the model learned from, so the lower test numbers are the expected gap, and the test numbers are the ones to quote.

## Findings

1. **Precision is reasonable, recall is low.** At the recommended threshold the model is right about 68% of the time when it fires, but it finds fewer than half of all objects (recall 0.45).
2. **Vehicles are the weak point.** Car (0.40), truck (0.30) and bicycle (0.32) recall are the lowest. COCO vehicles are often small and partly hidden, and YOLO11n at 640 px is the smallest model in the family.
3. **The data is heavily imbalanced.** Person has 26k training boxes, while bus has 622 and bicycle 744. Person scores best on every metric.
4. **Bus, truck and bicycle numbers are noisy.** They rest on only 87–137 test boxes each, so differences of a few points between runs aren't meaningful.
5. **Training had levelled off.** Validation mAP@0.5 stayed around 0.60–0.61 over the last epochs, and all 50 epochs ran (early stopping, patience 15, didn't trigger).

## Limitations

- Trained and tested on COCO, which is general photos. Accuracy on CCTV or traffic-camera footage (the project's target) **has not been measured**.
- COCO labels partial people (such as a hand) as `person`, so expect some detections on body parts.
- A single run with one seed, so there are no confidence intervals.

## Recommendations

- **E2 (BDD100K)** is the important next step: it's dash-camera road footage, much closer to the target domain, and should help most with car, truck and bicycle recall. It's blocked on BDD100K registration and download.
- If E2 recall on vehicles is still low, try **YOLO11s** (the GPU smoke test shows plenty of free VRAM; see [colab_environment.md](../dataset_notes/colab_environment.md)) or a larger input size.
- For a deployment that values finding vehicles over avoiding false alarms, the backend can use a lower confidence than 0.342. Measure the trade-off on val first.

## Checkpoint and handoff (for Dev A)

| Item | Value |
|---|---|
| Checkpoint | `best.pt` (not in Git; DEC-006) |
| Location | Google Drive, `MyDrive/VisionTrack-AI/runs/E1_coco_baseline/train/weights/best.pt` (Dev B's Drive) |
| sha256 | `06cee94d685161658884d51e10eec3da13717f3378e1226179f5450f10ce028f` |
| Model card | [`model_card.json`](../../experiments/reports/E1_coco_baseline/model_card.json): place it next to `best.pt` so the backend picks up conf 0.342, iou 0.7 and imgsz 640 |

Before loading, check the file with `sha256sum best.pt` (or `Get-FileHash best.pt` on Windows) and compare it with the value above.
