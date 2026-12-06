# Backend

The FastAPI starter app exposes `GET /api/health` from `backend/app/main.py`. `backend/app/schemas/detection.py` defines the documented internal `Detection` and `FrameDetections` shapes; these are proposed until reviewed by Dev B and Dev C, as required by the implementation plan. Start the app with `uvicorn backend.app.main:app --reload` after compatible, pinned dependencies are selected and installed. The project does not yet have a dependency lockfile.
