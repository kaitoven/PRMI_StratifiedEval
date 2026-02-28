from __future__ import annotations

import re
from typing import Optional

import pandas as pd

# 匹配 image_name 中的 "YYYY.MM.DD_HHMMSS" 段
_TS_PATTERN = re.compile(r"(\d{4}\.\d{2}\.\d{2})_(\d{6})")


def parse_timestamp_from_image_name(image_name: str) -> pd.Timestamp:
    """从 PRMI 的 image_name 中解析采集时间戳（精确到秒）。

    示例：
        Papaya_T019_L051_2015.06.11_134954_BAZ_DPI150.jpg

    返回：
        pandas.Timestamp；若解析失败返回 pd.NaT
    """
    m = _TS_PATTERN.search(image_name)
    if not m:
        return pd.NaT
    date_str, time_str = m.group(1), m.group(2)
    # 日期格式：%Y.%m.%d；时间格式：HHMMSS
    return pd.to_datetime(f"{date_str} {time_str}", format="%Y.%m.%d %H%M%S", errors="coerce")


def safe_int(x) -> Optional[int]:
    """尽量把 x 转为 int，失败则返回 None。"""
    try:
        return int(x)
    except Exception:
        return None
