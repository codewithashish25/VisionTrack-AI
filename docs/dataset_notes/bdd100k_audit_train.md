# Source audit: bdd100k

- File: `train`
- Images: 70000; annotations with boxes: 1288405; images with no boxes: 0
- Mapping status in class_map.yaml: **verified** (taxonomy 1.0)
- Labels without box2d (skipped): 654799

| Source label | Annotations | Images | Crowd | Current treatment |
|---|---:|---:|---:|---|
| car | 714121 | 69201 | 0 | -> car |
| traffic sign | 239961 | 57243 | 0 | excluded |
| traffic light | 186301 | 39279 | 0 | excluded |
| person | 91435 | 22104 | 0 | -> person |
| truck | 30012 | 18915 | 0 | -> truck |
| bus | 11688 | 9003 | 0 | -> bus |
| bike | 7227 | 4350 | 0 | -> bicycle |
| rider | 4522 | 3590 | 0 | excluded |
| motor | 3002 | 2284 | 0 | -> motorcycle |
| train | 136 | 105 | 0 | excluded |

**Warning:** mapped labels not found in this file: bicycle, motorcycle, pedestrian. Check the label names before training.
