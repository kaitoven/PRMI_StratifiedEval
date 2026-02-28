from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import pandas as pd

from .constants import DEFAULT_SEQUENCE_KEYS


def tableA_seq_len_buckets_frames(df_frames: pd.DataFrame) -> pd.DataFrame:
    """Table A：seq_len 分桶样本量（按帧数）。"""
    t = (
        df_frames.groupby(["subset", "split", "seq_len_bucket"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    # 规范列顺序
    for col in ["1", "2-3", "4-6", ">=7"]:
        if col not in t.columns:
            t[col] = 0
    return t[["subset", "split", "1", "2-3", "4-6", ">=7"]]


def tableB_dt_buckets_frames(df_frames: pd.DataFrame) -> pd.DataFrame:
    """Table B：Δt(dt_prev) 分桶样本量（按帧数；NA=序列首帧）。"""
    t = (
        df_frames.groupby(["subset", "split", "dt_bucket"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    for col in ["<=30", "30-90", ">90", "NA"]:
        if col not in t.columns:
            t[col] = 0
    return t[["subset", "split", "<=30", "30-90", ">90", "NA"]]


def tableC_dynamic_static_frames(df_frames: pd.DataFrame) -> pd.DataFrame:
    """Table C：静态/动态分层样本量（按帧数）。"""
    t = (
        df_frames.groupby(["subset", "split", "dynamic"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
        .rename(columns={False: "static(flips=0)", True: "dynamic(flips>=1)"})
    )
    if "static(flips=0)" not in t.columns:
        t["static(flips=0)"] = 0
    if "dynamic(flips>=1)" not in t.columns:
        t["dynamic(flips>=1)"] = 0
    return t[["subset", "split", "static(flips=0)", "dynamic(flips>=1)"]]


def tableD_n_sequences(df_frames: pd.DataFrame, sequence_keys: Tuple[str, ...] = DEFAULT_SEQUENCE_KEYS) -> pd.DataFrame:
    """Table D：各子集每个 split 的序列总数（n_sequences）。

    序列定义：同一子集内，以 (location, tube_num, depth) 唯一确定；split-wise 统计。
    """
    # 用去重后的 sequence_keys 计数
    t = (
        df_frames[list(sequence_keys)]
        .drop_duplicates()
        .groupby(["subset", "split"])
        .size()
        .reset_index(name="n_sequences")
    )
    return t.sort_values(["subset", "split"]).reset_index(drop=True)


def tableE_seq_len_distribution_sequences(
    df_frames: pd.DataFrame,
    sequence_keys: Tuple[str, ...] = DEFAULT_SEQUENCE_KEYS,
) -> pd.DataFrame:
    """Table E：每个 subset×split 的“序列长度分布”（按序列数）。"""
    # 先得到每条序列的长度
    seq_sizes = df_frames.groupby(list(sequence_keys)).size().reset_index(name="seq_len")
    dist = (
        seq_sizes.groupby(["subset", "split", "seq_len"])
        .size()
        .reset_index(name="n_sequences")
    )
    # wide
    wide = dist.pivot_table(
        index=["subset", "split"],
        columns="seq_len",
        values="n_sequences",
        fill_value=0,
        aggfunc="sum",
    ).reset_index()
    # columns 是 int（序列长度），转成 str 便于保存
    wide.columns = [str(c) if isinstance(c, int) else c for c in wide.columns]
    return wide.sort_values(["subset", "split"]).reset_index(drop=True)


def tableF_basic_stats_frames(df_frames: pd.DataFrame) -> pd.DataFrame:
    """附加：基础统计（按帧数）：root/non-root/总数/比例。"""
    g = df_frames.groupby(["subset", "split"])
    t = g.agg(
        n_frames=("image_name", "size"),
        n_root=("has_root", lambda s: int((s.astype(int) == 1).sum())),
        n_non_root=("has_root", lambda s: int((s.astype(int) == 0).sum())),
    ).reset_index()
    t["root_ratio"] = t["n_root"] / t["n_frames"]
    return t.sort_values(["subset", "split"]).reset_index(drop=True)


def save_table(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".csv":
        df.to_csv(out_path, index=False, encoding="utf-8-sig")
    elif out_path.suffix.lower() in {".xlsx", ".xls"}:
        df.to_excel(out_path, index=False)
    else:
        raise ValueError(f"不支持的输出格式: {out_path}")
