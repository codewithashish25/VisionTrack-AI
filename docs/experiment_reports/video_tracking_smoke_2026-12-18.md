# Video tracking local smoke run

Date: 2026-12-18  
Owner: Dev A / Dev C  
Model: E1 COCO baseline (`E1_coco_baseline/best.pt`)  
Input: local road-traffic clip (`input.mp4`; not included in Git)  
Counting line: 46% of frame height

## Run result

The uploaded clip completed through the local API, SQLite queue, video worker,
and result retrieval flow. The worker decoded 812 frames; the container reported
815. The annotated MP4 opened and sampled frames showed detections, track IDs,
colored motion trails, and the labeled counting line.

| Metric | Result |
|---|---:|
| Frames processed | 812 |
| Detections | 11,171 |
| Unique track IDs | 418 |
| Upward line crossings | 55 |
| Downward line crossings | 0 |
| Cars | 7,488 |
| Buses | 412 |
| Trucks | 1,592 |
| Motorcycles | 882 |
| People | 797 |

## Interpretation and limits

The sampled footage shows traffic moving predominantly in one direction, so
the one-sided crossing count is plausible. This is a qualitative smoke run,
not a crossing-accuracy measurement: the clip has no ground-truth boxes or
track IDs, and the totals have not been manually counted. The difference
between reported and decoded frame counts should be checked against other
containers before treating it as a worker defect.

The uploaded source and generated video remain local under ignored
`artifacts/` storage; neither is part of this report or Git history.
