from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


def normalize_product_name(
    product_name: str | None,
    category: str,
    timestamp: datetime | None = None,
) -> str:
    timestamp = timestamp or datetime.now()
    if product_name and product_name.strip():
        raw_name = product_name.strip()
    else:
        raw_name = f"{category}_{timestamp.strftime('%Y%m%d_%H%M')}"
    normalized = re.sub(r"\s+", "_", raw_name)
    normalized = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", normalized)
    normalized = normalized.strip("_")
    return normalized or f"{category}_{timestamp.strftime('%Y%m%d_%H%M')}"


def build_output_dir(
    product_name: str | None,
    category: str,
    output_root: str | Path = "generated",
    timestamp: datetime | None = None,
) -> Path:
    timestamp = timestamp or datetime.now()
    product_slug = normalize_product_name(product_name, category, timestamp)
    dirname = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{product_slug}"
    path = Path(output_root) / dirname
    path.mkdir(parents=True, exist_ok=True)
    return path


def candidate_image_path(output_dir: str | Path, model_name: str, idx: int) -> str:
    safe_model = re.sub(r"[^\w.-]+", "_", model_name)
    return str(Path(output_dir) / f"{safe_model}_{idx:02d}.png")
