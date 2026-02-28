#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""run_all.py

一键执行：
1) 读取 JSON -> 构建 frame_index
2) 生成表格 A/B/C/D/E/F
3) 绘制统计图

示例：
    python scripts/run_all.py --json_zip data/PRMI_JSON.zip
"""

from __future__ import annotations

import sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


import argparse
from pathlib import Path

import pandas as pd

from prmi_stratified_eval.io import load_prmi_from_dir, load_prmi_from_zip
from prmi_stratified_eval.sequences import build_frame_index
from prmi_stratified_eval import aggregation as agg
from prmi_stratified_eval import plotting
from prmi_stratified_eval.constants import (
    TABLE_A_SEQ_LEN_BUCKETS,
    TABLE_B_DT_BUCKETS,
    TABLE_C_DYNAMIC,
    TABLE_D_N_SEQUENCES,
    TABLE_E_SEQ_LEN_DISTRIBUTION,
    TABLE_F_BASIC_STATS,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--json_zip", type=str, default=None, help="PRMI_JSON.zip 路径（优先）")
    p.add_argument("--json_dir", type=str, default=None, help="解压后的 JSON 根目录（包含 train/val/test 子目录）")
    p.add_argument("--out_root", type=str, default="outputs", help="输出根目录")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    out_root = Path(args.out_root)
    tables_dir = out_root / "tables"
    figs_dir = out_root / "figures"
    out_root.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)
    figs_dir.mkdir(parents=True, exist_ok=True)

    if not args.json_zip and not args.json_dir:
        raise SystemExit("必须指定 --json_zip 或 --json_dir")

    if args.json_zip:
        df_raw = load_prmi_from_zip(args.json_zip)
    else:
        df_raw = load_prmi_from_dir(args.json_dir)

    df_frames = build_frame_index(df_raw)
    frame_index_path = out_root / "frame_index.csv"
    df_frames.to_csv(frame_index_path, index=False, encoding="utf-8-sig")
    print(f"[1/3] frame_index saved: {frame_index_path} (rows={len(df_frames)})")

    tA = agg.tableA_seq_len_buckets_frames(df_frames)
    tB = agg.tableB_dt_buckets_frames(df_frames)
    tC = agg.tableC_dynamic_static_frames(df_frames)
    tD = agg.tableD_n_sequences(df_frames)
    tE = agg.tableE_seq_len_distribution_sequences(df_frames)
    tF = agg.tableF_basic_stats_frames(df_frames)

    agg.save_table(tA, tables_dir / TABLE_A_SEQ_LEN_BUCKETS)
    agg.save_table(tB, tables_dir / TABLE_B_DT_BUCKETS)
    agg.save_table(tC, tables_dir / TABLE_C_DYNAMIC)
    agg.save_table(tD, tables_dir / TABLE_D_N_SEQUENCES)
    agg.save_table(tE, tables_dir / TABLE_E_SEQ_LEN_DISTRIBUTION)
    agg.save_table(tF, tables_dir / TABLE_F_BASIC_STATS)

    print(f"[2/3] tables saved: {tables_dir}")

    plotting.plot_tableA_seq_len_buckets(tA, figs_dir)
    plotting.plot_tableB_dt_buckets(tB, figs_dir)
    plotting.plot_tableC_dynamic(tC, figs_dir)
    plotting.plot_tableD_n_sequences(tD, figs_dir)

    print(f"[3/3] figures saved: {figs_dir}")


if __name__ == "__main__":
    main()
