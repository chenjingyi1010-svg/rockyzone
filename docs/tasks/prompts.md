# Prompts Module Tasks

模块目标：沉淀两套中文可复用 prompt 模板，并把上身模式的长度(cm)到中文佩戴位置短语映射固定在代码里。

## Checklist

- [x] 确认 `prompts/onbody.py` 中包含中文保真约束，且位于模板最前面、最高优先级。
- [x] 确认 `prompts/onbody.py` 中包含中文上身图基础调性 prompt：直闪、略过曝接近爆白、锁骨中心、不露脸、头发入画、同色系上衣，仅保留 `y2k / vintage editorial` 两个英文美学标签。
- [x] 确认 `prompts/onbody.py` 中的长度映射完全覆盖：35-41、42-50、51-60、61-75、76+。
- [x] 为低于 35cm 的输入返回明确错误，不进入生成流程。
- [x] 实现 `position_prompt_fragment(length_cm)`，输出格式为“位置短语，约 N cm”。
- [x] 实现 `build_onbody_prompt(length_cm, style_note=None)`，把位置短语、基础调性和可选风格备注拼成最终 prompt。
- [x] 创建 `prompts/flatlay.py`，写入中文保真约束，且位于模板最前面、最高优先级。
- [x] 创建 `prompts/flatlay.py`，写入中文平拍图基础调性 prompt：自然光、方向感、织物分层、系列摆放、考究构图。
- [x] 实现 `build_flatlay_prompt(style_note=None)`，支持追加一句风格备注。
- [x] 创建 `config/colors.py`，保存 12 个色系枚举：黑、白、银、金、古铜、红、粉、紫、蓝、绿、棕米、多色。
- [x] 写一个最小验证命令，检查 35、41、42、50、51、60、61、75、76 的映射结果。
- [x] 运行 `python -m compileall prompts config`，确认 prompt 与 config 模块语法通过。

## Done Criteria

- [x] 上身和平拍 prompt 都能通过函数生成。
- [x] 上身 prompt 不依赖模型自行从长度数字推断位置。
- [x] onbody / flatlay 基础 prompt 都以中文为主，不使用英文模板。
- [x] 色系枚举可被 library 和 UI 复用。
