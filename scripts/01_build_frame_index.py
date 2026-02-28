#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""01_build_frame_index.py

从 PRMI 的 labels_image_gt JSON（zip 或目录）读取数据，构建“按帧”的分析索引表：
- timestamp
- seq_len / dt_prev_days / flips / dynamic
- seq_len_bucket / dt_bucket

输出为 CSV（默认）。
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


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--json_zip", type=str, default=None, help="PRMI_JSON.zip 路径（优先）")
    p.add_argument("--json_dir", type=str, default=None, help="解压后的 JSON 根目录（包含 train/val/test 子目录）")
    p.add_argument("--out", type=str, default="outputs/frame_index.csv", help="输出索引表路径（.csv 或 .pkl）")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if not args.json_zip and not args.json_dir:
        raise SystemExit("必须指定 --json_zip 或 --json_dir")

    if args.json_zip:
        df_raw = load_prmi_from_zip(args.json_zip)
    else:
        df_raw = load_prmi_from_dir(args.json_dir)

    df_frames = build_frame_index(df_raw)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.suffix.lower() == ".pkl":
        df_frames.to_pickle(out_path)
    else:
        # 默认 CSV（utf-8-sig 方便 Excel 打开）
        df_frames.to_csv(out_path, index=False, encoding="utf-8-sig")

    print(f"Saved frame_index: {out_path}  (rows={len(df_frames)})")


if __name__ == "__main__":
    main()
