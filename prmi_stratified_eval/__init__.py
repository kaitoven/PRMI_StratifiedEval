"""PRMI Stratified Evaluation 工具包

用于从 PRMI 的 labels_image_gt JSON 中重建 time-lapse 序列，并按：
- seq_len（序列长度）
- Δt(dt_prev)（相邻帧间隔）
- dynamic/static（flips 是否发生变化）

生成分层统计表格，并绘制统计图。

本仓库默认遵循 PRMI（去除 Switchgrass-300）分层评估文档中的定义。
"""

__all__ = [
    "metrics",
    "io",
    "parsing",
    "sequences",
    "aggregation",
    "plotting",
]

__version__ = "0.1.0"
