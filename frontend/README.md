# Frontend

React + TypeScript + Vite image workflow for the FastAPI contract.

## Run locally

1. Install the pinned frontend dependencies with `npm install`.
2. Start the backend at `http://127.0.0.1:8000` and set `VISIONTRACK_MODEL_PATH` to an accessible checkpoint.
3. Start Vite with `npm run dev` from this directory.

Vite proxies `/api` to the backend. Set `VITE_API_BASE_URL` when the API is hosted elsewhere. Uploads use `POST /api/detect/image` with multipart field `file`; the response follows `FrameDetections` in `src/types.ts`. A missing model appears as the API's HTTP 503 state, not mock detections.
