from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from PIL import Image

from library.index_store import INDEX_PATH, load_index, save_index, validate_entry


def ingest_style_image(
    image_path: str | Path,
    mode: str,
    color: str,
    category: str,
    quality_score: int,
    tags: list[str] | None = None,
    notes: str = "",
    library_root: str | Path = "style_library",
    index_path: str | Path = INDEX_PATH,
) -> dict[str, Any]:
    source_path = Path(image_path)
    image_id = f"{mode}_{color}_{category}_{uuid4().hex[:8]}"
    target_dir = Path(library_root) / mode / color
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / f"{image_id}.jpg"

    with Image.open(source_path) as image:
        image.convert("RGB").save(target_path, format="JPEG", quality=95)

    entry = {
        "id": image_id,
        "file_path": str(target_path),
        "mode": mode,
        "color": color,
        "category": category,
        "quality_score": quality_score,
        "tags": tags or [],
        "notes": notes,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    validate_entry(entry)

    entries = load_index(index_path)
    entries.append(entry)
    save_index(entries, index_path)
    return entry
