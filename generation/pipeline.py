from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from generation.output_store import build_output_dir, candidate_image_path, normalize_product_name
from library.index_store import load_index
from library.matcher import MatchResult, match_reference_entries
from logging_utils.usage_logger import log_error, log_generation
from models.base import GenerationRequest, GenerationResult
from models.registry import default_mock_adapters
from prompts.flatlay import build_flatlay_prompt
from prompts.onbody import build_onbody_prompt


@dataclass
class CandidateMetadata:
    image_path: str
    model: str
    idx: int
    prompt: str


@dataclass
class PipelineResult:
    product_name: str
    mode: str
    category: str
    color: str
    prompt: str
    reference_image_paths: list[str]
    matcher_status: str
    matcher_message: str
    output_dir: str
    candidates: list[CandidateMetadata]
    model_results: list[GenerationResult]

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["model_results"] = [
            {
                "model_name": result.model_name,
                "image_paths": result.image_paths,
                "raw_response": result.raw_response,
                "cost_estimate_usd": result.cost_estimate_usd,
                "error": result.error,
            }
            for result in self.model_results
        ]
        return payload


def build_prompt(mode: str, length_cm: float | None, style_note: str | None) -> str:
    if mode == "onbody":
        if length_cm is None:
            raise ValueError("上身模式必须填写 length_cm。")
        return build_onbody_prompt(length_cm, style_note)
    if mode == "flatlay":
        return build_flatlay_prompt(style_note)
    raise ValueError("mode must be 'onbody' or 'flatlay'.")


async def run_generation_pipeline(
    product_image_path: str,
    mode: str,
    category: str,
    color: str,
    length_cm: float | None = None,
    style_note: str | None = None,
    product_name: str | None = None,
    adapters: list[Any] | None = None,
    index_entries: list[dict[str, Any]] | None = None,
    manual_reference_paths: list[str] | None = None,
    output_root: str | Path = "generated",
    log_path: str | Path = "logs/usage.jsonl",
    timestamp: datetime | None = None,
) -> PipelineResult:
    timestamp = timestamp or datetime.now()
    product_slug = normalize_product_name(product_name, category, timestamp)
    prompt = build_prompt(mode, length_cm, style_note)
    entries = load_index() if index_entries is None else index_entries
    match_result: MatchResult = match_reference_entries(entries, mode, color, category, limit=3)
    reference_image_paths = match_result.file_paths
    if not reference_image_paths and manual_reference_paths:
        reference_image_paths = manual_reference_paths

    output_dir = build_output_dir(product_slug, category, output_root, timestamp)
    adapters = adapters or default_mock_adapters()

    requests: list[tuple[Any, GenerationRequest, list[str]]] = []
    for adapter in adapters:
        count = 2
        request = GenerationRequest(
            product_image_path=product_image_path,
            reference_image_paths=reference_image_paths,
            mode=mode,
            category=category,
            color=color,
            length_cm=length_cm if mode == "onbody" else None,
            prompt=prompt,
            aspect_ratio="3:4",
            count=count,
            product_name=product_slug,
            style_note=style_note,
        )
        paths = [
            candidate_image_path(output_dir, adapter.model_name, idx)
            for idx in range(1, count + 1)
        ]
        requests.append((adapter, request, paths))

    async def call_adapter(adapter: Any, request: GenerationRequest, paths: list[str]) -> GenerationResult:
        try:
            result = await adapter.generate(request)
            if result.error:
                log_error(
                    result.model_name,
                    result.error,
                    {
                        "mode": request.mode,
                        "category": request.category,
                        "color": request.color,
                    },
                    log_path,
                )
                return result
            if hasattr(adapter, "write_placeholder_images"):
                result.image_paths = adapter.write_placeholder_images(paths, request)
            log_generation(
                product_name=product_slug,
                mode=request.mode,
                color=request.color,
                category=request.category,
                model=result.model_name,
                candidate_paths=result.image_paths,
                reference_image_paths=request.reference_image_paths,
                log_path=log_path,
            )
            return result
        except Exception as exc:
            model_name = getattr(adapter, "model_name", "unknown")
            log_error(
                model_name,
                str(exc),
                {"mode": mode, "category": category, "color": color},
                log_path,
            )
            return GenerationResult(model_name=model_name, error=str(exc))

    model_results = await asyncio.gather(
        *(call_adapter(adapter, request, paths) for adapter, request, paths in requests)
    )

    candidates: list[CandidateMetadata] = []
    for result in model_results:
        for idx, image_path in enumerate(result.image_paths, start=1):
            candidates.append(
                CandidateMetadata(
                    image_path=image_path,
                    model=result.model_name,
                    idx=idx,
                    prompt=prompt,
                )
            )

    return PipelineResult(
        product_name=product_slug,
        mode=mode,
        category=category,
        color=color,
        prompt=prompt,
        reference_image_paths=reference_image_paths,
        matcher_status=match_result.status,
        matcher_message=match_result.message,
        output_dir=str(output_dir),
        candidates=candidates,
        model_results=list(model_results),
    )
