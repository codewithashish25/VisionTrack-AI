"""Processing-job status endpoint."""

from fastapi import APIRouter, HTTPException

from backend.app.schemas.job import JobStatus
from backend.app.services.jobs import get_job

router = APIRouter()


@router.get("/api/jobs/{job_id}", response_model=JobStatus)
def read_job_status(job_id: str) -> JobStatus:
    """Return public status metadata, or 404 for an unknown job ID."""
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
