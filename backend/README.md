# Backend

The FastAPI app exposes `GET /api/health` and `POST /api/detect/image`. The image route accepts a multipart `file`, limits uploads to 10 MiB, and returns the canonical `FrameDetections` schema. Configure `VISIONTRACK_MODEL_PATH` to a YOLO checkpoint; without a configured, loadable checkpoint, image inference returns HTTP 503 rather than mock detections. The implementation uses the YOLO library's inference defaults until the model handoff supplies approved defaults.

`backend/app/schemas/detection.py` defines the documented internal `Detection` and `FrameDetections` shapes. Install the direct backend pins from the repository root with `python -m pip install -r requirements-backend.txt`, then start with `uvicorn backend.app.main:app --reload`. Set `VISIONTRACK_MODEL_PATH` to Dev B's shared `best.pt` path before requesting inference. PyTorch is intentionally not pinned in the backend file because the Colab CUDA build must be preserved; see `requirements-training.txt` for local CPU installation guidance.

Python 3.11 is the architecture target. Dev B reports verifying the training pins on Python 3.13; backend installation has not been verified in this workspace because no Python runtime is installed here.
