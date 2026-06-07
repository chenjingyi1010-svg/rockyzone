# RockyZone Studio Progress

来源：根目录 `proposal.md`。当前仓库没有 `docs/proposal.md`，因此本任务拆分以根目录 proposal 为准。

## Module Order

依赖顺序：prompts -> models -> library -> logging -> generation -> ui。

## Module Checklist

- [x] [prompts](./prompts.md)
- [x] [models](./models.md)
- [x] [library](./library.md)
- [x] [logging](./logging.md)
- [x] [generation](./generation.md)
- [x] [ui](./ui.md)

## Tracking Rules

- [x] 每个模块文件中的 checklist 全部完成后，才勾选本总览中的对应模块。
- [x] 每个模块至少跑一次对应的 compile 或 smoke 验证后，才能视为完成。
- [x] generation 开始前，prompts、models、library、logging 至少应完成最小可用版本。
- [x] UI 开始前，generation 至少应有无 API dry-run 链路。
- [x] 当前任务拆分确认前，不开始实现第一个模块。
