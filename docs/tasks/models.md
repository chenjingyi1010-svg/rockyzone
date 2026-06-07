# Models Module Tasks

模块目标：建立统一的模型调用抽象，并为 OpenAI、Gemini、fal.ai、Seedream 保留可替换 adapter。

## Checklist

- [x] 创建 `models/base.py`，定义 `GenerationRequest` 数据结构。
- [x] 在 `GenerationRequest` 中包含：商品图路径、参考图路径列表、mode、category、color、`length_cm`、prompt、aspect_ratio、count。
- [x] 创建 `GenerationResult` 数据结构，包含：model_name、image_paths、raw_response、cost_estimate_usd、error。
- [x] 确认 `models/openai_adapter.py` 默认模型字符串为 `gpt-image-1.5`。
- [x] 在 `models/openai_adapter.py` 保留 `gpt-image-2` 作为可选升级常量，但不作为 v1 默认值。
- [x] 在 OpenAI adapter 中保留“保留式编辑”指令，用于减少饰品颜色、轮廓、材质被篡改。
- [x] 实现 OpenAI adapter 的请求构建函数，先不真实请求 API，只能打印或返回待发送 payload。
- [x] 创建 `models/gemini_adapter.py`，使用 `from google import genai` 和 `client = genai.Client()` 的 client 模式。
- [x] 创建 Gemini adapter 的请求构建函数，先不真实请求 API。
- [x] 创建 `models/fal_adapter.py`，保留 Flux Kontext Pro / Max 的可配置模型 ID。
- [x] 创建 fal.ai adapter 的请求构建函数，先不真实请求 API。
- [x] 创建 `models/seedream_adapter.py`，使用 `from volcenginesdkarkruntime import Ark` 作为 Ark SDK 入口。
- [x] 在 Seedream adapter 中保留 `httpx` REST fallback 边界，SDK 不满足图生图/多参考图时再切换。
- [x] 创建一个 adapter registry，能按模型名返回对应 adapter。
- [x] 写一个无网络 smoke test：构造假 `GenerationRequest`，确认四类 adapter 都能构建请求或返回明确“未配置 API key”错误。
- [x] 运行 `python -m compileall models`，确认模型模块语法通过。

## Done Criteria

- [x] 所有 adapter 共享同一套输入输出结构。
- [x] v1 OpenAI 默认模型与网页评测口径一致：`gpt-image-1.5`。
- [x] 无 API key 时模块能给出可理解错误，不静默失败。
