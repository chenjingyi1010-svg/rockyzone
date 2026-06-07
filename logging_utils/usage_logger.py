from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LOGS_DIR = Path("logs")
USAGE_LOG_PATH = LOGS_DIR / "usage.jsonl"


def ensure_logs_dir(logs_dir: str | Path = LOGS_DIR) -> Path:
    path = Path(logs_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def append_event(
    event: dict[str, Any],
    log_path: str | Path = USAGE_LOG_PATH,
) -> dict[str, Any]:
    try:
        path = Path(log_path)
        ensure_logs_dir(path.parent)
        payload = dict(event)
        payload.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False))
            f.write("\n")
        return {"ok": True, "path": str(path), "event": payload}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "event": event}


def log_generation(
    product_name: str,
    mode: str,
    color: str,
    category: str,
    model: str,
    candidate_paths: list[str],
    reference_image_paths: list[str],
    log_path: str | Path = USAGE_LOG_PATH,
) -> dict[str, Any]:
    return append_event(
        {
            "event": "generation",
            "product_name": product_name,
            "mode": mode,
            "color": color,
            "category": category,
            "model": model,
            "candidate_paths": candidate_paths,
            "reference_image_paths": reference_image_paths,
        },
        log_path,
    )


def log_download(
    product_name: str,
    mode: str,
    color: str,
    category: str,
    model: str,
    image_path: str,
    log_path: str | Path = USAGE_LOG_PATH,
) -> dict[str, Any]:
    return append_event(
        {
            "event": "download",
            "product_name": product_name,
            "mode": mode,
            "color": color,
            "category": category,
            "model": model,
            "image_path": image_path,
            "downloaded": True,
            "accepted_signal": True,
        },
        log_path,
    )


def log_error(
    model: str,
    error: str,
    request_context: dict[str, Any],
    log_path: str | Path = USAGE_LOG_PATH,
) -> dict[str, Any]:
    return append_event(
        {
            "event": "error",
            "model": model,
            "error": error,
            "request_context": request_context,
        },
        log_path,
    )
