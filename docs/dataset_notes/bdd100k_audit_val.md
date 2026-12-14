# Source audit: bdd100k

- File: `val`
- Images: 10000; annotations with boxes: 185578; images with no boxes: 0
- Mapping status in class_map.yaml: **verified** (taxonomy 1.0)
- Labels without box2d (skipped): 93711

| Source label | Annotations | Images | Crowd | Current treatment |
|---|---:|---:|---:|---|
| car | 102540 | 9879 | 0 | -> car |
| traffic sign | 34915 | 8221 | 0 | excluded |
| traffic light | 26891 | 5653 | 0 | excluded |
| person | 13265 | 3220 | 0 | -> person |
| truck | 4247 | 2689 | 0 | -> truck |
| bus | 1597 | 1242 | 0 | -> bus |
| bike | 1007 | 578 | 0 | -> bicycle |
| rider | 649 | 515 | 0 | excluded |
| motor | 452 | 334 | 0 | -> motorcycle |
| train | 15 | 14 | 0 | excluded |

**Warning:** mapped labels not found in this file: bicycle, motorcycle, pedestrian. Check the label names before training.
