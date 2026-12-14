"""SQLite persistence for processing-job status metadata."""

import json
import os
import sqlite3
import tempfile
import threading
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from backend.app.schemas.job import JobStatus, VideoJobMetrics
from backend.app.services.video_storage import (
    video_output_path,
    video_result_metadata_target,
)

JobState = Literal["queued", "processing", "completed", "failed"]
_TERMINAL_STATES = {"completed", "failed"}
_TRANSITIONS = {
    "queued": {"queued", "processing", "failed"},
    "processing": {"processing", "completed", "failed"},
    "completed": {"completed"},
    "failed": {"failed"},
}
_SCHEMA_LOCK = threading.Lock()
_INITIALIZED_DATABASES: set[str] = set()


def _database_path() -> Path:
    configured = os.getenv("VISIONTRACK_JOB_DB")
    if configured:
        return Path(configured).expanduser()
    repository_root = Path(__file__).resolve().parents[3]
    return repository_root / "artifacts" / "jobs.sqlite3"


def _initialize_schema(path: Path) -> None:
    """Create or migrate the job table once per database, safely across workers."""
    database_key = str(path.resolve())
    if database_key in _INITIALIZED_DATABASES:
        return

    with _SCHEMA_LOCK:
        if database_key in _INITIALIZED_DATABASES:
            return
        connection = sqlite3.connect(path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            # Serialize first-start migrations across API and worker processes.
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS processing_jobs (
                    job_id TEXT PRIMARY KEY,
                    job_type TEXT NOT NULL CHECK (job_type = 'video'),
                    status TEXT NOT NULL CHECK (status IN ('queued', 'processing', 'completed', 'failed')),
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    error TEXT,
                    line_y REAL NOT NULL DEFAULT 0.5,
                    model_id TEXT,
                    frames_processed INTEGER NOT NULL DEFAULT 0,
                    frames_total INTEGER
                )
                """
            )
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(processing_jobs)")
            }
            if "line_y" not in columns:
                connection.execute(
                    "ALTER TABLE processing_jobs ADD COLUMN line_y REAL NOT NULL DEFAULT 0.5"
                )
            if "model_id" not in columns:
                connection.execute("ALTER TABLE processing_jobs ADD COLUMN model_id TEXT")
            if "frames_processed" not in columns:
                connection.execute(
                    "ALTER TABLE processing_jobs ADD COLUMN frames_processed INTEGER NOT NULL DEFAULT 0"
                )
            if "frames_total" not in columns:
                connection.execute("ALTER TABLE processing_jobs ADD COLUMN frames_total INTEGER")
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_jobs_status_created "
                "ON processing_jobs (status, created_at, job_id)"
            )
            connection.commit()
            _INITIALIZED_DATABASES.add(database_key)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def _connect() -> sqlite3.Connection:
    path = _database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    _initialize_schema(path)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def create_job(
    job_id: str,
    *,
    line_y: float = 0.5,
    model_id: str | None = None,
) -> JobStatus:
    """Create a queued video job. The caller supplies a unique opaque ID."""
    now = datetime.now(timezone.utc).isoformat()
    with closing(_connect()) as connection:
        with connection:
            connection.execute(
                "INSERT INTO processing_jobs (job_id, job_type, status, created_at, line_y, model_id) VALUES (?, 'video', 'queued', ?, ?, ?)",
                (job_id, now, line_y, model_id),
            )
    return JobStatus(
        job_id=job_id,
        job_type="video",
        status="queued",
        created_at=now,
        line_y=line_y,
        model_id=model_id,
    )


def claim_next_job() -> JobStatus | None:
    """Atomically claim the oldest queued job for a single worker."""
    with closing(_connect()) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT job_id FROM processing_jobs WHERE status = 'queued' "
                "ORDER BY created_at, job_id LIMIT 1"
            ).fetchone()
            if row is None:
                return None
            job_id = row["job_id"]
            connection.execute(
                "UPDATE processing_jobs SET status = 'processing', frames_processed = 0, frames_total = NULL "
                "WHERE job_id = ? AND status = 'queued'",
                (job_id,),
            )
            row = connection.execute(
                "SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
    return JobStatus(**dict(row))


def update_job(
    job_id: str,
    status: JobState,
    *,
    error: str | None = None,
    frames_processed: int | None = None,
    frames_total: int | None = None,
) -> JobStatus | None:
    """Move a job through its lifecycle, returning None when it is unknown."""
    with closing(_connect()) as connection:
        with connection:
            row = connection.execute(
                "SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
            if row is None:
                return None
            if status not in _TRANSITIONS[row["status"]]:
                raise ValueError(f"Invalid job transition: {row['status']} -> {status}")

            completed_at = row["completed_at"]
            if status in _TERMINAL_STATES and completed_at is None:
                completed_at = datetime.now(timezone.utc).isoformat()
            if status != "failed":
                error = None
            completed_frames = (
                row["frames_processed"] if frames_processed is None else frames_processed
            )
            total_frames = row["frames_total"] if frames_total is None else frames_total
            connection.execute(
                "UPDATE processing_jobs SET status = ?, completed_at = ?, error = ?, "
                "frames_processed = ?, frames_total = ? WHERE job_id = ?",
                (status, completed_at, error, completed_frames, total_frames, job_id),
            )
            row = connection.execute(
                "SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
    return JobStatus(**dict(row))


def complete_video_job(job_id: str, metrics: VideoJobMetrics) -> JobStatus:
    """Atomically publish result metrics, then mark a processing job complete.

    The worker must first finish the annotated MP4 at the private output path.
    """
    job = get_job(job_id)
    if job is None:
        raise ValueError("Unknown video job")
    if job.status != "processing":
        raise ValueError(f"Cannot complete a job in {job.status} state")

    output_path = video_output_path(job_id)
    metadata_path = video_result_metadata_target(job_id)
    if output_path is None or metadata_path is None:
        raise ValueError("Invalid video job ID")
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise FileNotFoundError("Annotated video output is missing or empty")

    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=metadata_path.parent,
            prefix=".result-",
            suffix=".tmp",
            delete=False,
        ) as staged:
            temporary_path = Path(staged.name)
            json.dump(metrics.model_dump(), staged, separators=(",", ":"))
            staged.write("\n")
        os.replace(temporary_path, metadata_path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    completed = update_job(job_id, "completed")
    if completed is None:
        raise ValueError("Unknown video job")
    return completed


def get_job(job_id: str) -> JobStatus | None:
    """Look up a job without returning input or output filesystem paths."""
    with closing(_connect()) as connection:
        row = connection.execute(
            "SELECT job_id, job_type, status, created_at, completed_at, error, line_y, model_id, "
            "frames_processed, frames_total "
            "FROM processing_jobs WHERE job_id = ?",
            (job_id,),
        ).fetchone()
    return JobStatus(**dict(row)) if row is not None else None
