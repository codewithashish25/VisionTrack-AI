"""Fetch individual images from a source's official URLs (used for COCO subsets)."""

from __future__ import annotations

import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def _fetch(url: str, dest: Path, timeout: float) -> tuple[Path, str | None]:
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=timeout) as resp, tmp.open("wb") as f:
            while chunk := resp.read(1 << 16):
                f.write(chunk)
        tmp.replace(dest)
        return dest, None
    except Exception as exc:  # report per file; one bad URL must not stop the batch
        tmp.unlink(missing_ok=True)
        return dest, f"{type(exc).__name__}: {exc}"


def download_files(
    jobs: list[tuple[str, Path]], workers: int = 16, timeout: float = 30.0
) -> dict[Path, str]:
    """Download (url, dest) pairs that do not exist yet. Returns {dest: error}."""
    todo = [(u, d) for u, d in jobs if not d.exists()]
    errors: dict[Path, str] = {}
    if not todo:
        return errors
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for dest, err in pool.map(lambda j: _fetch(j[0], j[1], timeout), todo):
            if err:
                errors[dest] = err
    return errors
