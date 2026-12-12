"""Poll the shared SQLite queue and process videos until interrupted."""

import logging
import time

from backend.app.services.jobs import claim_next_job
from backend.app.services.video_processor import process_video_job

logger = logging.getLogger("visiontrack.video_worker")
POLL_SECONDS = 1.0


def run_worker() -> None:
    """Claim and process jobs until the process receives an interrupt."""
    logger.info("VisionTrack video worker started")
    while True:
        try:
            job = claim_next_job()
            if job is None:
                time.sleep(POLL_SECONDS)
                continue
            logger.info("Processing video job %s", job.job_id)
            process_video_job(job.job_id)
        except KeyboardInterrupt:
            logger.info("VisionTrack video worker stopped")
            return
        except Exception:
            logger.exception("Video worker loop failed")
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    run_worker()
