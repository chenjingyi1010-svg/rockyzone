from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from models.base import GenerationRequest, GenerationResult


class MockImageAdapter:
    def __init__(self, model_name: str = "mock-image") -> None:
        self.model_name = model_name

    def build_request(self, request: GenerationRequest) -> dict[str, object]:
        return {
            "provider": "mock",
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
        return GenerationResult(
            model_name=self.model_name,
            raw_response={
                "payload": self.build_request(request),
                "note": "mock adapter only; no API call was made.",
            },
        )

    def write_placeholder_images(
        self,
        output_paths: list[str],
        request: GenerationRequest,
    ) -> list[str]:
        written: list[str] = []
        for path_str in output_paths:
            path = Path(path_str)
            path.parent.mkdir(parents=True, exist_ok=True)
            image = Image.new("RGB", (900, 1200), color=(238, 235, 230))
            draw = ImageDraw.Draw(image)
            draw.text((40, 40), "RockyZone mock candidate", fill=(20, 20, 20))
            draw.text((40, 80), f"model: {self.model_name}", fill=(20, 20, 20))
            draw.text((40, 120), f"mode: {request.mode}", fill=(20, 20, 20))
            draw.text((40, 160), f"color: {request.color}", fill=(20, 20, 20))
            image.save(path)
            written.append(str(path))
        return written
