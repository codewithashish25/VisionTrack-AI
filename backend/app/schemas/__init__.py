"""Request and response schemas."""

from .detection import Detection, FrameDetections
from .model import ModelInfo, ModelRegistry

__all__ = ["Detection", "FrameDetections", "ModelInfo", "ModelRegistry"]
