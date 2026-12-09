"""Model availability response schemas."""

from pydantic import BaseModel


class ModelInfo(BaseModel):
    """Metadata for the checkpoint configured for local inference."""

    id: str
    name: str
    file_available: bool


class ModelRegistry(BaseModel):
    """Configured model entries, without exposing local filesystem paths."""

    models: list[ModelInfo]
    configured_model_id: str | None
