# BDD100K — dataset notes

| Item | Value |
|---|---|
| Role | E2 road-scene model; part of E4 mixed training |
| Release used | 100K images + the 2018 per-image labels (`bdd100k_labels.zip`) |
| Source | Official download page `http://bdd-data.berkeley.edu/download.html`, which links files on a UC Berkeley server (`http://128.32.162.150/bdd100k/`). No registration needed as of 2026-12-14. |
| Files | `bdd100k_images_100k.zip` (5,669,071,832 bytes), `bdd100k_labels.zip` (189,638,612 bytes), both last modified 2025-02-06 |
| Mapping status | **Verified** on all 70,000 train and 10,000 val label files (2026-12-14) |
| Audits | [`bdd100k_audit_train.md`](bdd100k_audit_train.md), [`bdd100k_audit_val.md`](bdd100k_audit_val.md) |

## Licence

Read from the official download page on 2026-12-14: Copyright 2018 The Regents of the University of California. Permission is granted to use, copy, modify and distribute for **educational, research and not-for-profit purposes** without fee; commercial use needs a licence from UC Berkeley. The copyright notice must be kept with copies.

Consequences: fine for this academic project. Never commit BDD100K images or labels to Git; keep them on Drive. Credit BDD100K (Yu et al., CVPR 2020) in the report.

## Which label file, and why not det_20

The page's "Detection 2020 Labels" link (`bdd100k_det_20_labels.zip`) currently serves about 2,000 video-frame JPEGs and **no JSON labels**, so it can't be used. The "Labels" link (`bdd100k_labels.zip`) is the original 2018 release: one JSON file per image under `100k/{train,val,test}/`. Its detection boxes are what the 2020 labels were derived from, with three classes named differently.

## Format (verified)

```json
{ "name": "c3fd58b6-04bcbef3",                      // image is <name>.jpg
  "attributes": {"weather": "overcast", "scene": "city street", "timeofday": "daytime"},
  "frames": [ { "timestamp": 10000, "objects": [
      { "category": "car", "id": 0,
        "attributes": {"occluded": false, "truncated": false, "trafficLightColor": "none"},
        "box2d": {"x1": 0.0, "y1": 104.8, "x2": 59.9, "y2": 152.2} },
      { "category": "lane/single white", "poly2d": [...] } ] } ] }
```

- One frame per file; boxes are sub-pixel floats on 1280×720 images.
- Objects without `box2d` (lanes, drivable area) are skipped and counted: 654,799 in train, 93,711 in val.
- No `crowd` flag in this release.
- The adapter reads either this folder layout or a single 2020-style JSON list (`src/datasets/adapters/bdd100k.py`).

## Class mapping (verified)

| Source label | Unified class | Train boxes | Val boxes | Notes |
|---|---|---:|---:|---|
| car | car | 714,121 | 102,540 | in 99% of images |
| person | person | 91,435 | 13,265 | a person on foot; the 2020 release calls it `pedestrian` (DEC-002) |
| truck | truck | 30,012 | 4,247 | |
| bus | bus | 11,688 | 1,597 | |
| bike | bicycle | 7,227 | 1,007 | 2020 name `bicycle` |
| motor | motorcycle | 3,002 | 452 | 2020 name `motorcycle` |
| rider | — excluded | 4,522 | 649 | DEC-003 |
| traffic sign, traffic light, train | — excluded | | | no unified class |

`configs/class_map.yaml` lists both the 2018 and 2020 spellings, so either release maps the same way. **The audit mattered:** the earlier proposed mapping used the 2020 names only, which would have silently dropped every person, bicycle and motorcycle from this release.

## Visual check

150 random val images were pulled from the image archive and converted (`prepare` with image checks): all present and readable, 1,916 target boxes kept, 32 clipped to the frame, none invalid. Boxes drawn on random samples sit on the right objects, including at night; a `bike` → bicycle box and a `person` box on a night street were checked at full size.

## Splits and leakage

- Image names are `<drive>-<clip>`. The **official** train and val splits are almost drive-disjoint (1 drive, 5 val images shared), so the official val split is safe as the test set.
- Inside train, 41,845 of 70,000 images share a drive with at least one other image. A random hold-out would put near-identical frames in both train and val, so E2 holds out whole drives (`val_group_by: bdd100k_drive`; see `split_policy.md`).

## Things to keep in mind when reading E2 results

- Riders are unlabelled (DEC-003). A model that detects a rider as `person` gets a false positive on BDD100K; this especially affects E1 evaluated on BDD100K.
- Class imbalance: cars dominate; motorcycle and bicycle have a few hundred test boxes at most, so their per-class numbers are noisy.
- Many cars are tiny (distant traffic). E2 trains at imgsz 640 like E1, which downsizes 1280×720 frames by half.
