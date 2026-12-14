"""Read-only experiment metrics endpoint backed by available model cards."""

import json
import logging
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
logger = logging.getLogger(__name__)


def _model_card_paths() -> list[Path]:
    """Find checked-in run reports and the active checkpoint sidecar."""
    repository_root = Path(__file__).resolve().parents[3]
    candidates = sorted((repository_root / "experiments" / "reports").glob("*/model_card.json"))
    model_path = os.getenv("VISIONTRACK_MODEL_PATH")
    if model_path:
        checkpoint = Path(model_path).expanduser()
        if checkpoint.is_file():
            sidecar = checkpoint.with_name("model_card.json")
            if sidecar.is_file():
                candidates.insert(0, sidecar)
    # Prefer the configured checkpoint's card while avoiding duplicate cards
    # when its sidecar is also checked into the experiment reports directory.
    return list(dict.fromkeys(path.resolve() for path in candidates if path.is_file()))


def _load_experiment(model_card_path: Path) -> ExperimentInfo:
    """Convert one model card into the public, path-free metric contract."""
    card = json.loads(model_card_path.read_text(encoding="utf-8"))
    experiment = card["experiment"]
    evaluation = card["test_metrics"]
    at_confidence = evaluation["at_recommended_conf"]
    training = card["training_data"]
    train_pool = training.get("train_pool", training.get("train", {}))
    per_class = at_confidence["per_class"]

    return ExperimentInfo(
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


@router.get("/api/experiments", response_model=ExperimentRegistry)
def list_experiments() -> ExperimentRegistry:
    """Return validated evaluation metrics without exposing local paths."""
    summaries: dict[str, ExperimentInfo] = {}
    invalid_cards = 0
    for model_card_path in _model_card_paths():
        try:
            summary = _load_experiment(model_card_path)
        except (
            OSError,
            UnicodeError,
            json.JSONDecodeError,
            KeyError,
            TypeError,
            AttributeError,
            ValueError,
            ValidationError,
        ):
            invalid_cards += 1
            logger.exception("Skipping invalid experiment model card %s", model_card_path.name)
            continue
        summaries.setdefault(summary.model_id, summary)

    if invalid_cards and not summaries:
        raise HTTPException(status_code=503, detail="Experiment evaluation metadata is invalid")

    return ExperimentRegistry(experiments=sorted(summaries.values(), key=lambda item: item.experiment_id))
