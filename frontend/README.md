# Frontend

React + TypeScript + Vite interface for the VisionTrack FastAPI image and video workflows.

## Run locally

1. Install the pinned frontend dependencies with `npm install`.
2. Start the backend at `http://127.0.0.1:8000` and set `VISIONTRACK_MODEL_PATH` to an accessible checkpoint.
3. Start Vite with `npm run dev` from this directory.
4. For video jobs, start the queue worker from the repository root in another terminal, using the same checkpoint and storage environment as the backend:

   ```powershell
   .\.venv311\Scripts\Activate.ps1
   $env:VISIONTRACK_MODEL_PATH = "C:\path\to\best.pt"
   python -m backend.app.workers.video_worker
   ```

Vite proxies `/api` to the backend. Set `VITE_API_BASE_URL` when the API is hosted elsewhere. The Image Lab and Video Lab load available checkpoints from `GET /api/models` and send the selected `model_id` with each request. Image uploads use `POST /api/detect/image` with multipart field `file`; the response follows `FrameDetections` in `src/types.ts`. Video uploads use `POST /api/jobs/video`, then poll the job and fetch its annotated output. Set the Video Lab counting-line slider before submitting to report upward and downward track crossings. The Evaluation tab reads held-out metrics from `GET /api/experiments` and available model cards. A missing model appears as the API's HTTP 503 state, not mock detections.
