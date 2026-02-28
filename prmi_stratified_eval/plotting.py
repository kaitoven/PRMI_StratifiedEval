from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Sequence

import matplotlib
matplotlib.use("Agg")  # 服务器/无界面环境下绘图
import matplotlib.pyplot as plt
import pandas as pd


def _ensure_out_dir(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)


def plot_stacked_bars_by_split(
    table_df: pd.DataFrame,
    split_col: str,
    x_col: str,
    stack_cols: Sequence[str],
    out_dir: Path,
    filename_prefix: str,
    title_prefix: str,
    ylabel: str = "count",
) -> List[Path]:
    """对每个 split 画一张 stacked bar。"""
    _ensure_out_dir(out_dir)
    saved: List[Path] = []
    for split, g in table_df.groupby(split_col):
        g = g.sort_values(x_col)
        ax = g.set_index(x_col)[list(stack_cols)].plot(kind="bar", stacked=True, figsize=(12, 4))
        ax.set_title(f"{title_prefix} ({split})")
        ax.set_xlabel(x_col)
        ax.set_ylabel(ylabel)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        out_path = out_dir / f"{filename_prefix}_{split}.png"
        plt.savefig(out_path, dpi=200)
        plt.close()
        saved.append(out_path)
    return saved


def plot_grouped_bars_by_split(
    table_df: pd.DataFrame,
    split_col: str,
    x_col: str,
    value_cols: Sequence[str],
    out_dir: Path,
    filename_prefix: str,
    title_prefix: str,
    ylabel: str = "count",
) -> List[Path]:
    """对每个 split 画一张 grouped bar（并排柱状图）。"""
    _ensure_out_dir(out_dir)
    saved: List[Path] = []
    for split, g in table_df.groupby(split_col):
        g = g.sort_values(x_col)
        ax = g.set_index(x_col)[list(value_cols)].plot(kind="bar", stacked=False, figsize=(12, 4))
        ax.set_title(f"{title_prefix} ({split})")
        ax.set_xlabel(x_col)
        ax.set_ylabel(ylabel)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        out_path = out_dir / f"{filename_prefix}_{split}.png"
        plt.savefig(out_path, dpi=200)
        plt.close()
        saved.append(out_path)
    return saved


def plot_tableA_seq_len_buckets(tableA: pd.DataFrame, out_dir: Path) -> List[Path]:
    return plot_stacked_bars_by_split(
        table_df=tableA,
        split_col="split",
        x_col="subset",
        stack_cols=["1", "2-3", "4-6", ">=7"],
        out_dir=out_dir,
        filename_prefix="fig_tableA_seq_len_buckets",
        title_prefix="Table A: frames by seq_len bucket",
        ylabel="n_frames",
    )


def plot_tableB_dt_buckets(tableB: pd.DataFrame, out_dir: Path) -> List[Path]:
    return plot_stacked_bars_by_split(
        table_df=tableB,
        split_col="split",
        x_col="subset",
        stack_cols=["<=30", "30-90", ">90", "NA"],
        out_dir=out_dir,
        filename_prefix="fig_tableB_dt_buckets",
        title_prefix="Table B: frames by dt_prev bucket (days)",
        ylabel="n_frames",
    )


def plot_tableC_dynamic(tableC: pd.DataFrame, out_dir: Path) -> List[Path]:
    return plot_grouped_bars_by_split(
        table_df=tableC,
        split_col="split",
        x_col="subset",
        value_cols=["static(flips=0)", "dynamic(flips>=1)"],
        out_dir=out_dir,
        filename_prefix="fig_tableC_dynamic_static",
        title_prefix="Table C: static vs dynamic frames",
        ylabel="n_frames",
    )


def plot_tableD_n_sequences(tableD: pd.DataFrame, out_dir: Path) -> List[Path]:
    # pivot 成 wide 后按 split 画 grouped bar
    wide = tableD.pivot_table(index="subset", columns="split", values="n_sequences", fill_value=0).reset_index()
    # 这里不按 split 分多图，而是把 split 作为并排柱
    _ensure_out_dir(out_dir)
    ax = wide.set_index("subset").plot(kind="bar", figsize=(12, 4))
    ax.set_title("Table D: n_sequences by subset and split")
    ax.set_xlabel("subset")
    ax.set_ylabel("n_sequences")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    out_path = out_dir / "fig_tableD_n_sequences.png"
    plt.savefig(out_path, dpi=200)
    plt.close()
    return [out_path]
