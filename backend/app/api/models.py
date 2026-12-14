"""Read-only model registry endpoint."""

from fastapi import APIRouter

from backend.app.schemas.model import ModelRegistry
from backend.app.services.model_registry import public_model_registry

router = APIRouter()


@router.get("/api/models", response_model=ModelRegistry)
def list_models() -> ModelRegistry:
    """List configured and discovered local checkpoints without paths."""
    return public_model_registry()
