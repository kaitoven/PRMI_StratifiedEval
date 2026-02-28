"""常量与默认配置"""

from __future__ import annotations

from typing import Tuple

# 默认序列键：同一子集内，以 (location, tube_num, depth) 唯一确定 tube-depth time-lapse 序列；
# 且 split-wise 评估：同一序列只在同一 split 内统计。
DEFAULT_SEQUENCE_KEYS: Tuple[str, ...] = ("subset", "split", "location", "tube_num", "depth")

# seq_len 分桶边界（与文档一致）
SEQ_LEN_BUCKETS = [
    ("1", lambda n: n == 1),
    ("2-3", lambda n: 2 <= n <= 3),
    ("4-6", lambda n: 4 <= n <= 6),
    (">=7", lambda n: n >= 7),
]

# Δt(dt_prev) 分桶（天）
# 说明：文档给出 <=30 / 30-90 / >90；实现为：
# - <=30
# - (30, 90]
# - >90
DT_BUCKET_LABELS = ("<=30", "30-90", ">90", "NA")

# 表格/输出文件命名
TABLE_A_SEQ_LEN_BUCKETS = "tableA_seq_len_buckets.csv"
TABLE_B_DT_BUCKETS = "tableB_dt_buckets.csv"
TABLE_C_DYNAMIC = "tableC_dynamic_static.csv"
TABLE_D_N_SEQUENCES = "tableD_n_sequences.csv"
TABLE_E_SEQ_LEN_DISTRIBUTION = "tableE_seq_len_distribution.csv"
TABLE_F_BASIC_STATS = "tableF_basic_stats.csv"
