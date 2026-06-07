FIDELITY_CONSTRAINT = """严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；
不要重新设计、不要美化、不要替换任何部件。"""

FLATLAY_TASK_INSTRUCTION = """提供的图片中，前面的参考图展示本店铺的平拍风格，最后一张是本次要展示的商品。
请生成这件商品的平拍展示成品图，布光、背景、构图都符合参考风格。"""

FLATLAY_BASE_PROMPT = """
室内自然光，柔和但有方向感，绝对不是闪光灯。
织物分层背景，可使用羊毛、亚麻、纹理纸或深色印花布。
画面有生活气，也有考究感。
多件饰品成系列摆放，构图讲究。
整体是 vintage editorial 调性，温暖、克制、像 RockyZone 过去自己拍的图。
""".strip()


def build_flatlay_prompt(style_note: str | None = None) -> str:
    parts = [
        FLATLAY_TASK_INSTRUCTION,
        FIDELITY_CONSTRAINT,
        FLATLAY_BASE_PROMPT,
    ]
    if style_note:
        parts.append(f"补充风格备注：{style_note.strip()}")
    return "\n".join(parts)
