"""Public processing-job status schema."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class JobStatus(BaseModel):
    """Safe status metadata returned while a video job is processed."""

    job_id: str
    job_type: Literal["video"]
    status: Literal["queued", "processing", "completed", "failed"]
    created_at: datetime
    completed_at: datetime | None = None
    error: str | None = None
