"""Canonical detector output models shared across backend components."""

from pydantic import BaseModel, Field


class Detection(BaseModel):
    """One detected object in image pixel coordinates."""

    class_id: int = Field(ge=0)
    class_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    bbox_xyxy: tuple[float, float, float, float]


class FrameDetections(BaseModel):
    """Detections for one frame, matching the documented internal contract."""

    frame_index: int = Field(ge=0)
    image_width: int = Field(gt=0)
    image_height: int = Field(gt=0)
    detections: list[Detection] = Field(default_factory=list)
