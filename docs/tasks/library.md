# Library Module Tasks

模块目标：实现风格库元数据读写、入库和参考图匹配。`index.json` 是唯一真相源，文件夹路径只为人工浏览方便。

## Checklist

- [x] 创建 `library/index_store.py`，集中定义 `style_library/index.json` 路径。
- [x] 实现 `load_index()`：文件不存在时返回空列表。
- [x] 实现 `save_index(entries)`：写入格式化 JSON，并保留中文。
- [x] 定义风格图 entry 字段：id、file_path、mode、color、category、quality_score、tags、notes、created_at。
- [x] 实现 entry 字段校验：mode 只能是 `onbody` 或 `flatlay`。
- [x] 实现 entry 字段校验：color 必须来自 12 个色系枚举。
- [x] 实现 entry 字段校验：quality_score 范围为 1-5。
- [x] 创建 `library/ingest.py`，实现单张图片入库函数。
- [x] 入库时保存图片到 `style_library/<mode>/<color>/<id>.jpg`。
- [x] 入库时把完整元数据追加到 `index.json`，逻辑不从路径反推标签。
- [x] 创建 `library/matcher.py`，实现三级参考图匹配。
- [x] 第一级匹配：`mode + color + category`。
- [x] 第二级匹配：`mode + color`，放宽 category。
- [x] 第三级匹配：`mode`，放宽到任意色系。
- [x] 每一级内部按 `quality_score` 从高到低排序。
- [x] 匹配函数返回 2-3 张参考图，不足时返回已有结果，不报空错。
- [x] 无任何同 mode 参考图时，返回明确状态，交给 UI 允许手动上传临时参考图。
- [x] 写一个临时样例 index 验证三级降级顺序。
- [x] 运行 `python -m compileall library`，确认 library 模块语法通过。

## Done Criteria

- [x] 任何匹配逻辑只读取 `index.json`。
- [x] 降级顺序严格是 `mode+color+category` -> `mode+color` -> `mode`。
- [x] 参考图不足时不会让生成流程直接崩掉。
