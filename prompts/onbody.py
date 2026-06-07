FIDELITY_CONSTRAINT = """严格保持饰品本体准确：颜色、形态、材质、串珠与坠饰/雕刻纹理的排列都不得改变；
不要重新设计、不要美化、不要替换任何部件。"""

ONBODY_TASK_INSTRUCTION = """提供的图片中，前面的参考图展示本店铺的拍摄风格，最后一张是本次要展示的商品（饰品本体）。
请生成这件商品被佩戴在符合参考风格的人物身上的成品上身图。"""

ONBODY_BASE_PROMPT = """
闪光灯直闪，绝对不是自然光。
肌肤略过曝接近爆白，画面干净，几乎无中间调。
饰品被闪光灯打出锐利高光，颜色饱和。
锁骨为中心构图，不露脸，头发自然垂落入画。
上衣与饰品同色系。
整体是 y2k / vintage editorial 调性。
""".strip()

_POSITION_BY_LENGTH_CM = (
    (35, 41, "作为 choker 紧贴脖颈根部佩戴"),
    (42, 50, "佩戴后自然落在锁骨位置"),
    (51, 60, "落在锁骨稍下方、胸口上方"),
    (61, 75, "垂落在胸口上方"),
    (76, None, "长款，垂落在胸前"),
)


def position_phrase_for_length_cm(length_cm: float) -> str:
    if length_cm < 35:
        raise ValueError("上身图生成的 length_cm 必须至少为 35cm。")

    for lower, upper, phrase in _POSITION_BY_LENGTH_CM:
        if upper is None and length_cm >= lower:
            return phrase
        if upper is not None and lower <= length_cm <= upper:
            return phrase

    raise ValueError(f"不支持的项链长度：{length_cm:g}cm")


def position_prompt_fragment(length_cm: float) -> str:
    phrase = position_phrase_for_length_cm(length_cm)
    return f"{phrase}，约 {length_cm:g} cm"


def build_onbody_prompt(length_cm: float, style_note: str | None = None) -> str:
    position_fragment = position_prompt_fragment(length_cm)
    parts = [
        ONBODY_TASK_INSTRUCTION,
        FIDELITY_CONSTRAINT,
        ONBODY_BASE_PROMPT,
        f"佩戴位置：{position_fragment}。",
        "严格按照上述佩戴位置短语呈现，不要让模型自行从长度数字推断位置。",
    ]
    if style_note:
        parts.append(f"补充风格备注：{style_note.strip()}")
    return "\n".join(parts)
