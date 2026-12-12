"""FastAPI application entry point."""

from fastapi import FastAPI

from backend.app.api.image_detection import router as image_detection_router
from backend.app.api.experiments import router as experiments_router
from backend.app.api.jobs import router as jobs_router
from backend.app.api.job_results import router as job_results_router
from backend.app.api.models import router as models_router
from backend.app.api.video_jobs import router as video_jobs_router

app = FastAPI(title="VisionTrack AI")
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
