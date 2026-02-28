#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""02_make_tables.py

从 frame_index（CSV/PKL）生成分层统计表格（Table A/B/C/D/E/F），输出到 outputs/tables。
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

from prmi_stratified_eval import aggregation as agg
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
    p.add_argument("--frame_index", type=str, default="outputs/frame_index.csv", help="01 脚本输出的 frame_index 文件")
    p.add_argument("--out_dir", type=str, default="outputs/tables", help="表格输出目录")
    return p.parse_args()


def load_frame_index(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".pkl":
        return pd.read_pickle(path)
    return pd.read_csv(path)


def main() -> None:
    args = parse_args()
    frame_path = Path(args.frame_index)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_frame_index(frame_path)

    tA = agg.tableA_seq_len_buckets_frames(df)
    tB = agg.tableB_dt_buckets_frames(df)
    tC = agg.tableC_dynamic_static_frames(df)
    tD = agg.tableD_n_sequences(df)
    tE = agg.tableE_seq_len_distribution_sequences(df)
    tF = agg.tableF_basic_stats_frames(df)

    agg.save_table(tA, out_dir / TABLE_A_SEQ_LEN_BUCKETS)
    agg.save_table(tB, out_dir / TABLE_B_DT_BUCKETS)
    agg.save_table(tC, out_dir / TABLE_C_DYNAMIC)
    agg.save_table(tD, out_dir / TABLE_D_N_SEQUENCES)
    agg.save_table(tE, out_dir / TABLE_E_SEQ_LEN_DISTRIBUTION)
    agg.save_table(tF, out_dir / TABLE_F_BASIC_STATS)

    print(f"Saved tables to: {out_dir}")
    print("-", TABLE_A_SEQ_LEN_BUCKETS)
    print("-", TABLE_B_DT_BUCKETS)
    print("-", TABLE_C_DYNAMIC)
    print("-", TABLE_D_N_SEQUENCES)
    print("-", TABLE_E_SEQ_LEN_DISTRIBUTION)
    print("-", TABLE_F_BASIC_STATS)


if __name__ == "__main__":
    main()
