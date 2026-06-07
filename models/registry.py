from __future__ import annotations

from models.fal_adapter import FLUX_KONTEXT_MAX_MODEL, FLUX_KONTEXT_PRO_MODEL, FalImageAdapter
from models.gemini_adapter import GEMINI_IMAGE_MODEL, GeminiImageAdapter
from models.mock_adapter import MockImageAdapter
from models.openai_adapter import OPENAI_IMAGE_MODEL, OpenAIImageAdapter
from models.seedream_adapter import SEEDREAM_MODEL, SeedreamImageAdapter


def get_adapter(model_name: str):
    if model_name == OPENAI_IMAGE_MODEL:
        return OpenAIImageAdapter()
    if model_name == GEMINI_IMAGE_MODEL:
        return GeminiImageAdapter()
    if model_name == FLUX_KONTEXT_PRO_MODEL:
        return FalImageAdapter(FLUX_KONTEXT_PRO_MODEL)
    if model_name == FLUX_KONTEXT_MAX_MODEL:
        return FalImageAdapter(FLUX_KONTEXT_MAX_MODEL)
    if model_name == SEEDREAM_MODEL:
        return SeedreamImageAdapter()
    if model_name.startswith("mock"):
        return MockImageAdapter(model_name)
    raise ValueError(f"Unknown model adapter: {model_name}")


def default_mock_adapters() -> list[MockImageAdapter]:
    return [
        MockImageAdapter("mock-primary"),
        MockImageAdapter("mock-backup"),
    ]
