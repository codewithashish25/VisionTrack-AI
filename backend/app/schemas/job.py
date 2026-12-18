"""Public processing-job status schema."""

from datetime import datetime
from typing import Annotated
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class JobStatus(BaseModel):
    """Safe status metadata returned while a video job is processed."""

    job_id: str
    job_type: Literal["video"]
    status: Literal["queued", "processing", "completed", "failed"]
    model_id: str | None = None
    line_y: float = Field(default=0.5, ge=0.1, le=0.9)
    frames_processed: int = Field(default=0, ge=0)
    frames_total: int | None = Field(default=None, ge=0)
    created_at: datetime
    completed_at: datetime | None = None
    error: str | None = None


class VideoJobMetrics(BaseModel):
    """Video totals, directional counts, and worker throughput."""

    model_config = ConfigDict(extra="forbid")

    frames_processed: int = Field(ge=0)
    detections_count: int = Field(ge=0)
    unique_tracks: int = Field(ge=0)
    line_crossings_up: int = Field(default=0, ge=0)
    line_crossings_down: int = Field(default=0, ge=0)
    class_counts: dict[str, Annotated[int, Field(ge=0)]] = Field(default_factory=dict)
    processing_seconds: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    processing_fps: float | None = Field(default=None, ge=0, allow_inf_nan=False)


class VideoJobResult(BaseModel):
    """Public result metadata; storage paths remain private."""

    job_id: str
    status: Literal["completed"]
    video_url: str
    metrics: VideoJobMetrics
