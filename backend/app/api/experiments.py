"""Read-only experiment metrics endpoint backed by the configured model card."""

import json
import os
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from backend.app.schemas.experiment import (
    ClassMetrics,
    ExperimentInfo,
    ExperimentRegistry,
)

router = APIRouter()


def _configured_model_card() -> Path | None:
    model_path = os.getenv("VISIONTRACK_MODEL_PATH")
    if not model_path:
        return None
    checkpoint = Path(model_path).expanduser()
    if not checkpoint.is_file():
        return None
    return checkpoint.with_name("model_card.json")


@router.get("/api/experiments", response_model=ExperimentRegistry)
def list_experiments() -> ExperimentRegistry:
    """Return validated evaluation metrics without exposing local paths."""
    model_card_path = _configured_model_card()
    if model_card_path is None or not model_card_path.is_file():
        return ExperimentRegistry(experiments=[])

    try:
        card = json.loads(model_card_path.read_text(encoding="utf-8"))
        experiment = card["experiment"]
        evaluation = card["test_metrics"]
        at_confidence = evaluation["at_recommended_conf"]
        training = card["training_data"]
        train_pool = training.get("train_pool", training.get("train", {}))
        per_class = at_confidence["per_class"]

        summary = ExperimentInfo(
            experiment_id=experiment["id"],
            name=experiment["name"],
            model_id=card["model_id"],
            dataset=train_pool["source"],
            evaluation_split=evaluation["evaluation_split"],
            test_images=evaluation["test_images"],
            map50=evaluation["map50"],
            map50_95=evaluation["map50_95"],
            confidence=at_confidence["confidence"],
            precision=at_confidence["precision"],
            recall=at_confidence["recall"],
            f1=at_confidence["f1"],
            per_class=[
                ClassMetrics(class_name=name, **metrics)
                for name, metrics in per_class.items()
            ],
            known_limitations=card.get("known_limitations", []),
        )
    except (
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        AttributeError,
        ValueError,
        ValidationError,
    ) as exc:
        raise HTTPException(
            status_code=503,
            detail="Configured model evaluation metadata is invalid",
        ) from exc

    return ExperimentRegistry(experiments=[summary])
