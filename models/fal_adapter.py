from __future__ import annotations

import os
from typing import Any

from models.base import GenerationRequest, GenerationResult, missing_api_key_result


FLUX_KONTEXT_PRO_MODEL = "fal-ai/flux-pro/kontext"
FLUX_KONTEXT_MAX_MODEL = "fal-ai/flux-pro/kontext/max"


class FalImageAdapter:
    def __init__(self, model_name: str = FLUX_KONTEXT_PRO_MODEL) -> None:
        self.model_name = model_name

    def build_request(self, request: GenerationRequest) -> dict[str, Any]:
        return {
            "provider": "fal.ai",
            "model": self.model_name,
            "product_image_path": request.product_image_path,
            "reference_image_paths": request.reference_image_paths,
            "prompt": request.prompt,
            "aspect_ratio": request.aspect_ratio,
            "count": request.count,
            "metadata": {
                "mode": request.mode,
                "category": request.category,
                "color": request.color,
                "length_cm": request.length_cm,
            },
        }

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not os.getenv("FAL_KEY"):
            return missing_api_key_result(self.model_name, "FAL_KEY")
        return GenerationResult(
            model_name=self.model_name,
            raw_response={
                "payload": self.build_request(request),
                "note": "真实 API 调用已隔离；当前不会自动触发。",
            },
        )
