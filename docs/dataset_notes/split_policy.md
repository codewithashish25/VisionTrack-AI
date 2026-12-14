# Split policy (Dev B)

Follows docs/architecture.md §5.6.

| Project split | Built from | Used for |
|---|---|---|
| train | official `train`, minus the val hold-out | weight updates |
| val | seeded hold-out (default 10%) of the official `train` subset | YOLO early stopping / checkpoint selection |
| test | official `val` (COCO val2017, BDD100K val) | final numbers only — never training, tuning or threshold choice |

Why: COCO and BDD100K do not publish test labels, so the official `val` split is the only labelled data guaranteed to be independent of `train`.

Rules enforced in code:

- Subset selection and hold-out are seeded (`seed: 42`) and sorted by source image id first, so the same config always gives the same images (`records_sha256` in every manifest proves it).
- `export-yolo` raises `LeakageError` if one source image appears in two splits.
- Cross-dataset comparisons use a common test set with the same class list and protocol; results from different class sets or test sets are not compared as equivalent.
- BDD100K: images from the same drive (`<drive>-<clip>` names) are held out together (`val_group_by: bdd100k_drive`), because 60% of train images share a drive with another image. The official train/val splits are already drive-disjoint apart from 5 images.
- Video datasets (later: VisDrone, UA-DETRAC, MOT17) must be split by sequence, not by frame. The current adapters are image datasets; add sequence-level splitting before using a video dataset.
