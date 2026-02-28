from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
from PIL import Image


@dataclass(frozen=True)
class SegMetrics:
    dice: float
    iou: float
    precision: float
    recall: float
    tp: int
    fp: int
    fn: int
    tn: int


def load_binary_mask(path: Path, threshold: int = 0) -> np.ndarray:
    """读取二值 mask（png/jpg 等），返回 bool 数组。

    默认规则：像素值 > threshold 视为前景（1）。
    """
    img = Image.open(path).convert("L")
    arr = np.array(img)
    return (arr > threshold)


def compute_binary_seg_metrics(pred: np.ndarray, gt: np.ndarray) -> SegMetrics:
    """二值分割指标（Dice/IoU/Precision/Recall）。"""
    if pred.shape != gt.shape:
        raise ValueError(f"pred/gt shape mismatch: {pred.shape} vs {gt.shape}")

    pred = pred.astype(bool)
    gt = gt.astype(bool)

    tp = int(np.logical_and(pred, gt).sum())
    fp = int(np.logical_and(pred, np.logical_not(gt)).sum())
    fn = int(np.logical_and(np.logical_not(pred), gt).sum())
    tn = int(np.logical_and(np.logical_not(pred), np.logical_not(gt)).sum())

    # 避免 0/0：若 gt 与 pred 都全 0，则认为是完美（1.0）
    dice_den = 2 * tp + fp + fn
    iou_den = tp + fp + fn
    prec_den = tp + fp
    rec_den = tp + fn

    dice = 1.0 if dice_den == 0 else (2 * tp) / dice_den
    iou = 1.0 if iou_den == 0 else tp / iou_den
    precision = 1.0 if prec_den == 0 else tp / prec_den
    recall = 1.0 if rec_den == 0 else tp / rec_den

    return SegMetrics(
        dice=float(dice),
        iou=float(iou),
        precision=float(precision),
        recall=float(recall),
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
    )
