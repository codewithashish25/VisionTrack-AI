"""FastAPI application entry point."""

from fastapi import FastAPI

app = FastAPI(title="VisionTrack AI")


@app.get("/api/health")
async def health() -> dict[str, str]:
    """Return a minimal health response for local integration checks."""
    return {"status": "ok"}
