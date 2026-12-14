"""Synchronous image detection endpoint."""

from io import BytesIO

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from backend.app.schemas import FrameDetections
from backend.app.services.detector import ModelUnavailable, predict_image

router = APIRouter()
MAX_IMAGE_BYTES = 10 * 1024 * 1024


@router.post("/api/detect/image", response_model=FrameDetections)
def detect_image(
    file: UploadFile = File(...),
    model_id: str | None = Form(default=None),
) -> FrameDetections:
    """Validate an uploaded image and run the configured detector."""
    if not isinstance(model_id, str):
        model_id = None
    content = file.file.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds the 10 MiB limit")
    if not content:
        raise HTTPException(status_code=422, detail="Uploaded image is empty")

    try:
        with Image.open(BytesIO(content)) as image:
            image.verify()
        with Image.open(BytesIO(content)) as image:
            image = image.convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(status_code=422, detail="Uploaded file is not a valid image") from exc

    try:
        return predict_image(image, model_id=model_id)
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Image inference failed") from exc
