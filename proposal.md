# RockyZone 出图工作台产品需求与技术落地方案

版本：v0.1 草案  
日期：2026-05-31  
定位：开发蓝图 + 面试作品集文档

---

## 1. 项目概览

### 1.1 项目目标

RockyZone 出图工作台是一款面向单一真实用户的 Python Web 应用，用于解决 vintage 日本回流饰品店铺 RockyZone 在小红书上新前的图片生产痛点。

当前痛点不是“不会拍”，而是每次拍摄都需要重新搭场景、补光、调角度、补拍，单件商品常常耗时 30 分钟以上，导致上新拖延。项目希望通过 AI 图像生成，把“商品原图 -> RockyZone 调性成品候选图”压缩成一个可复用、可评测、可迭代的工作流。

MVP 的目标是：

- 输入一张商品原图。
- 由用户在 v1 手动选择出图模式，避免早期自动品类识别误判拖累体验。
- 系统根据模式、色系、品类从自有风格库中匹配参考图。
- 并行调用主力模型和备选模型，生成 4-6 张候选图。
- 用户在画廊中挑选、下载、重生，并静默记录使用数据。

### 1.2 用户价值

对 RockyZone 来说，本项目的价值不只是“生成漂亮图片”，而是把过去依赖体力、场景和状态的拍摄流程，变成一个可重复调用的生产系统。

核心价值包括：

- 降低上新阻力：减少拍摄准备、补光和反复补拍时间。
- 保持店铺调性：生成图必须像 RockyZone 过去自己拍的图，而不是泛化的电商图。
- 提高候选密度：一次生成 4-6 张候选，允许人工保留审美把关。
- 形成面试项目素材：保留范围决策、模型评测、数据复盘和 v2 优先级判断。

### 1.3 独特性来源

项目的差异化不来自“接入某个图像模型”，而来自 RockyZone 自有调性 DNA：

- 两套明确分离的出图子系统：上身图和平拍图不能混用。
- 自有风格库：只使用用户自己拍摄或拥有使用权的历史满意图片。
- 三重标签体系：每张参考图以 `mode + color + category` 建立索引。
- 人工审美闭环：AI 负责批量候选，用户负责最终采纳。
- 数据驱动复盘：用真实生成、下载、采纳和省时数据决定 v2，而不是提前堆功能。

---

## 2. 用户画像

### 2.1 n=1 深度画像

用户是 RockyZone 店主，研二学生，目标方向为 AI 产品经理或游戏发行运营。用户同时具备三种身份：

- 店铺经营者：需要稳定、高效地产出小红书上新图片。
- 审美决策者：对 RockyZone 的 y2k、vintage editorial、昭和中古调性有明确偏好。
- vibecoding 项目 owner：希望通过 Codex 等工具完成一个能讲清产品判断和技术取舍的作品集项目。

### 2.2 使用场景

典型使用场景是“准备上新但不想重新完整拍摄”的晚上或周末：

1. 用户用手机或相机拍一张商品平拍原图，重点保证商品本体清楚。
2. 打开 Gradio 工作台。
3. 进入单次生成工作台 Tab。
4. 上传商品图，手动选择上身模式或平拍模式。
5. 选择或填写品类、色系，可选输入一句风格备注。
6. 系统匹配自有风格库参考图并生成候选。
7. 用户挑选可用图下载，必要时单图或全部重生。

### 2.3 使用频次

预期使用频次与店铺上新节奏绑定：

- 轻量使用：每周 1-2 次，每次处理 1-3 件商品。
- 集中上新：每月 1-2 次，每次处理 5-10 件商品。
- 模型评测期：前期会高频测试不同模型和 prompt，重点记录质量与失败模式。

### 2.4 成功标准

MVP 成功不要求每张图都完美，而要求流程能够稳定产出可选候选：

- 单件商品从原图到候选图的主动操作时间明显少于传统拍摄。
- 每次生成的 4-6 张候选中至少有 1 张可直接使用或轻微修图后使用。
- 上身模式不露脸、锁骨中心、闪光过曝感稳定。
- 平拍模式自然光、织物层次、系列摆放感稳定。
- 使用日志能支持后续复盘采纳率、省时效果和模型失败模式。

---

## 3. 调性 DNA 与模式边界

### 3.1 模式一：上身图 onbody

适用品类：

- 项链
- choker
- 可挂在脖颈或锁骨区域展示的饰品

固定调性：

- 闪光灯直闪，不是自然光。
- 肌肤亮部略过曝，接近爆白，几乎无中间调。
- 饰品有锐利高光反射，颜色饱和。
- 身后可见明显闪光阴影。
- y2k / vintage editorial / 千禧年杂志感。
- 构图以锁骨为中心，绝对不露脸，头发自然垂落入画。
- 上衣颜色与饰品同色系联动。

基础调性 prompt：

```text
严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；
不要重新设计、不要美化、不要替换任何部件。

闪光灯直闪，绝对不是自然光。
肌肤略过曝接近爆白，画面干净，几乎无中间调。
饰品被闪光灯打出锐利高光，颜色饱和。
锁骨为中心构图，不露脸，头发自然垂落入画。
上衣与饰品同色系。
整体是 y2k / vintage editorial 调性。
```

### 3.2 模式二：平拍图 flatlay

适用品类：

- 胸针
- 耳钉
- 发夹
- 戒指
- 其他不适合佩戴上身展示的饰品

固定调性：

- 室内自然光，柔和且有方向感，不是闪光灯。
- 织物分层背景，如羊毛、亚麻、纹理纸、深色印花布。
- 生活气与考究感混合。
- 多件成系列摆放，构图讲究。

基础调性 prompt：

```text
严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；
不要重新设计、不要美化、不要替换任何部件。

室内自然光，柔和但有方向感，绝对不是闪光灯。
织物分层背景，可使用羊毛、亚麻、纹理纸或深色印花布。
画面有生活气，也有考究感。
多件饰品成系列摆放，构图讲究。
整体是 vintage editorial 调性，温暖、克制、像 RockyZone 过去自己拍的图。
```

### 3.3 v1 分流策略

v1 不做自动品类识别作为主流程。用户先手动选择模式：

- 选择 `onbody`：走上身图 prompt、参考图库和构图约束。
- 选择 `flatlay`：走平拍图 prompt、参考图库和构图约束。

这是一个刻意的 MVP 取舍。自动识别品类看起来更“智能”，但早期误判会直接导致错用风格库和 prompt，生成结果不可用。v1 先保证人工可控和输出稳定，自动品类识别放到 v1.5 或 v2，以真实使用数据决定是否值得做。

---

## 4. MVP 功能列表

MVP 采用 Gradio，先做两个 Tab：

1. 风格库建库
2. 单次生成工作台

不做日志查看 Tab。日志采用后台静默写入，用于后续统计。

### 4.1 Tab 1：风格库建库

目标：把用户过往满意图片整理成可被模型调用的自有风格库。

页面组件：

- 批量图片上传组件：上传历史满意图。
- 模式选择：`onbody` / `flatlay`。
- 色系选择：从有限枚举中选择。
- 品类输入或选择：如 necklace、choker、brooch、earrings、hairclip、ring。
- 质量分：1-5 分，用于优先匹配高质量参考图。
- 自由标签：如阴雕、昭和、琉璃、重工、青金石。
- 备注输入：记录构图、光线、为什么满意。
- 保存按钮：写入图片文件和 `style_library/index.json`。

色系枚举写入可编辑 config，v1 使用 12 个桶：

```text
黑 / 白 / 银 / 金 / 古铜 / 红 / 粉 / 紫 / 蓝 / 绿 / 棕米 / 多色
```

重要边界：

- 材质和系列名不是颜色。
- 阴雕、昭和、琉璃等作为自由标签存入 `index.json`。
- v1 匹配时只使用 mode、color、category，不使用自由标签。

### 4.2 风格库数据规则

图片文件路径只用于人工浏览方便：

```text
style_library/<mode>/<color>/<id>.jpg
```

逻辑上的唯一真相源是：

```text
style_library/index.json
```

`index.json` 字段建议：

```json
{
  "id": "onbody_purple_0001",
  "file_path": "style_library/onbody/紫/onbody_purple_0001.jpg",
  "mode": "onbody",
  "color": "紫",
  "category": "necklace",
  "quality_score": 5,
  "tags": ["琉璃", "重工", "昭和"],
  "notes": "紫色项链，上衣同色系，闪光阴影明显。",
  "created_at": "2026-05-31T20:00:00+08:00"
}
```

后续代码逻辑只读取 `index.json`，不从文件夹结构反推 mode、color 或 category。

### 4.3 Tab 2：单次生成工作台

目标：完成单件商品的候选图生成。

页面组件：

- 商品原图上传：拖拽上传。
- 商品名输入框：可选。
- 品类输入或选择：用于匹配参考图和生成兜底名称。
- 模式选择：用户手动选择 `onbody` 或 `flatlay`。
- 色系选择：用户选择 12 个颜色桶之一。
- 长度(cm)数字输入：仅上身模式使用，用于确定项链佩戴位置。
- 风格备注输入：可选，一句话补充本次想要的方向。
- 参考图预览：展示系统匹配到的 2-3 张参考图。
- 手动替换参考图入口：自动匹配不满意时可替换。
- 生成按钮：调用主力模型 + 备选模型。
- 画廊展示：展示 4-6 张候选图。
- 下载按钮：下载单张候选图。
- 单图重生：对某张不满意时重生。
- 全部重生：重新生成整组候选。
- 模型来源标签：显示每张图来自哪个模型。

上身模式不提供“佩戴位置”下拉选择器。页面只保留一个「长度(cm)」数字输入，代码用查表方式把长度转换成明确的位置短语，并把“位置短语，约 N cm”一起拼进上身 prompt。不要让图像模型自己从长度数字推断佩戴位置。

长度映射：

```text
35-41: 作为 choker 紧贴脖颈根部佩戴
42-50: 佩戴后自然落在锁骨位置
51-60: 落在锁骨稍下方、胸口上方
61-75: 垂落在胸口上方
76+:   长款，垂落在胸前
```

上身模式长度输入最小值设为 35cm；低于 35cm 时不进入生成流程，避免模型靠数字自行猜测。

### 4.4 参考图匹配规则

MVP 使用规则匹配：

1. 根据用户选择的 mode、color、category 查询 `index.json`。
2. 第一级：优先返回同 mode、同 color、同 category 的图片。
3. 第二级：如果精确匹配不足，放宽 category，返回同 mode、同 color 的图片。
4. 第三级：如果同色系仍不足，放宽 color，返回同 mode 任意色系的图片。
5. 每一级内部按 quality_score 从高到低排序。
6. 取 2-3 张作为 style anchor。
7. 仍无结果时允许用户手动上传临时参考图，但记录为未入库参考。

这个顺序先松品类、再松颜色，避免过早丢失颜色信号。对 RockyZone 来说，色系往往比细分品类更影响画面调性和服装/背景联动。

暂不做 embedding 或颜色直方图匹配。原因是 MVP 阶段的目标是验证工作流和调性锁定，不是先优化检索算法。embedding 和颜色直方图作为 v2 优化候选保留。

### 4.5 生成图输出规则

默认输出比例：

```text
3:4
```

生成图保存路径：

```text
generated/<timestamp>_<product>/<model>_<idx>.png
```

`<product>` 生成规则：

- 用户填写商品名时，使用手动商品名。
- 用户未填写时，使用 `品类_时间戳` 兜底，例如 `necklace_20260530_1430`。
- 不使用上传文件名，因为原图通常是 `IMG_xxxx`，不具备业务意义。

### 4.6 静默使用日志

v1 不做日志查看页面，但每次生成和下载都自动追加写入：

```text
logs/usage.jsonl
```

建议字段：

```json
{
  "event": "download",
  "timestamp": "2026-05-31T20:00:00+08:00",
  "product_name": "purple_glass_necklace",
  "category": "necklace",
  "mode": "onbody",
  "color": "紫",
  "model": "gpt-image-1.5",
  "image_path": "generated/20260531_2000_purple_glass_necklace/gpt-image-1.5_01.png",
  "downloaded": true,
  "accepted_signal": true
}
```

v1 用“下载”作为弱采纳信号。更精确的采纳确认、日志查看和统计面板放到 v1.5。

---

## 5. 技术架构

### 5.1 技术栈

已定技术栈：

- Python 3.11+
- Gradio
- uv
- 本地文件系统 + JSON 元数据
- `.env` + `python-dotenv`
- 异步模型调用：`asyncio.gather`

计划依赖：

```text
gradio
openai
google-genai
fal-client
volcengine-python-sdk[ark]
pillow
python-dotenv
httpx
```

依赖说明：

- Google Gemini 使用新版 `google-genai`，不再使用已废弃的 `google-generativeai`。adapter 采用 client 模式：

```python
from google import genai

client = genai.Client()
```

- 火山方舟 / Seedream 使用官方 Ark 运行时入口。官方示例安装方式为 `volcengine-python-sdk[ark]`，代码入口为 `from volcenginesdkarkruntime import Ark`。不要只写裸 `volcengine-python-sdk`，避免装到不含 Ark runtime 的错误入口。

- OpenAI 图像 API v1 主力模型使用 `gpt-image-1.5`，与 ChatGPT 网页端 GPT Image 1.5 测试口径保持一致。`gpt-image-2` 记录为可选升级项，等 API 可用性和实际评测确认后再切换，v1 不默认使用。

### 5.2 建议模块拆分

MVP 不建议把所有代码塞进单个超大 `app.py`。更适合采用轻量模块化，方便后续面试讲解和迭代。

建议结构：

```text
rockyzone_studio/
  proposal.md
  pyproject.toml
  .env.example
  .gitignore
  app.py
  config/
    colors.py
    settings.py
  prompts/
    onbody.py
    flatlay.py
models/
    base.py
    openai_adapter.py
    gemini_adapter.py
    fal_adapter.py
    seedream_adapter.py
  library/
    index_store.py
    ingest.py
    matcher.py
  generation/
    pipeline.py
    output_store.py
  logging_utils/
    usage_logger.py
  style_library/
    index.json
    onbody/
    flatlay/
  generated/
  logs/
  eval/
    inputs/
```

拆分原则：

- `app.py` 只负责 Gradio 页面和事件绑定。
- `prompts/` 只放两套模式 prompt 模板。
- `models/` 做模型 adapter，统一输入输出。
- `library/` 管风格库入库、索引和匹配。
- `generation/` 管生成流程、并行调用、保存结果。
- `logging_utils/` 管 jsonl 日志。

这样既不会过度工程化，也能让项目在面试中体现清晰架构。

### 5.3 Adapter 设计要点

`gemini_adapter.py` 使用新版 `google-genai` client 模式：

```python
from google import genai

client = genai.Client()
```

它只负责把统一的 `GenerationRequest` 转换成 Gemini 图像生成所需的 prompt、商品图和参考图输入，再把返回图片统一保存为本地文件路径。

`seedream_adapter.py` 对接火山方舟 Ark：

```python
from volcenginesdkarkruntime import Ark

client = Ark(
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key=os.getenv("ARK_API_KEY"),
)
```

Seedream 图像生成优先走 Ark SDK 的 `client.images.generate(...)`。如果后续发现 SDK 对本项目需要的图生图、多参考图或流式返回支持不稳定，再在 adapter 内切换为 `httpx` REST 调用；外层生成管线不感知差异。

`openai_adapter.py` v1 默认模型字符串固定为：

```python
OPENAI_IMAGE_MODEL = "gpt-image-1.5"
```

OpenAI adapter 优先利用 GPT Image 1.5 的保留式编辑能力：编辑时只改指定部分，并在 prompt 最前面加入中文保真约束：“严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；不要重新设计、不要美化、不要替换任何部件。” 这一点用于缓解图像模型常见的饰品被篡改问题。`gpt-image-2` 只作为可选升级项记录，不进入 v1 默认配置。

### 5.4 模型调用抽象

所有模型 adapter 使用统一输入输出。

输入建议：

```python
GenerationRequest(
    product_image_path: str,
    reference_image_paths: list[str],
    mode: str,
    category: str,
    color: str,
    length_cm: float | None,
    prompt: str,
    aspect_ratio: str = "3:4",
    count: int = 2,
)
```

输出建议：

```python
GenerationResult(
    model_name: str,
    image_paths: list[str],
    raw_response: dict,
    cost_estimate_usd: float | None,
    error: str | None,
)
```

主流程：

1. 用户上传商品图并选择 mode、category、color。
2. 上身模式填写 length_cm，由代码映射为佩戴位置短语。
3. 读取 `style_library/index.json`。
4. 匹配 2-3 张参考图。
5. 选择对应 prompt 模板。
6. 组装生成请求。
7. 用 `asyncio.gather` 并行调用主力模型和备选模型。
8. 保存输出图到 `generated/`。
9. 在 Gradio Gallery 中展示。
10. 写入 `logs/usage.jsonl`。

### 5.5 模型选型策略

MVP 写代码前必须先做网页端手动模型评测。原因是图像生成质量高度不稳定，且上身图和平拍图可能适合不同模型。

候选模型：

- Gemini 2.5 Flash Image
- Flux Kontext Pro
- Flux Kontext Max
- GPT Image 1.5 / API model `gpt-image-1.5`
- 即梦 / Seedream

OpenAI 路线说明：

- v1 主力 API 模型使用 `gpt-image-1.5`，与 ChatGPT 网页端 GPT Image 1.5 的手动测试保持一致。
- 重点利用 1.5 的保留式编辑能力，并把中文保真约束放在 onbody / flatlay 模板最前面，尽量让模型保留商品原图中的饰品结构与细节，只改变展示场景、光线、构图和调性。
- `gpt-image-2` 记录为未来可选升级项。它不进入 v1 默认模型，除非后续 API 可用性、成本和 RockyZone 两种模式评测结果都支持升级。

已知账号状态：

- 已有 ChatGPT Plus。
- 已有 Gemini Pro。
- 需要补注册 fal.ai、即梦、火山引擎。

评测必须两种模式分开进行：

- 上身模式选主力 + 备选。
- 平拍模式选主力 + 备选。

单张候选图成本上限：

```text
$0.20 / 张
```

### 5.6 数据流

风格库数据流：

```text
历史满意图上传
-> 用户填写 mode/color/category/quality_score/tags/notes
-> 图片保存到 style_library/<mode>/<color>/
-> 元数据写入 style_library/index.json
```

单次生成数据流：

```text
商品原图上传
-> 用户选择 mode/category/color
-> 上身模式填写 length_cm，并由代码映射为佩戴位置短语
-> matcher 从 index.json 选 2-3 张参考图
-> prompt 模板组装
-> 主力模型 + 备选模型并行生成
-> 图片保存到 generated/
-> Gallery 展示
-> 生成与下载事件写入 logs/usage.jsonl
```

---

## 6. 完整任务清单

### 阶段 0：项目初始化前确认

- [ ] 用户审阅并确认 `proposal.md`。
- [ ] 确认是否开始初始化项目。
- [ ] 确认未来项目文档是否继续放根目录，或后续统一迁移到 `docs/`。

### 阶段 1：环境准备

- [ ] 检查目录状态。
- [ ] 如用户确认，执行 `uv init`，使用 Python 3.11+。
- [ ] 执行 `uv venv` 创建 `.venv`。
- [ ] 执行 `uv add` 安装依赖：
  - `gradio`
  - `openai`
  - `google-genai`
  - `fal-client`
  - `"volcengine-python-sdk[ark]"`
  - `pillow`
  - `python-dotenv`
  - `httpx`
- [ ] 创建 `.env.example`，列出 API key 占位符：
  - `OPENAI_API_KEY`
  - `GOOGLE_API_KEY`
  - `FAL_KEY`
  - `ARK_API_KEY`
- [ ] 创建 `.gitignore`：
  - `.env`
  - `.venv/`
  - `__pycache__/`
  - `generated/`
  - `style_library/`
  - `logs/`
- [ ] 创建轻量模块化项目目录。

### 阶段 2：模型评测

- [ ] 准备评测测试集，放入 `eval/inputs/`。
- [ ] 测试集包含：
  - 上身模式商品原图若干张。
  - 平拍模式商品原图若干张。
  - 对应历史满意参考图。
- [ ] 补注册 fal.ai、即梦、火山引擎。
- [ ] 用网页端手动跑模型，不先消耗 API 开发成本。
- [ ] 两种模式分别测试 5 类模型。
- [ ] 按 1-5 分记录评分：
  - 调性还原度。
  - 饰品细节准确度。
  - 构图一致性。
  - 致命错误。
  - 多候选一致性。
  - 首次成功率。
- [ ] 分别为上身和平拍选择主力模型和备选模型。
- [ ] 将评测结论记录到 `model_eval.md`。
- [ ] 沉淀两套 prompt 初稿到 `prompts/onbody.py` 和 `prompts/flatlay.py`。

### 阶段 3：基础代码骨架

- [ ] 创建 `app.py`。
- [ ] 创建 `config/colors.py`，保存 12 个色系枚举。
- [ ] 创建 `config/settings.py`，集中保存路径和环境变量读取。
- [ ] 创建 `prompts/`，保存两套 prompt 模板。
- [ ] 创建 `models/base.py`，定义统一请求与响应结构。
- [ ] 创建各模型 adapter 文件。
- [ ] 创建 `library/index_store.py`，负责读写 `index.json`。
- [ ] 创建 `library/matcher.py`，实现规则匹配与降级策略。
- [ ] 创建 `generation/pipeline.py`，编排参考图、prompt 和模型调用。
- [ ] 创建 `generation/output_store.py`，负责命名和保存生成图。
- [ ] 创建 `logging_utils/usage_logger.py`，负责写入 jsonl。

### 阶段 4：风格库建库功能

- [ ] 在 Gradio 中创建“风格库建库” Tab。
- [ ] 实现批量上传历史满意图。
- [ ] 支持选择 mode、color、category。
- [ ] 支持填写 quality_score、tags、notes。
- [ ] 保存图片到 `style_library/<mode>/<color>/`。
- [ ] 将所有元数据写入 `style_library/index.json`。
- [ ] 确保后续逻辑只依赖 `index.json`，不从路径反推标签。

### 阶段 5：最小生成链路

- [ ] 在 Gradio 中创建“单次生成工作台” Tab。
- [ ] 支持商品原图上传。
- [ ] 支持可选商品名输入。
- [ ] 支持手动选择 mode、category、color。
- [ ] 上身模式支持「长度(cm)」数字输入，不提供佩戴位置下拉选择器。
- [ ] 在代码里实现 `length_cm -> 位置短语` 查表映射，并把“位置短语，约 N cm”拼入上身 prompt。
- [ ] 支持输入一句风格备注。
- [ ] 从风格库匹配 2-3 张参考图。
- [ ] 参考图不足时按三级阶梯降级：`mode+color+category` -> `mode+color` -> `mode`。
- [ ] 组装对应 prompt。
- [ ] 先跑通“商品图 + 参考图 + prompt -> 1 张图”。

### 阶段 6：并行生成与画廊

- [ ] 改造为主力模型 + 备选模型并行调用。
- [ ] 单次生成 4-6 张候选。
- [ ] 保存生成图到 `generated/<timestamp>_<product>/`。
- [ ] Gallery 展示候选图。
- [ ] 显示每张图的模型来源。
- [ ] 支持单张下载。
- [ ] 支持单图重生。
- [ ] 支持全部重生。
- [ ] 下载事件写入 `logs/usage.jsonl`。

### 阶段 7：真实测试与复盘

- [ ] 用 3 件真实待上新商品跑全流程，包含两种模式。
- [ ] 记录原拍图时间 vs 工具生成时间。
- [ ] 记录每次候选图数量和下载数量。
- [ ] 用下载作为弱采纳信号，估算单件采纳率。
- [ ] 记录模型失败模式。
- [ ] 记录模式误选或未来自动识别可能误判点。
- [ ] 写入 `eval_log.md`。
- [ ] 复盘生成 `v2_priority.md`。

---

## 7. 风险与未知项

### 7.1 模型质量不稳定

图像模型可能在饰品细节、材质、文字、人体局部和构图上不稳定。尤其上身图需要严格不露脸，任何露脸都属于致命错误。

应对策略：

- 上身和平拍分开评测模型。
- 保留主力 + 备选模型。
- 一次生成多个候选，不追求单张必成。
- v1 先人工挑选，v1.5 再考虑 vision 审核与自动重生。

### 7.2 品类误判

自动品类识别如果早期误判，会导致模式和参考图库都错，输出不可用。

应对策略：

- v1 手动选择模式。
- category 由用户选择或填写。
- 自动识别放到 v1.5/v2，并以低置信度确认机制上线。

### 7.3 参考图不足或分布不均

某些色系可能没有足够参考图，导致匹配失败或风格不稳定。

应对策略：

- 同色同品类优先。
- 同色同品类不足时，先回退到同 mode、同 color。
- 同色仍不足时，再回退到同 mode 任意色系。
- 建库阶段记录 quality_score，优先使用高质量图片。
- 后续根据日志补齐缺口色系。

### 7.4 API 成本

成本不是主要约束，但单张候选图需控制在 $0.20 以内。并行调用多个模型会放大成本。

应对策略：

- 先网页端手动评测，再接 API。
- 主力 + 备选模型数量可配置。
- 记录 cost_estimate，便于后续统计。

### 7.5 API 可用性与账号准备

不同平台 API 权限、地区、计费方式和模型名称可能变化。

应对策略：

- 初始化前补注册 fal.ai、即梦、火山引擎。
- adapter 层隔离平台差异。
- 单个平台不可用时不影响整体架构。

### 7.6 参考图版权与调性污染

当前风格库图片全部为用户自己拍摄或拥有使用权，法律风险低。但必须避免混入外部图片。

原因有两层：

- 法律层面：避免外部图片版权风险。
- 审美层面：外部图片会污染 RockyZone 自有调性，削弱项目差异化。

### 7.7 Gradio 交互能力边界

Gradio 足够支撑 MVP，但在复杂状态管理、日志分析、批量任务队列上不如完整前端框架。

应对策略：

- MVP 只做两个 Tab。
- 日志查看、统计面板、复杂队列放 v1.5 或 v2。
- 先验证工作流价值，再决定是否升级技术栈。

---

## 8. v2 候选优先级框架

v2 不提前做功能堆叠，而是根据真实使用数据排序。

### 8.1 决策数据

v2 优先级主要依据：

- 单件商品平均省时。
- 每次生成的下载率。
- 下载图最终是否发布。
- 上身和平拍各自的首次成功率。
- 模型失败模式频次。
- 用户手动重生次数。
- 参考图匹配失败或降级次数。
- 哪些色系最常缺参考图。

### 8.2 候选方向

候选一：自动品类识别

- 触发条件：手动选模式成为明显负担，且日志显示模式选择稳定。
- 方案：vision 模型打标 + 低置信度时用户确认。

候选二：vision 审核与自动重生

- 触发条件：候选图中不可用图比例高，尤其上身图露脸问题频繁。
- 方案：用 vision 模型判断是否符合 RockyZone 调性，不合格则自动重生。

候选三：文案生成

- 触发条件：图片流程稳定后，上新文案仍明显耗时。
- 范围：标题公式、2-3 行正文、内行词汇库。

候选四：微信公众号发布

- 触发条件：用户拥有认证服务号或认证订阅号，且图片生产流程已稳定。
- 说明：只考虑官方 API，不做灰色自动化。

候选五：色系策展

- 触发条件：用户频繁需要决定搭配什么上衣或组合哪些饰品。
- 范围：建议搭配色，不直接替代用户审美判断。

候选六：封面 4 宫格拼图

- 触发条件：人工拼图耗时明显，且发布数据证明封面对点击率影响大。
- 注意：人工拼可能更精准，不默认自动化。

候选七：LoRA 微调

- 触发条件：参考图 + prompt + 审核层仍无法锁住调性。
- 原则：只有数据证明简单方案不够时才投入。
- 说明：现代 LoRA 可通过 fal.ai 或 Replicate API 化训练，不等于从零做 ML，但仍需要明确收益。

---

## 9. 明确不做的范围

v1 不做：

- 自动发布到小红书。
- 自动发布到微信朋友圈。
- 用户系统或登录。
- 数据库。
- 文案生成。
- 色系策展自动配衣服。
- 专门的日志查看 Tab。
- 复杂样式美化。
- LoRA 微调。

永久砍掉：

- 小红书自动发布：无开放 API，浏览器自动化封号风险高。
- 微信朋友圈自动发布：无官方 API，第三方工具风险高。

这两个决定是面试中值得强调的范围控制：项目不是为了“看起来全自动”，而是为了把最关键的调性产出链路做稳。

---

## 10. 面试复盘视角

这个项目适合从四条主线讲：

### 10.1 为什么分两套模式

RockyZone 的上身图和平拍图不是同一种图片任务。上身图的关键是闪光灯、过曝、锁骨、不露脸和服装色系联动；平拍图的关键是自然光、织物层次和系列摆放。混成一个 prompt 会让模型学到互相冲突的信号，所以必须拆成两套子系统。

### 10.2 为什么先手动选模式

自动识别听起来高级，但早期最大风险是误判。一旦把项链误分到平拍，或者把戒指误分到上身，后面的参考图、prompt 和模型输出都会错。v1 先让用户手动选模式，是为了把最核心的生成链路跑稳。

### 10.3 为什么用风格库而不是只写 prompt

prompt 能描述风格，但很难稳定传达 RockyZone 的具体审美。自有风格库把过去最满意的图片变成可检索资产，是这个项目的差异化护城河。它也能形成长期数据积累，而不是每次都靠临时描述。

### 10.4 为什么不一上来做 LoRA

LoRA 不是不能做，但它应该是后备方案。先验证参考图 + prompt + 人工挑选能否满足需求，再根据失败数据判断是否需要训练。这样更符合产品经理的数据驱动思路，也避免过早把项目复杂度拉高。

### 10.5 为什么砍掉自动发布

自动发布看起来能让链路更完整，但小红书和朋友圈缺少开放、安全、稳定的官方 API。强行做浏览器自动化会引入封号和维护风险。对 RockyZone 来说，真正的瓶颈是出图调性，不是点击发布按钮。

---

## 11. 当前待确认后续动作

本文件确认后，下一步不直接写核心功能，而是按顺序进入：

1. 初始化 Python + uv 项目。
2. 建立 `.env.example`、`.gitignore` 和目录结构。
3. 准备评测测试集。
4. 先做网页端模型评测。
5. 评测完成后再开始模型 adapter 和 Gradio 工作台。

在用户审阅并确认本 proposal 之前，不开始任务清单的实际执行。
