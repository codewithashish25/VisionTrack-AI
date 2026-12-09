"""Lazy YOLO model loading and conversion to the canonical response schema."""

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image

from backend.app.schemas import Detection, FrameDetections


class ModelUnavailable(RuntimeError):
    """Raised when no usable model checkpoint is configured."""


@lru_cache(maxsize=1)
def _inference_options(checkpoint_path: str) -> dict[str, float | int]:
    """Load approved inference settings from the checkpoint's model card."""
    card_path = Path(checkpoint_path).with_name("model_card.json")
    if not card_path.is_file():
        return {}

    try:
        card = json.loads(card_path.read_text(encoding="utf-8"))
        inference = card["recommended_inference"]
        confidence = inference["conf"]
        iou = inference["iou"]
        image_size = card["input_size"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ModelUnavailable("Configured model card is invalid") from exc

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
        or isinstance(iou, bool)
        or not isinstance(iou, (int, float))
        or not 0 <= iou <= 1
        or type(image_size) is not int
        or image_size <= 0
    ):
        raise ModelUnavailable("Configured model card has invalid inference settings")

    return {"conf": float(confidence), "iou": float(iou), "imgsz": image_size}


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
    model_path = os.getenv("VISIONTRACK_MODEL_PATH")
    options = _inference_options(str(Path(model_path).expanduser())) if model_path else {}
    model = _load_model()
    results = model.predict(source=image, verbose=False, **options)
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
