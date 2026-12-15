# VisionTrack AI

VisionTrack AI is a multi-dataset object-detection and tracking project. The application provides a FastAPI backend and a React + TypeScript interface for image detection and video tracking. Video tracking requires the backend worker and a configured model; see [backend setup and API notes](backend/README.md).

## Requirements

- Python 3.11
- Node.js 20.19 or newer
- Git

## Run the backend

From the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv311
if (-not (Test-Path .venv311\Scripts\python.exe)) {
    & "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" -m venv .venv311
}
.\.venv311\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-backend.txt
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The API starts without a configured checkpoint. Model discovery can still find local checkpoints under `artifacts/checkpoints/` or the directory configured by `VISIONTRACK_MODEL_DIR`. If no checkpoint is discoverable, `/api/health` and `/api/models` remain available, while image inference returns HTTP 503 and video submission returns HTTP 422 until a model is available. Video submissions require a selected model and accept multipart `file` uploads up to 500 MiB to create queued jobs; see [backend setup and API notes](backend/README.md) for the worker interface. To enable image and video inference, configure the checkpoint before starting Uvicorn:

```powershell
$env:VISIONTRACK_MODEL_PATH = "C:\path\to\best.pt"
```

For local CPU inference, install a CPU build of PyTorch before the backend requirements:

```powershell
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-backend.txt
```

When a `model_card.json` is next to the checkpoint, the backend applies its recommended confidence threshold, NMS IoU, and input size. More details are in [backend setup and API notes](backend/README.md).

## Run the frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`). Vite proxies `/api` requests to the local backend at `http://127.0.0.1:8000`. The Image Lab sends images to `POST /api/detect/image`, and the Evaluation tab displays metrics from the configured model card. The Video Lab queues clips at `POST /api/jobs/video`, so start a video worker in a third terminal with the same model checkpoint configured:

```powershell
# From the repository root
.\.venv311\Scripts\Activate.ps1
$env:VISIONTRACK_MODEL_PATH = "C:\path\to\best.pt"
python -m backend.app.workers.video_worker
```

Keep the API, worker, and Vite processes running while using video tracking. The worker reads queued uploads from the API's shared local storage and exposes the annotated video and metrics when processing finishes.

## Project documentation

- [Architecture](docs/architecture.md) — system design and technical decisions
- [Implementation plan](docs/implementation.md) — owners, milestones, and API contracts
- [Agent rules](docs/AGENT.md) — repository and collaboration workflow
- [Project status](PROJECT_STATUS.md) — completed work, blockers, and current branches
- [Decisions](DECISIONS.md) — accepted project decisions and open questions
- [Dataset notes](docs/dataset_notes/README.md) — dataset preparation and audit notes
- [Training notebooks](notebooks/README.md) — Colab training workflow
