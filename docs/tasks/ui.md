# UI Module Tasks

模块目标：用 Gradio 实现两个 Tab：风格库建库和单次生成工作台。UI 只负责交互和事件绑定，不承载核心业务逻辑。

## Checklist

- [x] 创建 `app.py`。
- [x] 搭建 Gradio Blocks 应用。
- [x] 创建 Tab 1：“风格库建库”。
- [x] 在建库 Tab 添加批量图片上传组件。
- [x] 在建库 Tab 添加 mode 选择：`onbody` / `flatlay`。
- [x] 在建库 Tab 添加 color 选择，选项来自 `config/colors.py`。
- [x] 在建库 Tab 添加 category 输入或选择。
- [x] 在建库 Tab 添加 quality_score 输入，范围 1-5。
- [x] 在建库 Tab 添加 tags 输入，支持逗号分隔自由标签。
- [x] 在建库 Tab 添加 notes 输入。
- [x] 在建库 Tab 添加保存按钮，并绑定 `library.ingest`。
- [x] 创建 Tab 2：“单次生成工作台”。
- [x] 在生成 Tab 添加商品原图上传。
- [x] 在生成 Tab 添加可选商品名输入框。
- [x] 在生成 Tab 添加 mode、category、color 输入。
- [x] 在生成 Tab 添加「长度(cm)」数字输入，仅上身模式使用。
- [x] 确认生成 Tab 不提供佩戴位置下拉选择器。
- [x] 在生成 Tab 添加一句话风格备注输入。
- [x] 在生成 Tab 添加参考图预览 Gallery。
- [x] 在生成 Tab 添加手动替换参考图入口。
- [x] 在生成 Tab 添加生成按钮，并绑定 `generation.pipeline`。
- [x] 在生成 Tab 添加候选图 Gallery。
- [x] 候选图展示模型来源标签。
- [x] 添加单张下载入口，并绑定 `logging_utils.log_download`。
- [x] 添加单图重生入口。
- [x] 添加全部重生入口。
- [x] 提供无 API dry-run 模式，便于先验证 UI 事件链路。
- [x] 运行 `python -m compileall app.py`，确认 UI 入口语法通过。

## Done Criteria

- [x] 应用首屏就是可用工作台，不做 landing page。
- [x] UI 只有两个 Tab，不做日志查看 Tab。
- [x] Gradio 事件只调用模块函数，不在 UI 层堆业务逻辑。
