"""Private storage helpers shared by video submission and workers."""

import os
import re
from pathlib import Path

_JOB_ID = re.compile(r"^[0-9a-f]{32}$")
_VIDEO_SUFFIXES = {".avi", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm"}


def video_root() -> Path:
    """Return the configured root for private uploaded-video storage."""
    configured = os.getenv("VISIONTRACK_VIDEO_DIR")
    if configured:
        return Path(configured).expanduser()
    repository_root = Path(__file__).resolve().parents[3]
    return repository_root / "artifacts" / "incoming"


def video_input_path(job_id: str) -> Path | None:
    """Find a job's uploaded input without accepting arbitrary path segments."""
    if not _JOB_ID.fullmatch(job_id):
        return None
    job_dir = video_root() / job_id
    matches = [
        path
        for path in job_dir.glob("input.*")
        if path.is_file() and path.suffix.lower() in _VIDEO_SUFFIXES
    ]
    return matches[0] if len(matches) == 1 else None
