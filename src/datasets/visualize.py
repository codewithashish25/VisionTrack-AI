"""Draw canonical boxes on random sample images for a visual conversion check."""

from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw

from src.datasets.canonical import read_manifest, read_records

# One fixed colour per unified class id (colour-blind friendly order).
PALETTE = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]


def draw_record(img: Image.Image, rec) -> Image.Image:
    img = img.convert("RGB")
    draw = ImageDraw.Draw(img)
    lw = max(2, round(min(img.size) / 250))
    for a in rec.annotations:
        colour = PALETTE[a.class_id % len(PALETTE)]
        x1, y1, x2, y2 = a.bbox_xyxy
        draw.rectangle([x1, y1, x2 - 1, y2 - 1], outline=colour, width=lw)
        label = f"{a.class_name} ({a.source_label})" if a.source_label != a.class_name else a.class_name
        tw = draw.textlength(label)
        draw.rectangle([x1, max(0, y1 - 12), x1 + tw + 4, max(12, y1)], fill=colour)
        draw.text((x1 + 2, max(0, y1 - 12)), label, fill="black")
    return img


def visualize(
    prep_dir: str | Path, out_dir: str | Path, n: int = 16, seed: int = 0,
    images_root: str | Path | None = None, tile: int = 400,
) -> Path:
    """Save n annotated samples plus a contact sheet. Returns the sheet path."""
    prep_dir, out = Path(prep_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    root = Path(images_root or read_manifest(prep_dir / "manifest.json")["images_root"])
    records = list(read_records(prep_dir / "records.jsonl"))
    sample = random.Random(seed).sample(records, min(n, len(records)))

    cols = 4
    rows = (len(sample) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, max(1, rows) * tile), "white")
    for i, rec in enumerate(sample):
        with Image.open(root / rec.image_path) as im:
            drawn = draw_record(im, rec)
        drawn.save(out / f"{Path(rec.image_path).stem}_boxes.jpg", quality=90)
        drawn.thumbnail((tile, tile))
        sheet.paste(drawn, ((i % cols) * tile, (i // cols) * tile))
    sheet_path = out / "contact_sheet.jpg"
    sheet.save(sheet_path, quality=90)
    return sheet_path
