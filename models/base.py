from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class GenerationRequest:
    product_image_path: str
    reference_image_paths: list[str]
    mode: str
    category: str
    color: str
    length_cm: float | None
    prompt: str
    aspect_ratio: str = "3:4"
    count: int = 2
    product_name: str | None = None
    style_note: str | None = None


@dataclass
class GenerationResult:
    model_name: str
    image_paths: list[str] = field(default_factory=list)
    raw_response: dict[str, Any] = field(default_factory=dict)
    cost_estimate_usd: float | None = None
    error: str | None = None


class ModelAdapter(Protocol):
    model_name: str

    def build_request(self, request: GenerationRequest) -> dict[str, Any]:
        ...

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        ...


def missing_api_key_result(model_name: str, env_var: str) -> GenerationResult:
    return GenerationResult(
        model_name=model_name,
        error=f"未配置 {env_var}，mock-first 阶段不触发真实 API。",
    )
