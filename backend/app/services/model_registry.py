"""Discover available checkpoints without exposing their filesystem paths."""

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from backend.app.schemas.model import ModelInfo, ModelRegistry

_SAFE_MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


@dataclass(frozen=True)
class ModelCheckpoint:
    """An internal registry entry; paths never leave this service."""

    model_id: str
    name: str
    checkpoint_path: Path
    file_available: bool = True


def _repository_model_root() -> Path:
    configured = os.getenv("VISIONTRACK_MODEL_DIR")
    if configured:
        return Path(configured).expanduser()
    repository_root = Path(__file__).resolve().parents[3]
    return repository_root / "artifacts" / "checkpoints"


def _card_model_id(checkpoint: Path) -> str | None:
    card_path = checkpoint.with_name("model_card.json")
    if not card_path.is_file():
        return None
    try:
        card = json.loads(card_path.read_text(encoding="utf-8"))
        model_id = card.get("model_id")
    except (OSError, UnicodeError, json.JSONDecodeError, AttributeError):
        return None
    return model_id if isinstance(model_id, str) and _SAFE_MODEL_ID.fullmatch(model_id) else None


def _configured_checkpoint() -> ModelCheckpoint | None:
    configured = os.getenv("VISIONTRACK_MODEL_PATH")
    if not configured:
        return None
    checkpoint = Path(configured).expanduser()
    return ModelCheckpoint(
        model_id="configured",
        name=checkpoint.name or "Configured model",
        checkpoint_path=checkpoint,
        file_available=checkpoint.is_file(),
    )


def list_model_checkpoints() -> list[ModelCheckpoint]:
    """Return the configured checkpoint first, then discovered local models."""
    configured = _configured_checkpoint()
    models: list[ModelCheckpoint] = [configured] if configured is not None else []
    seen_paths = {configured.checkpoint_path.resolve()} if configured is not None else set()
    seen_ids = {configured.model_id} if configured is not None else set()

    root = _repository_model_root()
    candidates = sorted(root.glob("*.pt")) + sorted(root.glob("*/best.pt"))
    for checkpoint in candidates:
        resolved = checkpoint.resolve()
        if resolved in seen_paths or not checkpoint.is_file():
            continue
        relative = checkpoint.relative_to(root)
        fallback_id = relative.parent.name if relative.parent != Path(".") else checkpoint.stem
        model_id = _card_model_id(checkpoint) or fallback_id
        if not _SAFE_MODEL_ID.fullmatch(model_id) or model_id in seen_ids:
            continue
        models.append(ModelCheckpoint(model_id, checkpoint.name, checkpoint, True))
        seen_paths.add(resolved)
        seen_ids.add(model_id)
    return models


def resolve_model_checkpoint(model_id: str | None = None) -> Path | None:
    """Resolve a requested model ID only through the private local registry."""
    models = list_model_checkpoints()
    requested_id = model_id
    if requested_id is None:
        requested_id = "configured" if _configured_checkpoint() is not None else None
    for model in models:
        if model.model_id == requested_id and model.file_available:
            return model.checkpoint_path
    return None


def public_model_registry() -> ModelRegistry:
    """Create the public registry without checkpoint paths."""
    configured = _configured_checkpoint()
    models = list_model_checkpoints()
    return ModelRegistry(
        models=[
            ModelInfo(id=model.model_id, name=model.name, file_available=model.file_available)
            for model in models
        ],
        configured_model_id=configured.model_id if configured is not None else None,
    )
