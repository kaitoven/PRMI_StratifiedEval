from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple

import numpy as np
import pandas as pd

from .constants import DEFAULT_SEQUENCE_KEYS
from .parsing import parse_timestamp_from_image_name


def bucket_seq_len(seq_len: int) -> str:
    """按文档规则分桶：1 / 2-3 / 4-6 / >=7"""
    if seq_len == 1:
        return "1"
    if 2 <= seq_len <= 3:
        return "2-3"
    if 4 <= seq_len <= 6:
        return "4-6"
    return ">=7"


def bucket_dt_prev_days(dt_prev_days: float) -> str:
    """按文档规则分桶：<=30 / 30-90 / >90 / NA"""
    if pd.isna(dt_prev_days):
        return "NA"
    if dt_prev_days <= 30:
        return "<=30"
    if dt_prev_days <= 90:
        return "30-90"
    return ">90"


def _count_flips(has_root_sorted: pd.Series) -> int:
    """统计序列内 has_root 的 0/1 变化次数（flips）。"""
    # diff 首项是 NaN，需要填 0
    return int(has_root_sorted.astype(int).diff().fillna(0).ne(0).sum())


def build_frame_index(
    df_raw: pd.DataFrame,
    sequence_keys: Tuple[str, ...] = DEFAULT_SEQUENCE_KEYS,
) -> pd.DataFrame:
    """从原始 JSON 记录构建 "按帧" 的分析索引表。

    输入 df_raw 必须至少包含：
        image_name, has_root, subset, split, location, tube_num, depth

    输出会新增列：
        timestamp, seq_len, dt_prev_days, flips, dynamic, seq_len_bucket, dt_bucket
    """
    required = {"image_name", "has_root", "subset", "split", "location", "tube_num", "depth"}
    missing = sorted(required - set(df_raw.columns))
    if missing:
        raise ValueError(f"df_raw 缺少必要列: {missing}")

    df = df_raw.copy()

    # 1) 解析时间戳
    df["timestamp"] = df["image_name"].astype(str).map(parse_timestamp_from_image_name)
    if df["timestamp"].isna().any():
        bad = df.loc[df["timestamp"].isna(), "image_name"].head(5).tolist()
        raise ValueError(f"有 image_name 无法解析时间戳，示例: {bad}")

    # 2) 按序列排序（确保 diff 与 flips 正确）
    sort_cols = list(sequence_keys) + ["timestamp"]
    df = df.sort_values(sort_cols).reset_index(drop=True)

    # 3) seq_len（每帧所属序列长度）
    df["seq_len"] = df.groupby(list(sequence_keys))["image_name"].transform("size")

    # 4) dt_prev_days（同一序列内相邻帧间隔）
    df["dt_prev_days"] = (
        df.groupby(list(sequence_keys))["timestamp"].diff().dt.total_seconds() / 86400.0
    )

    # 5) flips / dynamic（每帧所属序列的 flips）
    flips = df.groupby(list(sequence_keys))["has_root"].apply(_count_flips).rename("flips")
    df = df.join(flips, on=list(sequence_keys))
    df["dynamic"] = df["flips"].astype(int) >= 1

    # 6) 分桶
    df["seq_len_bucket"] = df["seq_len"].astype(int).map(bucket_seq_len)
    df["dt_bucket"] = df["dt_prev_days"].map(bucket_dt_prev_days)

    return df
