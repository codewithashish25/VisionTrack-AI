"""Load the unified taxonomy and per-dataset source-label mappings."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CLASS_MAP = Path(__file__).resolve().parents[2] / "configs" / "class_map.yaml"


class TaxonomyError(ValueError):
    """Raised when class_map.yaml is missing, malformed or inconsistent."""


@dataclass(frozen=True)
class DatasetMapping:
    """Source-label -> unified-class mapping for one dataset."""

    dataset: str
    status: str
    mappings: dict[str, str]
    skip_crowd: bool = False
    verified_from: str = ""


@dataclass(frozen=True)
class Taxonomy:
    """Unified classes plus the mapping rules for each source dataset."""

    version: str
    classes: dict[int, str]
    datasets: dict[str, DatasetMapping] = field(default_factory=dict)

    @property
    def name_to_id(self) -> dict[str, int]:
        return {name: cid for cid, name in self.classes.items()}

    @property
    def names(self) -> list[str]:
        """Class names ordered by id (the order YOLO data.yaml expects)."""
        return [self.classes[i] for i in sorted(self.classes)]

    def mapping_for(self, dataset: str) -> DatasetMapping:
        try:
            return self.datasets[dataset]
        except KeyError as exc:
            raise TaxonomyError(f"No mapping for dataset '{dataset}' in class_map.yaml") from exc

    def unified(self, dataset: str, source_label: str) -> tuple[int, str] | None:
        """Return (class_id, class_name) for a source label, or None if excluded."""
        target = self.mapping_for(dataset).mappings.get(source_label)
        if target is None:
            return None
        return self.name_to_id[target], target


def load_taxonomy(path: str | Path | None = None) -> Taxonomy:
    """Read and validate class_map.yaml."""
    path = Path(path) if path else DEFAULT_CLASS_MAP
    if not path.is_file():
        raise TaxonomyError(f"class map not found: {path}")
    raw: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    version = str(raw.get("taxonomy_version", "")).strip()
    if not version:
        raise TaxonomyError("taxonomy_version is required")

    classes: dict[int, str] = {}
    for entry in raw.get("classes") or []:
        cid, name = int(entry["id"]), str(entry["name"])
        if cid in classes or name in classes.values():
            raise TaxonomyError(f"duplicate class id or name: {cid} {name}")
        classes[cid] = name
    if sorted(classes) != list(range(len(classes))):
        raise TaxonomyError("class ids must be contiguous from 0 (YOLO requirement)")

    datasets: dict[str, DatasetMapping] = {}
    for ds_name, ds in (raw.get("datasets") or {}).items():
        ds = ds or {}
        mappings = {str(k): str(v) for k, v in (ds.get("mappings") or {}).items()}
        unknown = sorted(set(mappings.values()) - set(classes.values()))
        if unknown:
            raise TaxonomyError(f"{ds_name}: maps to unknown unified classes {unknown}")
        datasets[ds_name] = DatasetMapping(
            dataset=ds_name,
            status=str(ds.get("status", "unknown")),
            mappings=mappings,
            skip_crowd=bool(ds.get("skip_crowd", False)),
            verified_from=str(ds.get("verified_from", "")),
        )
    return Taxonomy(version=version, classes=classes, datasets=datasets)
