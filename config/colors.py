COLOR_BUCKETS = [
    "黑",
    "白",
    "银",
    "金",
    "古铜",
    "红",
    "粉",
    "紫",
    "蓝",
    "绿",
    "棕米",
    "多色",
]


def is_valid_color(color: str) -> bool:
    return color in COLOR_BUCKETS
