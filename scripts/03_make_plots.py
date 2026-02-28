#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""03_make_plots.py

读取 outputs/tables 下的表格 CSV，并绘制统计图输出到 outputs/figures。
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

from prmi_stratified_eval.plotting import (
    plot_tableA_seq_len_buckets,
    plot_tableB_dt_buckets,
    plot_tableC_dynamic,
    plot_tableD_n_sequences,
)
from prmi_stratified_eval.constants import (
    TABLE_A_SEQ_LEN_BUCKETS,
    TABLE_B_DT_BUCKETS,
    TABLE_C_DYNAMIC,
    TABLE_D_N_SEQUENCES,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--tables_dir", type=str, default="outputs/tables", help="02 脚本输出的 tables 目录")
    p.add_argument("--out_dir", type=str, default="outputs/figures", help="图像输出目录")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    tables_dir = Path(args.tables_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tA = pd.read_csv(tables_dir / TABLE_A_SEQ_LEN_BUCKETS)
    tB = pd.read_csv(tables_dir / TABLE_B_DT_BUCKETS)
    tC = pd.read_csv(tables_dir / TABLE_C_DYNAMIC)
    tD = pd.read_csv(tables_dir / TABLE_D_N_SEQUENCES)

    paths = []
    paths += plot_tableA_seq_len_buckets(tA, out_dir)
    paths += plot_tableB_dt_buckets(tB, out_dir)
    paths += plot_tableC_dynamic(tC, out_dir)
    paths += plot_tableD_n_sequences(tD, out_dir)

    print(f"Saved figures to: {out_dir}")
    for p in paths:
        print("-", p.name)


if __name__ == "__main__":
    main()
