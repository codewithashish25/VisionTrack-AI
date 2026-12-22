# Cross-domain comparison

Generated 2026-12-22T16:27:11+00:00 by `src/evaluation/cross_eval.py`. Each model is evaluated on every run's held-out test split; P/R/F1 use the model's own val-chosen confidence, mAP is threshold-free.

## mAP@0.5 (mAP@0.5:0.95)

| Model | coco test | bdd100k test |
|---|---:|---:|
| E1_coco_baseline | 0.5364 (0.3479) | 0.248 (0.1416) |
| E2_bdd100k_roads | 0.2531 (0.155) | 0.4517 (0.2709) |

## Precision / recall / F1 at each model's own threshold

| Model | conf | coco test | bdd100k test |
|---|---:|---:|---:|
| E1_coco_baseline | 0.342 | 0.6814 / 0.4528 / 0.5366 | 0.581 / 0.2107 / 0.2814 |
| E2_bdd100k_roads | 0.205 | 0.3088 / 0.3093 / 0.2909 | 0.537 / 0.4438 / 0.4777 |

## Per-class AP@0.5 on the coco test set

| Class | E1_coco_baseline | E2_bdd100k_roads |
|---|---:|---:|
| bicycle | 0.3917 | 0.1054 |
| bus | 0.6475 | 0.4473 |
| car | 0.5 | 0.4032 |
| motorcycle | 0.5876 | 0.1074 |
| person | 0.7187 | 0.2657 |
| truck | 0.3726 | 0.1894 |

## Per-class AP@0.5 on the bdd100k test set

| Class | E1_coco_baseline | E2_bdd100k_roads |
|---|---:|---:|
| bicycle | 0.1378 | 0.3001 |
| bus | 0.2458 | 0.4635 |
| car | 0.477 | 0.7208 |
| motorcycle | 0.0763 | 0.2575 |
| person | 0.3786 | 0.4835 |
| truck | 0.1727 | 0.4847 |
