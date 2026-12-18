"""Run detector and ByteTrack over one queued video job."""

import logging
import math
import os
import tempfile
import time
from collections import deque
from pathlib import Path

from backend.app.schemas.job import JobStatus, VideoJobMetrics
from backend.app.services.detector import ModelUnavailable, _inference_options
from backend.app.services.jobs import complete_video_job, get_job, update_job
from backend.app.services.model_registry import resolve_model_checkpoint
from backend.app.services.video_storage import video_input_path, video_output_path

logger = logging.getLogger(__name__)
MAX_VIDEO_SECONDS = 300
LINE_CROSSING_HYSTERESIS = 0.01
COUNT_LINE_COLOR = (0, 235, 255)
TRACK_COLORS = (
    (131, 221, 201),
    (255, 168, 211),
    (120, 208, 255),
    (255, 200, 130),
    (154, 159, 255),
    (136, 233, 198),
)


class VideoProcessingError(RuntimeError):
    """A safe, user-displayable video processing failure."""


def _load_video_model(model_id: str | None):
    checkpoint = resolve_model_checkpoint(model_id)
    if checkpoint is None:
        raise VideoProcessingError("Selected model is unavailable to the video worker")

    try:
        model_path = str(checkpoint.resolve())
        options = _inference_options(model_path)
    except ModelUnavailable as exc:
        raise VideoProcessingError(str(exc)) from exc

    try:
        from ultralytics import YOLO

        return YOLO(model_path), options
    except Exception as exc:
        raise VideoProcessingError("Configured model could not be loaded") from exc


def _fail_job(job_id: str, message: str) -> JobStatus | None:
    job = get_job(job_id)
    if job is None or job.status in {"completed", "failed"}:
        return job
    try:
        return update_job(job_id, "failed", error=message)
    except ValueError:
        logger.exception("Could not mark video job %s as failed", job_id)
        return get_job(job_id)


def process_video_job(job_id: str) -> JobStatus | None:
    """Process a claimed video, safely publish output, and close its job."""
    input_path = video_input_path(job_id)
    output_path = video_output_path(job_id)
    job = get_job(job_id)
    if job is None:
        return None
    if job.status != "processing":
        return job
    if input_path is None:
        return _fail_job(job_id, "Uploaded video is missing or ambiguous")
    if output_path is None:
        return _fail_job(job_id, "Invalid video job ID")

    capture = None
    writer = None
    staged_output: Path | None = None
    try:
        import cv2

        processing_started = time.perf_counter()
        model, inference_options = _load_video_model(job.model_id)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        capture = cv2.VideoCapture(str(input_path))
        if not capture.isOpened():
            raise VideoProcessingError("Uploaded file could not be decoded as a video")

        fps = float(capture.get(cv2.CAP_PROP_FPS))
        if not math.isfinite(fps) or fps <= 0:
            fps = 30.0
        reported_frame_count = float(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        frames_total = (
            int(reported_frame_count)
            if math.isfinite(reported_frame_count) and reported_frame_count > 0
            else None
        )
        frame_limit = math.ceil(fps * MAX_VIDEO_SECONDS)

        staged = tempfile.NamedTemporaryFile(
            dir=output_path.parent,
            prefix=".annotated-",
            suffix=".mp4",
            delete=False,
        )
        staged_output = Path(staged.name)
        staged.close()

        frames_processed = 0
        detections_count = 0
        track_ids: set[int] = set()
        track_history: dict[int, deque[tuple[int, int]]] = {}
        previous_line_sides: dict[int, int] = {}
        line_crossings_up = 0
        line_crossings_down = 0
        class_counts: dict[str, int] = {}

        while True:
            success, frame = capture.read()
            if not success:
                break
            if frames_processed >= frame_limit:
                raise VideoProcessingError("Videos longer than five minutes are not supported")
            height, width = frame.shape[:2]
            if writer is None:
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                writer = cv2.VideoWriter(
                    str(staged_output), fourcc, fps, (width, height)
                )
                if not writer.isOpened():
                    raise VideoProcessingError("Could not initialize annotated video output")

            results = model.track(
                source=frame,
                persist=True,
                tracker="bytetrack.yaml",
                verbose=False,
                **inference_options,
            )
            result = results[0] if results else None
            annotated = result.plot() if result is not None else frame
            boxes = result.boxes if result is not None else None
            active_track_ids: set[int] = set()
            if boxes is not None:
                detections_count += len(boxes)
                class_ids = [int(value) for value in boxes.cls.int().cpu().tolist()]
                names = result.names
                for class_id in class_ids:
                    try:
                        class_name = str(names[class_id])
                    except (KeyError, IndexError, TypeError):
                        class_name = str(class_id)
                    class_counts[class_name] = class_counts.get(class_name, 0) + 1
                identifiers = boxes.id
                if identifiers is not None:
                    current_ids = [int(value) for value in identifiers.int().cpu().tolist()]
                    track_ids.update(current_ids)
                    active_track_ids.update(current_ids)
                    coordinates = boxes.xyxy.cpu().tolist()
                    line_pixel = int(round(job.line_y * height))
                    line_margin = max(2, int(round(height * LINE_CROSSING_HYSTERESIS)))
                    for track_id, (x1, y1, x2, y2) in zip(current_ids, coordinates):
                        center = (int(round((x1 + x2) / 2)), int(round((y1 + y2) / 2)))
                        trail = track_history.setdefault(track_id, deque(maxlen=30))
                        trail.append(center)
                        color = TRACK_COLORS[track_id % len(TRACK_COLORS)]
                        for start, end in zip(trail, list(trail)[1:]):
                            cv2.line(annotated, start, end, color, 2, cv2.LINE_AA)

                        center_y = (y1 + y2) / 2
                        if center_y <= line_pixel - line_margin:
                            current_side = -1
                        elif center_y >= line_pixel + line_margin:
                            current_side = 1
                        else:
                            current_side = 0
                        previous_side = previous_line_sides.get(track_id)
                        if current_side != 0:
                            if previous_side is not None and previous_side != current_side:
                                if current_side > 0:
                                    line_crossings_down += 1
                                else:
                                    line_crossings_up += 1
                            previous_line_sides[track_id] = current_side
            for stale_track_id in track_history.keys() - active_track_ids:
                del track_history[stale_track_id]
            line_pixel = int(round(job.line_y * height))
            cv2.line(annotated, (0, line_pixel), (width - 1, line_pixel), COUNT_LINE_COLOR, 2)
            cv2.putText(
                annotated,
                f"COUNT LINE {round(job.line_y * 100)}%",
                (8, max(18, line_pixel - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                COUNT_LINE_COLOR,
                1,
                cv2.LINE_AA,
            )
            writer.write(annotated)
            frames_processed += 1
            if frames_processed % 10 == 0:
                update_job(
                    job_id,
                    "processing",
                    frames_processed=frames_processed,
                    frames_total=frames_total,
                )

        if writer is None or frames_processed == 0:
            raise VideoProcessingError("Video contains no decodable frames")

        update_job(
            job_id,
            "processing",
            frames_processed=frames_processed,
            frames_total=frames_total,
        )

        writer.release()
        writer = None
        capture.release()
        capture = None
        if not staged_output.is_file() or staged_output.stat().st_size == 0:
            raise VideoProcessingError("Annotated video output is empty")
        os.replace(staged_output, output_path)
        staged_output = None
        processing_seconds = time.perf_counter() - processing_started

        return complete_video_job(
            job_id,
            VideoJobMetrics(
                frames_processed=frames_processed,
                detections_count=detections_count,
                unique_tracks=len(track_ids),
                line_crossings_up=line_crossings_up,
                line_crossings_down=line_crossings_down,
                class_counts=class_counts,
                processing_seconds=round(processing_seconds, 3),
                processing_fps=round(frames_processed / processing_seconds, 2),
            ),
        )
    except VideoProcessingError as exc:
        return _fail_job(job_id, str(exc))
    except Exception:
        logger.exception("Video processing failed for job %s", job_id)
        return _fail_job(job_id, "Video processing failed")
    finally:
        if writer is not None:
            writer.release()
        if capture is not None:
            capture.release()
        if staged_output is not None:
            staged_output.unlink(missing_ok=True)
