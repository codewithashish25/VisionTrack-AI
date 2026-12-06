"""Lazy YOLO model loading and conversion to the canonical response schema."""

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image

from backend.app.schemas import Detection, FrameDetections


class ModelUnavailable(RuntimeError):
    """Raised when no usable model checkpoint is configured."""


@lru_cache(maxsize=1)
def _load_model() -> Any:
    model_path = os.getenv("VISIONTRACK_MODEL_PATH")
    if not model_path:
        raise ModelUnavailable("No model is configured; set VISIONTRACK_MODEL_PATH")

    checkpoint = Path(model_path).expanduser()
    if not checkpoint.is_file():
        raise ModelUnavailable("Configured model checkpoint does not exist")

    try:
        from ultralytics import YOLO

        return YOLO(str(checkpoint))
    except Exception as exc:
        raise ModelUnavailable("Configured model could not be loaded") from exc


def _class_name(names: Any, class_id: int) -> str:
    try:
        return str(names[class_id])
    except (KeyError, IndexError, TypeError):
        return str(class_id)


def predict_image(image: Image.Image) -> FrameDetections:
    """Run the configured YOLO checkpoint and normalize its first result."""
    model = _load_model()
    results = model.predict(source=image, verbose=False)
    if not results:
        return FrameDetections(
            frame_index=0,
            image_width=image.width,
            image_height=image.height,
            detections=[],
        )

    result = results[0]
    boxes = result.boxes
    detections: list[Detection] = []
    if boxes is not None:
        names = result.names
        for box in boxes:
            class_id = int(box.cls.item())
            coordinates = tuple(float(value) for value in box.xyxy[0].tolist())
            detections.append(
                Detection(
                    class_id=class_id,
                    class_name=_class_name(names, class_id),
                    confidence=float(box.conf.item()),
                    bbox_xyxy=coordinates,
                )
            )

    return FrameDetections(
        frame_index=0,
        image_width=image.width,
        image_height=image.height,
        detections=detections,
    )
