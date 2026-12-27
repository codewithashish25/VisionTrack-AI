"""Validate a trained checkpoint before adding it to local inference."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

TAXONOMY_VERSION = "1.0"
EXPECTED_CLASSES = {
    "0": "person",
    "1": "car",
    "2": "bus",
    "3": "truck",
    "4": "motorcycle",
    "5": "bicycle",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as checkpoint:
        for chunk in iter(lambda: checkpoint.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _loaded_classes(checkpoint: Path) -> dict[str, str]:
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise ValueError("Ultralytics is unavailable; install requirements-backend.txt") from exc

    model = YOLO(str(checkpoint))
    names = model.names
    if isinstance(names, list):
        names = dict(enumerate(names))
    if not isinstance(names, dict):
        raise ValueError("Loaded checkpoint has no readable class-name mapping")
    return {str(class_id): str(name) for class_id, name in names.items()}


def verify(checkpoint: Path, model_card: Path, *, metadata_only: bool = False) -> list[str]:
    """Return the successful checks or raise ValueError on a handoff mismatch."""
    if not checkpoint.is_file():
        raise ValueError(f"Checkpoint does not exist: {checkpoint}")
    if not model_card.is_file():
        raise ValueError(f"Model card does not exist: {model_card}")

    try:
        card = json.loads(model_card.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read model card: {exc}") from exc
    if not isinstance(card, dict):
        raise ValueError("Model card root must be a JSON object")

    if card.get("checkpoint_file") != checkpoint.name:
        raise ValueError("Model card checkpoint_file does not match the supplied file name")
    expected_hash = card.get("checkpoint_sha256")
    if not isinstance(expected_hash, str) or len(expected_hash) != 64:
        raise ValueError("Model card checkpoint_sha256 must be a 64-character SHA-256")
    actual_hash = _sha256(checkpoint)
    if actual_hash.lower() != expected_hash.lower():
        raise ValueError(f"Checkpoint SHA-256 mismatch: expected {expected_hash}, got {actual_hash}")
    if card.get("taxonomy_version") != TAXONOMY_VERSION:
        raise ValueError(f"Expected taxonomy version {TAXONOMY_VERSION}")
    if card.get("classes") != EXPECTED_CLASSES:
        raise ValueError("Model card classes do not match taxonomy 1.0 IDs and names")

    checks = [f"SHA-256 matches model card ({actual_hash})", "taxonomy 1.0 class IDs match"]
    if not metadata_only:
        if _loaded_classes(checkpoint) != EXPECTED_CLASSES:
            raise ValueError("Loaded checkpoint class names do not match taxonomy 1.0")
        checks.append("Ultralytics loaded the checkpoint with matching class names")
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path, help="Path to the handed-off .pt file")
    parser.add_argument(
        "--model-card",
        type=Path,
        help="Model card path (defaults to model_card.json beside the checkpoint)",
    )
    parser.add_argument(
        "--metadata-only",
        action="store_true",
        help="Check file, SHA-256 and card taxonomy without loading the model",
    )
    args = parser.parse_args()
    checkpoint = args.checkpoint.expanduser()
    model_card = args.model_card.expanduser() if args.model_card else checkpoint.with_name("model_card.json")
    try:
        for check in verify(checkpoint, model_card, metadata_only=args.metadata_only):
            print(f"OK: {check}")
    except ValueError as exc:
        print(f"Handoff check failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
