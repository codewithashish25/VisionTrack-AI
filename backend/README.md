# Backend

The FastAPI app exposes `GET /api/health` and `POST /api/detect/image`. The image route accepts a multipart `file`, limits uploads to 10 MiB, and returns the canonical `FrameDetections` schema. Configure `VISIONTRACK_MODEL_PATH` to a YOLO checkpoint; without a configured, loadable checkpoint, image inference returns HTTP 503 rather than mock detections. The implementation uses the YOLO library's inference defaults until the model handoff supplies approved defaults.

`backend/app/schemas/detection.py` defines the documented internal `Detection` and `FrameDetections` shapes. Start the app with `uvicorn backend.app.main:app --reload` after compatible, pinned FastAPI, Uvicorn, Pillow, python-multipart, and Ultralytics versions are selected and installed. The project does not yet have a dependency lockfile.
