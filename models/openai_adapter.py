from __future__ import annotations

import os
from typing import Any

from models.base import GenerationRequest, GenerationResult, missing_api_key_result


OPENAI_IMAGE_MODEL = "gpt-image-1.5"
OPTIONAL_OPENAI_UPGRADE_MODEL = "gpt-image-2"

PRESERVATION_EDITING_INSTRUCTION = """严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；
不要重新设计、不要美化、不要替换任何部件。"""


def default_openai_image_model() -> str:
    return OPENAI_IMAGE_MODEL


def create_client() -> Any:
    from openai import OpenAI

    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class OpenAIImageAdapter:
    model_name = OPENAI_IMAGE_MODEL

    def build_request(self, request: GenerationRequest) -> dict[str, Any]:
        prompt = request.prompt
        if PRESERVATION_EDITING_INSTRUCTION not in prompt:
            prompt = f"{PRESERVATION_EDITING_INSTRUCTION}\n{prompt}"
        ordered_image_paths = [
            *request.reference_image_paths,
            request.product_image_path,
        ]
        return {
            "provider": "openai",
            "model": self.model_name,
            "operation": "image_edit",
            "image_input_order": "reference_images_then_product_image",
            "ordered_image_paths": ordered_image_paths,
            "product_image_path": request.product_image_path,
            "reference_image_paths": request.reference_image_paths,
            "prompt": prompt,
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
        if not os.getenv("OPENAI_API_KEY"):
            return missing_api_key_result(self.model_name, "OPENAI_API_KEY")
        payload = self.build_request(request)
        return GenerationResult(
            model_name=self.model_name,
            raw_response={
                "payload": payload,
                "note": "真实 API 调用已隔离；当前不会自动触发。",
            },
        )
