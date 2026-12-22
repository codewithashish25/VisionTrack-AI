# Dataset report: train_pool

- Source: **bdd100k**, split `train`
- Annotation file: `train` (sha256 `bed5aac0c31848ca…`)
- Taxonomy version: 1.0; mapping status: **verified**
- Selection: max_images=8000, seed=42, background_fraction=0.0, image checks=True
- Created: 2026-12-22T14:38:22+00:00; code commit: `141595ed6f9074ae8c5a058a7173af4cad08f95f`

## Images

| Check | Count |
|---|---:|
| In source file | 70000 |
| Selected for checking | 8000 |
| Kept | 8000 |
| Missing file | 0 |
| Unreadable / corrupt | 0 |
| Size differs from annotation | 0 |
| Dropped: no valid target boxes left | 0 |
| Duplicate image ids | 0 |

## Annotations

| Check | Count |
|---|---:|
| In source file (all images) | 1288405 |
| Kept | 98522 |
| Crowd regions skipped | 0 |
| Boxes clipped to image bounds | 1465 |

## Per-class counts (kept)

| Class | Annotations | Images |
|---|---:|---:|
| car | 82576 | 7960 |
| person | 10192 | 2530 |
| truck | 3347 | 2140 |
| bus | 1261 | 997 |
| bicycle | 812 | 476 |
| motorcycle | 334 | 243 |

## Source labels mapped

| Source label | Unified class |
|---|---|
| person | person |
| pedestrian | person |
| car | car |
| bus | bus |
| truck | truck |
| motor | motorcycle |
| motorcycle | motorcycle |
| bike | bicycle |
| bicycle | bicycle |

## Excluded source labels (in kept images)

| Source label | Annotations |
|---|---:|
| traffic sign | 27452 |
| traffic light | 21350 |
| rider | 481 |
| train | 18 |

Full counts are in manifest.json under stats.excluded_labels.
