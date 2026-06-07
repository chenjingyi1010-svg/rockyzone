from __future__ import annotations

import os
from typing import Any

from models.base import GenerationRequest, GenerationResult, missing_api_key_result


GEMINI_IMAGE_MODEL = "gemini-2.5-flash-image"


def create_client() -> Any:
    from google import genai

    return genai.Client()


class GeminiImageAdapter:
    model_name = GEMINI_IMAGE_MODEL

    def build_request(self, request: GenerationRequest) -> dict[str, Any]:
        return {
            "provider": "google",
            "model": self.model_name,
            "client_mode": "from google import genai; client = genai.Client()",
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
        if not os.getenv("GOOGLE_API_KEY"):
            return missing_api_key_result(self.model_name, "GOOGLE_API_KEY")
        return GenerationResult(
            model_name=self.model_name,
            raw_response={
                "payload": self.build_request(request),
                "note": "真实 API 调用已隔离；当前不会自动触发。",
            },
        )
