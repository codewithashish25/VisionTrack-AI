"""Source-agnostic structures every dataset adapter produces."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RawAnnotation:
    """One source annotation, boxes already converted to absolute xyxy pixels.

    x2/y2 are exclusive (a box covering pixel columns 10..19 has x1=10, x2=20).
    """

    source_label: str
    bbox_xyxy: tuple[float, float, float, float]
    source_annotation_id: str | None = None
    is_crowd: bool = False


@dataclass
class RawImage:
    """One source image entry before mapping, validation and selection."""

    source_image_id: str
    file_name: str  # relative to the images root
    width: int | None = None  # as declared by the annotation file, if any
    height: int | None = None
    url: str | None = None  # official download URL, if the source provides one
    annotations: list[RawAnnotation] = field(default_factory=list)
