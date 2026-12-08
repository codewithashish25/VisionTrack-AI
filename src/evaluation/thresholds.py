"""Choose a confidence threshold on val, then report test numbers at that threshold.

Ultralytics' summary precision/recall are taken at the confidence that maximises
F1 *on the split being evaluated*. On the test split that is a small form of
tuning on test data. Here the threshold is chosen on val only, and test
precision/recall/F1 are read from the test curves at that same threshold.

Works on any object with Ultralytics' `DetMetrics.box` curve attributes:
  px          (N,)   confidence grid, 0..1
  p_curve     (C, N) precision per class present in the split, at each confidence
  r_curve     (C, N) recall
  f1_curve    (C, N) F1
  ap_class_index (C,) class id of each curve row
"""

from __future__ import annotations

from typing import Any

import numpy as np


def select_confidence(box: Any) -> dict[str, float]:
    """Return the confidence with the highest mean-over-classes F1 on this split."""
    mean_f1 = np.asarray(box.f1_curve).mean(axis=0)
    i = int(mean_f1.argmax())
    return {"confidence": round(float(box.px[i]), 3), "mean_f1": round(float(mean_f1[i]), 4)}


def metrics_at_confidence(box: Any, conf: float, names: list[str]) -> dict[str, Any]:
    """Precision, recall and F1 (mean over classes present, and per class) at `conf`."""
    px = np.asarray(box.px)
    i = int(np.abs(px - conf).argmin())
    p = np.asarray(box.p_curve)[:, i]
    r = np.asarray(box.r_curve)[:, i]
    f1 = np.asarray(box.f1_curve)[:, i]
    per_class = {
        names[int(c)]: {
            "precision": round(float(p[k]), 4),
            "recall": round(float(r[k]), 4),
            "f1": round(float(f1[k]), 4),
        }
        for k, c in enumerate(box.ap_class_index)
    }
    return {
        "confidence": round(float(px[i]), 3),
        "precision": round(float(p.mean()), 4),
        "recall": round(float(r.mean()), 4),
        "f1": round(float(f1.mean()), 4),
        "per_class": per_class,
        "classes_absent_from_split": [n for j, n in enumerate(names) if j not in set(map(int, box.ap_class_index))],
    }
