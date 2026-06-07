from __future__ import annotations

import os
from typing import Any

from models.base import GenerationRequest, GenerationResult, missing_api_key_result


SEEDREAM_MODEL = "seedream-image"
ARK_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"


def create_client() -> Any:
    from volcenginesdkarkruntime import Ark

    return Ark(
        base_url=os.getenv("ARK_BASE_URL", ARK_BASE_URL),
        api_key=os.getenv("ARK_API_KEY"),
    )


class SeedreamImageAdapter:
    model_name = SEEDREAM_MODEL

    def build_request(self, request: GenerationRequest) -> dict[str, Any]:
        return {
            "provider": "volcengine-ark",
            "model": self.model_name,
            "sdk_entry": "from volcenginesdkarkruntime import Ark",
            "rest_fallback": "httpx REST fallback if Ark SDK lacks required image edit support",
            "base_url": os.getenv("ARK_BASE_URL", ARK_BASE_URL),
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
        if not os.getenv("ARK_API_KEY"):
            return missing_api_key_result(self.model_name, "ARK_API_KEY")
        return GenerationResult(
            model_name=self.model_name,
            raw_response={
                "payload": self.build_request(request),
                "note": "真实 API 调用已隔离；当前不会自动触发。",
            },
        )
