"""Video upload and processing-job submission endpoint."""

import os
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from backend.app.schemas.job import JobStatus
from backend.app.services.jobs import create_job
from backend.app.services.video_storage import video_root

router = APIRouter()
MAX_VIDEO_BYTES = 500 * 1024 * 1024
CHUNK_BYTES = 1024 * 1024
ALLOWED_VIDEO_SUFFIXES = {".avi", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm"}


@router.post(
    "/api/jobs/video",
    response_model=JobStatus,
    status_code=status.HTTP_202_ACCEPTED,
)
def submit_video(
    file: UploadFile = File(...),
    line_y: float = Form(default=0.5, ge=0.1, le=0.9),
) -> JobStatus:
    """Persist an uploaded video and enqueue it for the video worker."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_VIDEO_SUFFIXES:
        raise HTTPException(
            status_code=415,
            detail="Unsupported video format; use MP4, MOV, MKV, AVI, MPEG, MPG, or WebM",
        )

    job_id = uuid4().hex
    job_dir = video_root() / job_id
    temporary_path: Path | None = None
    input_path = job_dir / f"input{suffix}"

    try:
        job_dir.mkdir(parents=True, exist_ok=False)
        with tempfile.NamedTemporaryFile(dir=job_dir, prefix=".upload-", delete=False) as staged:
            temporary_path = Path(staged.name)
            total = 0
            while chunk := file.file.read(CHUNK_BYTES):
                total += len(chunk)
                if total > MAX_VIDEO_BYTES:
                    raise HTTPException(status_code=413, detail="Video exceeds the 500 MiB limit")
                staged.write(chunk)

        if total == 0:
            raise HTTPException(status_code=422, detail="Uploaded video is empty")

        os.replace(temporary_path, input_path)
        temporary_path = None
        try:
            return create_job(job_id, line_y=line_y)
        except Exception as exc:
            shutil.rmtree(job_dir, ignore_errors=True)
            raise HTTPException(status_code=503, detail="Could not queue video job") from exc
    except HTTPException:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        shutil.rmtree(job_dir, ignore_errors=True)
        raise
    except OSError as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail="Could not store uploaded video") from exc
