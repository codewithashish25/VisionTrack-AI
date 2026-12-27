# Model card: E2-bdd100k_roads-2026-12-22

- Checkpoint: `best.pt` — sha256 `2853397ef4eb17a727e4ed5b2207640f6a30ca5f9ca74739037a390a57c91d99`
- Base model: yolo11n.pt; Ultralytics 8.4.229
- Taxonomy 1.0: 0=person, 1=car, 2=bus, 3=truck, 4=motorcycle, 5=bicycle
- Input size: 640
- Recommended inference: conf=0.205 (val split, max mean-over-classes F1), iou=0.7 (Ultralytics default; not tuned)

## Test metrics

- Split: test (held out; official source val split, see docs/dataset_notes/split_policy.md); 1000 images
- mAP@0.5: 0.4517 · mAP@0.5:0.95: 0.2709
- At conf=0.205: precision 0.537, recall 0.4438, F1 0.4777

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| person | 0.5626 | 0.4715 | 0.513 |
| car | 0.6327 | 0.7115 | 0.6698 |
| bus | 0.5529 | 0.4516 | 0.4972 |
| truck | 0.5046 | 0.4876 | 0.496 |
| motorcycle | 0.5137 | 0.2449 | 0.3317 |
| bicycle | 0.4557 | 0.2959 | 0.3588 |

## Known limitations

- BDD100K riders are unlabelled (DEC-003); riders on bikes/motorcycles may be missed as person.
- Dashcam viewpoint; overhead CCTV and drone views are unmeasured.
- Trained at imgsz 640 on 1280x720 frames (kept equal to E1); many BDD100K cars are only a few pixels tall at that scale.
- Only 49 'motorcycle' boxes in the test split; its per-class numbers are noisy.
- Only 98 'bicycle' boxes in the test split; its per-class numbers are noisy.
- Tested only on bdd100k val images; accuracy on other camera types (CCTV, drone, night) is unmeasured.
