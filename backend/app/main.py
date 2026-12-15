"""FastAPI application entry point."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.image_detection import router as image_detection_router
from backend.app.api.experiments import router as experiments_router
from backend.app.api.jobs import router as jobs_router
from backend.app.api.job_results import router as job_results_router
from backend.app.api.models import router as models_router
from backend.app.api.video_jobs import router as video_jobs_router

app = FastAPI(title="VisionTrack AI")
cors_origins = sorted(
    {
        origin.strip().rstrip("/")
        for origin in os.getenv("VISIONTRACK_CORS_ORIGINS", "").split(",")
        if origin.strip()
    }
)
if "*" in cors_origins:
    raise ValueError("VISIONTRACK_CORS_ORIGINS must list explicit frontend origins")
if cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        expose_headers=["Accept-Ranges", "Content-Length", "Content-Range"],
    )

app.include_router(image_detection_router)
app.include_router(experiments_router)
app.include_router(job_results_router)
app.include_router(jobs_router)
app.include_router(models_router)
app.include_router(video_jobs_router)


@app.get("/api/health")
async def health() -> dict[str, str]:
    """Return a minimal health response for local integration checks."""
    return {"status": "ok"}
