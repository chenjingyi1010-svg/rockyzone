from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config.colors import is_valid_color


INDEX_PATH = Path("style_library/index.json")
VALID_MODES = {"onbody", "flatlay"}
REQUIRED_ENTRY_FIELDS = {
    "id",
    "file_path",
    "mode",
    "color",
    "category",
    "quality_score",
    "tags",
    "notes",
    "created_at",
}


def load_index(index_path: str | Path = INDEX_PATH) -> list[dict[str, Any]]:
    path = Path(index_path)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("style_library/index.json must contain a list of entries.")
    return data


def save_index(
    entries: list[dict[str, Any]],
    index_path: str | Path = INDEX_PATH,
) -> None:
    for entry in entries:
        validate_entry(entry)
    path = Path(index_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
        f.write("\n")


def validate_entry(entry: dict[str, Any]) -> None:
    missing = REQUIRED_ENTRY_FIELDS - set(entry)
    if missing:
        raise ValueError(f"Missing style entry fields: {sorted(missing)}")
    if entry["mode"] not in VALID_MODES:
        raise ValueError("mode must be 'onbody' or 'flatlay'.")
    if not is_valid_color(entry["color"]):
        raise ValueError(f"Unknown color bucket: {entry['color']}")
    quality_score = entry["quality_score"]
    if not isinstance(quality_score, int) or not 1 <= quality_score <= 5:
        raise ValueError("quality_score must be an integer from 1 to 5.")
    if not isinstance(entry["tags"], list):
        raise ValueError("tags must be a list.")
