# BDD100K — dataset notes

| Item | Value |
|---|---|
| Role | E2 road-scene model; part of E4 mixed training |
| Release | BDD100K 100K images + 2020 detection labels (`det_20`, Scalabel JSON) |
| Access | Requires free registration on the official BDD100K download site (links from https://doc.bdd100k.com). Cannot be scripted. |
| Mapping status | **Proposed** — category names from the official docs, not yet checked against a downloaded label file |
| Download status | **Not downloaded** (as of 2026-12-07) |

## Licence / terms

- Data is released under the **BDD100K License** (University of California): use, copy and modify for educational, research and not-for-profit purposes. Wording seen via mirrors that quote it; the official page `https://doc.bdd100k.com/license.html` could not be fetched on 2026-12-07. **Re-read it when downloading** and update this note.
- The toolkit repository (`github.com/bdd100k/bdd100k`) is BSD-3-Clause; that covers code, not the data.
- Do not commit BDD100K images or labels to Git.

## Detection categories (official docs)

`pedestrian, rider, car, truck, bus, train, motorcycle, bicycle, traffic light, traffic sign`

| Source label | Unified class | Notes |
|---|---|---|
| pedestrian | person | DEC-002 |
| car | car | |
| bus | bus | |
| truck | truck | |
| motorcycle | motorcycle | |
| bicycle | bicycle | |
| rider | — excluded | person on a bike/motorcycle; architecture §5.4 forbids auto-mapping. DEC-003 |
| train, traffic light, traffic sign | — excluded | no unified class |

## Format and conversion

- File: a JSON list of frames `{name, attributes, labels[]}`; each label has `category` and `box2d {x1, y1, x2, y2}` in pixels.
- Scalabel `box2d` includes the pixel at (x2, y2), so the adapter converts to the canonical exclusive box `[x1, y1, x2 + 1, y2 + 1]`. Effect ≤ 1 px.
- Image size is read from each image file (the label file may not include it). The docs state 1280×720; the pipeline checks every file instead of assuming it.
- Labels with no `box2d` (polygons from other tasks) are skipped and counted.

## Before E2 can run

1. Register and download the 100K images (train, val) and the det_20 labels.
2. `python -m src.datasets.cli audit --dataset bdd100k --annotations <det_train.json>` and check that every mapped label appears and nothing unexpected does.
3. If it matches, set `status: verified` and `verified_from` in `configs/class_map.yaml`, and commit the audit output here.
4. Fix the paths in `experiments/configs/E2_bdd100k_roads.yaml` to match the downloaded files.

## Open questions

- DEC-003: excluding `rider` leaves riders unlabelled in BDD images, while COCO labels riders as `person`. That conflict matters for E4 (mixed training). Decide before E4.
- Each 100K image is documented as one key frame per video, so a random image-level train/val split should not leak frames from the same clip. Verify with the `videoName`/name fields after download.
