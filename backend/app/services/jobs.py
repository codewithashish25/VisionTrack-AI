"""SQLite persistence for processing-job status metadata."""

import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from backend.app.schemas.job import JobStatus

JobState = Literal["queued", "processing", "completed", "failed"]
_TERMINAL_STATES = {"completed", "failed"}
_TRANSITIONS = {
    "queued": {"queued", "processing", "failed"},
    "processing": {"processing", "completed", "failed"},
    "completed": {"completed"},
    "failed": {"failed"},
}


def _database_path() -> Path:
    configured = os.getenv("VISIONTRACK_JOB_DB")
    if configured:
        return Path(configured).expanduser()
    repository_root = Path(__file__).resolve().parents[3]
    return repository_root / "artifacts" / "jobs.sqlite3"


def _connect() -> sqlite3.Connection:
    path = _database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS processing_jobs (
            job_id TEXT PRIMARY KEY,
            job_type TEXT NOT NULL CHECK (job_type = 'video'),
            status TEXT NOT NULL CHECK (status IN ('queued', 'processing', 'completed', 'failed')),
            created_at TEXT NOT NULL,
            completed_at TEXT,
            error TEXT
        )
        """
    )
    return connection


def create_job(job_id: str) -> JobStatus:
    """Create a queued video job. The caller supplies a unique opaque ID."""
    now = datetime.now(timezone.utc).isoformat()
    with closing(_connect()) as connection:
        with connection:
            connection.execute(
                "INSERT INTO processing_jobs (job_id, job_type, status, created_at) VALUES (?, 'video', 'queued', ?)",
                (job_id, now),
            )
    return JobStatus(job_id=job_id, job_type="video", status="queued", created_at=now)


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
                "UPDATE processing_jobs SET status = 'processing' "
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
            connection.execute(
                "UPDATE processing_jobs SET status = ?, completed_at = ?, error = ? WHERE job_id = ?",
                (status, completed_at, error, job_id),
            )
            row = connection.execute(
                "SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
    return JobStatus(**dict(row))


def get_job(job_id: str) -> JobStatus | None:
    """Look up a job without returning input or output filesystem paths."""
    with closing(_connect()) as connection:
        row = connection.execute(
            "SELECT job_id, job_type, status, created_at, completed_at, error "
            "FROM processing_jobs WHERE job_id = ?",
            (job_id,),
        ).fetchone()
    return JobStatus(**dict(row)) if row is not None else None
