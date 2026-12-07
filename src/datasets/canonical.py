"""Canonical detection records (docs/architecture.md §5.3) and manifest I/O.

A prepared dataset is a directory with:
  records.jsonl  one CanonicalImage per line
  manifest.json  provenance, counts and settings (see `write_manifest`)
  report.md      human-readable validation report
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator


@dataclass
class CanonicalAnnotation:
    class_id: int
    class_name: str
    bbox_xyxy: list[float]  # absolute pixels, x2/y2 exclusive
    source_label: str
    source_annotation_id: str | None = None


@dataclass
class CanonicalImage:
    image_id: str  # traceable source id, e.g. "coco:139"
    image_path: str  # relative to the manifest's images_root
    source_dataset: str
    source_split: str
    width: int
    height: int
    annotations: list[CanonicalAnnotation] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "CanonicalImage":
        anns = [CanonicalAnnotation(**a) for a in d.get("annotations", [])]
        return cls(**{**d, "annotations": anns})


def write_records(path: str | Path, records: Iterable[CanonicalImage]) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec.to_dict(), separators=(",", ":")) + "\n")
            n += 1
    return n


def read_records(path: str | Path) -> Iterator[CanonicalImage]:
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield CanonicalImage.from_dict(json.loads(line))


def write_manifest(path: str | Path, manifest: dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def read_manifest(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
