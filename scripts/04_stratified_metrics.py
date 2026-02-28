#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""04_stratified_metrics.py

（可选）在你已有预测 mask 的情况下，做分层评估指标统计。

输入：
- frame_index.csv：由 01_build_frame_index.py 生成（或 run_all.py 生成）
- dataset_root：PRMI 数据集根目录（包含 train/val/test）
- pred_root：预测 mask 根目录
- pred_pattern：预测文件相对路径模板（默认与 GT 结构一致）

输出：
- outputs/metrics/per_frame_metrics.csv（可选，较大）
- outputs/metrics/metrics_overall.csv
- outputs/metrics/metrics_by_seq_len_bucket.csv
- outputs/metrics/metrics_by_dt_bucket.csv
- outputs/metrics/metrics_by_dynamic.csv

注意：
- 本脚本假设 GT mask 文件名来自 JSON 字段 binary_mask（例如 GT_*.png）。
- 默认 GT 路径模板：{split}/masks_pixel_gt/{subset}/{binary_mask}
- 默认预测路径模板：{split}/{subset}/{binary_mask}
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import time
from pathlib import Path
from typing import Dict

import pandas as pd

from prmi_stratified_eval.metrics import compute_binary_seg_metrics, load_binary_mask


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--frame_index", type=str, default="outputs/frame_index.csv")
    p.add_argument("--dataset_root", type=str, required=True, help="PRMI 数据集根目录（含 train/val/test）")
    p.add_argument("--pred_root", type=str, required=True, help="预测 mask 根目录")
    p.add_argument("--gt_pattern", type=str, default="{split}/masks_pixel_gt/{subset}/{binary_mask}")
    p.add_argument("--pred_pattern", type=str, default="{split}/{subset}/{binary_mask}")
    p.add_argument("--threshold_gt", type=int, default=0)
    p.add_argument("--threshold_pred", type=int, default=0)
    p.add_argument("--out_dir", type=str, default="outputs/metrics")
    p.add_argument("--save_per_frame", action="store_true", help="是否保存每帧指标（60031 行左右）")
    p.add_argument("--max_items", type=int, default=0, help="调试用：只跑前 N 条（0=全部）")
    return p.parse_args()


def load_frame_index(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".pkl":
        return pd.read_pickle(path)
    return pd.read_csv(path)


def format_path(root: Path, pattern: str, row: Dict) -> Path:
    rel = pattern.format(**row)
    return root / rel


def agg_metrics(df: pd.DataFrame, group_cols, out_path: Path) -> None:
    g = df.groupby(group_cols)
    t = g.agg(
        n=("dice", "size"),
        dice_mean=("dice", "mean"),
        iou_mean=("iou", "mean"),
        precision_mean=("precision", "mean"),
        recall_mean=("recall", "mean"),
    ).reset_index()
    t.to_csv(out_path, index=False, encoding="utf-8-sig")


def main() -> None:
    args = parse_args()
    df = load_frame_index(Path(args.frame_index))

    dataset_root = Path(args.dataset_root)
    pred_root = Path(args.pred_root)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = df.to_dict(orient="records")
    if args.max_items and args.max_items > 0:
        rows = rows[: args.max_items]

    metrics_records = []
    t0 = time.time()
    for i, r in enumerate(rows, start=1):
        gt_path = format_path(dataset_root, args.gt_pattern, r)
        pred_path = format_path(pred_root, args.pred_pattern, r)

        if not gt_path.exists():
            raise FileNotFoundError(f"GT not found: {gt_path}")
        if not pred_path.exists():
            raise FileNotFoundError(f"Pred not found: {pred_path}")

        gt = load_binary_mask(gt_path, threshold=args.threshold_gt)
        pred = load_binary_mask(pred_path, threshold=args.threshold_pred)

        m = compute_binary_seg_metrics(pred=pred, gt=gt)

        metrics_records.append(
            {
                "subset": r["subset"],
                "split": r["split"],
                "image_name": r["image_name"],
                "binary_mask": r.get("binary_mask", ""),
                "seq_len_bucket": r.get("seq_len_bucket", ""),
                "dt_bucket": r.get("dt_bucket", ""),
                "dynamic": bool(r.get("dynamic", False)),
                "dice": m.dice,
                "iou": m.iou,
                "precision": m.precision,
                "recall": m.recall,
                "tp": m.tp,
                "fp": m.fp,
                "fn": m.fn,
                "tn": m.tn,
            }
        )

        # 简单进度
        if i % 500 == 0:
            dt = time.time() - t0
            print(f"processed {i}/{len(rows)}  ({dt:.1f}s)")
    dfm = pd.DataFrame.from_records(metrics_records)

    if args.save_per_frame:
        dfm.to_csv(out_dir / "per_frame_metrics.csv", index=False, encoding="utf-8-sig")

    # 汇总
    agg_metrics(dfm, ["subset", "split"], out_dir / "metrics_overall.csv")
    agg_metrics(dfm, ["subset", "split", "seq_len_bucket"], out_dir / "metrics_by_seq_len_bucket.csv")
    agg_metrics(dfm, ["subset", "split", "dt_bucket"], out_dir / "metrics_by_dt_bucket.csv")
    agg_metrics(dfm, ["subset", "split", "dynamic"], out_dir / "metrics_by_dynamic.csv")

    print(f"Saved metrics to: {out_dir}")


if __name__ == "__main__":
    main()
