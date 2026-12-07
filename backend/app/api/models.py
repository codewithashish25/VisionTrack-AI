"""Read-only model registry endpoint."""

import os
from pathlib import Path

from fastapi import APIRouter

from backend.app.schemas.model import ModelInfo, ModelRegistry

router = APIRouter()


@router.get("/api/models", response_model=ModelRegistry)
def list_models() -> ModelRegistry:
    """Report whether the configured inference checkpoint is available."""
    configured_path = os.getenv("VISIONTRACK_MODEL_PATH")
    if not configured_path:
        return ModelRegistry(models=[], configured_model_id=None)

    checkpoint = Path(configured_path).expanduser()
    model_id = "configured"
    return ModelRegistry(
        models=[
            ModelInfo(
                id=model_id,
                name=checkpoint.name,
                file_available=checkpoint.is_file(),
            )
        ],
        configured_model_id=model_id,
    )
