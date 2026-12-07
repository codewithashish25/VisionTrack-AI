# COCO 2017 — dataset notes

| Item | Value |
|---|---|
| Role | E1 general-purpose baseline; part of E4 mixed training |
| Release | COCO 2017 detection (`instances_train2017.json`, `instances_val2017.json`) |
| Source | Official `annotations_trainval2017.zip` from `http://images.cocodataset.org/annotations/` |
| Accessed | 2026-12-07 |
| Annotation file sha256 (val) | `e8c7f7908f1d7278…` (full hash in each prepared `manifest.json`) |
| Mapping status | **Verified** from `instances_val2017.json` (see `coco_val2017_audit.md`) |

## Licence / terms

- **Annotations:** COCO Consortium, Creative Commons Attribution 4.0 (as stated in COCO's terms of use; the cocodataset.org page did not render for automated reading on 2026-12-07, wording confirmed via sources quoting it).
- **Images:** COCO does not own them; they come from Flickr under per-image licences listed in the annotation file. In val2017: 1431 BY-NC-SA, 1414 BY-NC-ND, 857 BY, 630 BY-NC, 417 BY-SA, 246 BY-ND, 5 no known restrictions.
- **Consequences for this project:** academic, non-commercial use is fine. Never commit COCO images (or images with boxes drawn on them) to Git; keep them on Drive. Credit COCO in the report.

## Class mapping evidence

Read from the `categories` array of `instances_val2017.json` on 2026-12-07:

| Unified class | COCO category id | COCO name | Supercategory |
|---|---:|---|---|
| person (0) | 1 | person | person |
| car (1) | 3 | car | vehicle |
| bus (2) | 6 | bus | vehicle |
| truck (3) | 8 | truck | vehicle |
| motorcycle (4) | 4 | motorcycle | vehicle |
| bicycle (5) | 2 | bicycle | vehicle |

The adapter matches by category **name** (read from the file), so it does not depend on the non-contiguous COCO ids. All other 74 categories are excluded and counted in every report.

## Annotation format and conversion

- `bbox` is `[x, y, width, height]` in pixels from the top-left corner → canonical `[x, y, x + width, y + height]`.
- `iscrowd = 1` marks a box around a group of objects, not a single object. These are **skipped** (counted as "Crowd regions skipped"). In val2017: 227 person, 14 car, 4 motorcycle, 2 bicycle, 2 bus and 1 truck crowd regions.
- Boxes are clipped to the image; zero-size, non-finite or < 1 px boxes are dropped and counted by reason.

## Splits

COCO test2017 labels are not public, so `val2017` is the project's held-out **test** set and validation is carved out of `train2017` (see `split_policy.md`).

## Observations from the first conversion (300 val2017 images, seed 42)

- 300/300 images present and readable; declared sizes matched every file; 0 invalid boxes; 20 crowd regions skipped; 1351 boxes kept.
- Class balance is heavily skewed to `person` (1013 of 1351 boxes); `bicycle`, `bus`, `truck` have only ~30 boxes each in a sample this size. Per-class AP for the rare classes will be noisy on small test sets — use ≥1000 test images.
- COCO labels partial people as `person` (e.g. a hand holding a phone filled the frame in one sample). This is the COCO convention, not a conversion error, and will differ from road datasets such as BDD100K.
- Visual check: boxes drawn on 8 random converted samples sat on the correct objects.
