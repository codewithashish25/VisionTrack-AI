# Dataset report: test

- Source: **bdd100k**, split `val`
- Annotation file: `val` (sha256 `e9cd7c76df5cc2eb…`)
- Taxonomy version: 1.0; mapping status: **verified**
- Selection: max_images=1000, seed=42, background_fraction=0.0, image checks=True
- Created: 2026-12-22T14:38:35+00:00; code commit: `141595ed6f9074ae8c5a058a7173af4cad08f95f`

## Images

| Check | Count |
|---|---:|
| In source file | 10000 |
| Selected for checking | 1000 |
| Kept | 1000 |
| Missing file | 0 |
| Unreadable / corrupt | 0 |
| Size differs from annotation | 0 |
| Dropped: no valid target boxes left | 0 |
| Duplicate image ids | 0 |

## Annotations

| Check | Count |
|---|---:|
| In source file (all images) | 185578 |
| Kept | 12440 |
| Crowd regions skipped | 0 |
| Boxes clipped to image bounds | 172 |

## Per-class counts (kept)

| Class | Annotations | Images |
|---|---:|---:|
| car | 10246 | 996 |
| person | 1491 | 349 |
| truck | 401 | 273 |
| bus | 155 | 127 |
| bicycle | 98 | 61 |
| motorcycle | 49 | 38 |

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
| traffic sign | 3643 |
| traffic light | 2799 |
| rider | 83 |
| train | 2 |

Full counts are in manifest.json under stats.excluded_labels.
