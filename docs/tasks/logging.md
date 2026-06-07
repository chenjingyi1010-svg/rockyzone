# Logging Module Tasks

模块目标：静默记录生成与下载事件，为后续采纳率、省时数据和模型失败复盘提供原始数据。

## Checklist

- [x] 创建 `logging_utils/usage_logger.py`。
- [x] 实现 `ensure_logs_dir()`，自动创建 `logs/`。
- [x] 实现 `append_event(event)`，向 `logs/usage.jsonl` 追加一行 JSON。
- [x] 每条日志自动补充 ISO 格式 timestamp。
- [x] 实现 `log_generation(...)`，记录商品、模式、色系、品类、模型、候选图路径、参考图路径。
- [x] 实现 `log_download(...)`，记录下载事件。
- [x] 下载事件中把 `downloaded` 设为 true。
- [x] v1 用下载作为弱采纳信号，把 `accepted_signal` 设为 true。
- [x] 支持写入错误事件：模型失败时记录 model、error、request context。
- [x] 日志写入失败时返回明确错误，不影响已有生成图文件。
- [x] 写一个最小验证脚本：写入 generation 和 download 两类事件，再逐行读回 JSON。
- [x] 运行 `python -m compileall logging_utils`，确认 logging 模块语法通过。

## Done Criteria

- [x] 生成和下载都能形成 JSONL 记录。
- [x] 日志字段足够支持后续统计下载率、弱采纳率和模型失败模式。
- [x] v1 不实现日志查看 UI。
