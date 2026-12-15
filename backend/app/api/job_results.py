"""Video job result metadata and annotated-video retrieval endpoints."""

import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import ValidationError

from backend.app.schemas.job import JobStatus, VideoJobMetrics, VideoJobResult
from backend.app.services.jobs import get_job
from backend.app.services.video_storage import (
    video_result_metadata_path,
    video_result_path,
)

router = APIRouter()


def _completed_job(job_id: str) -> JobStatus:
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "completed":
        raise HTTPException(status_code=409, detail="Job is not complete")
    return job


@router.get("/api/jobs/{job_id}/result", response_model=VideoJobResult)
def read_job_result(job_id: str) -> VideoJobResult:
    """Return output URL and aggregate metrics for a completed video job."""
    _completed_job(job_id)
    metadata_path = video_result_metadata_path(job_id)
    output_path = video_result_path(job_id)
    if metadata_path is None or output_path is None:
        raise HTTPException(status_code=503, detail="Job result is not available")

    try:
        payload = json.loads(metadata_path.read_text(encoding="utf-8"))
        metrics = VideoJobMetrics.model_validate(payload)
    except (OSError, UnicodeError, json.JSONDecodeError, ValidationError) as exc:
        raise HTTPException(status_code=503, detail="Job result metadata is invalid") from exc

    return VideoJobResult(
        job_id=job_id,
        status="completed",
        video_url=f"/api/jobs/{job_id}/result/video",
        metrics=metrics,
    )


@router.get("/api/jobs/{job_id}/result/video", response_class=FileResponse)
def download_job_video(job_id: str) -> FileResponse:
    """Stream the annotated MP4 for a completed job without exposing its path."""
    _completed_job(job_id)
    output_path = video_result_path(job_id)
    if output_path is None:
        raise HTTPException(status_code=503, detail="Job video is not available")
    return FileResponse(
        output_path,
        media_type="video/mp4",
        filename=f"{job_id}.mp4",
        content_disposition_type="inline",
    )
