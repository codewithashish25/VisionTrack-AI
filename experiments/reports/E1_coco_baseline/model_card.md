# Model card: E1-coco_baseline-2026-12-10

- Checkpoint: `best.pt` — sha256 `06cee94d685161658884d51e10eec3da13717f3378e1226179f5450f10ce028f`
- Base model: yolo11n.pt; Ultralytics 8.4.229
- Taxonomy 1.0: 0=person, 1=car, 2=bus, 3=truck, 4=motorcycle, 5=bicycle
- Input size: 640
- Recommended inference: conf=0.342 (val split, max mean-over-classes F1), iou=0.7 (Ultralytics default; not tuned)

## Test metrics

- Split: test (held out; official source val split, see docs/dataset_notes/split_policy.md); 1000 images
- mAP@0.5: 0.5364 · mAP@0.5:0.95: 0.3479
- At conf=0.342: precision 0.6814, recall 0.4528, F1 0.5366

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| person | 0.7868 | 0.6107 | 0.6876 |
| car | 0.6813 | 0.3986 | 0.503 |
| bus | 0.6753 | 0.6207 | 0.6469 |
| truck | 0.5987 | 0.2993 | 0.3991 |
| motorcycle | 0.66 | 0.4695 | 0.5487 |
| bicycle | 0.6862 | 0.3178 | 0.4344 |

## Known limitations

- Trained on a COCO subset (general photos), not on CCTV or traffic-camera footage.
- COCO labels partial people (e.g. a hand) as person; expect some person detections on body parts.
- Only 87 'bus' boxes in the test split; its per-class numbers are noisy.
- Tested only on coco val images; accuracy on other camera types (CCTV, drone, night) is unmeasured.
