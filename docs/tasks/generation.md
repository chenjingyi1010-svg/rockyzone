# Generation Module Tasks

模块目标：把商品图、风格库参考图、prompt、模型 adapter 和输出保存串成可验证的最小生成链路。

## Checklist

- [x] 创建 `generation/output_store.py`。
- [x] 实现商品名规范化：用户填写商品名时使用手动商品名。
- [x] 实现兜底商品名：未填写时使用 `category_时间戳`。
- [x] 明确不使用上传文件名作为 `<product>`。
- [x] 实现输出目录：`generated/<timestamp>_<product>/`。
- [x] 实现候选图命名：`<model>_<idx>.png`。
- [x] 创建 `generation/pipeline.py`。
- [x] pipeline 接收商品图、mode、category、color、length_cm、style_note、可选商品名。
- [x] 上身模式要求 `length_cm`，平拍模式忽略 `length_cm`。
- [x] 上身模式把 `length_cm` 映射为中文位置短语，并以“位置短语，约 N cm”格式拼入 prompt。
- [x] pipeline 根据 mode 调用对应 prompt builder。
- [x] pipeline 调用 library matcher 获取 2-3 张参考图。
- [x] matcher 无结果时返回可手动补参考图的明确状态。
- [x] 先用 mock adapter 跑通“商品图 + 参考图 + prompt -> 1 个 GenerationResult”。
- [x] 实现主力模型 + 备选模型并行调用骨架，使用 `asyncio.gather`。
- [x] 并行调用中单个模型失败不影响其他模型结果返回。
- [x] 单次生成结果聚合为 4-6 张候选图及模型来源 metadata。
- [x] 调用 output store 保存候选图路径。
- [x] 调用 logging module 记录 generation 事件。
- [x] 写一个无 API 的 smoke test：用 mock adapter 生成占位结果并走完整 pipeline。
- [x] 运行 `python -m compileall generation`，确认 generation 模块语法通过。

## Done Criteria

- [x] 不接真实 API 时，mock pipeline 能完整跑通并返回候选 metadata。
- [x] 接真实 API 的部分被隔离在 models adapter 内。
- [x] 输出路径、命名和日志字段与 proposal 一致。
