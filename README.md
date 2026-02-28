# PRMI（去除 Switchgrass-300）分层统计与绘图代码工程

本工程用于读取 PRMI 的 `labels_image_gt/*.json`（即每张图像的 `has_root` 等元数据），重建 time-lapse 序列，并按以下维度做 split-wise 分层统计：

- **seq_len**：同一 `(location, tube_num, depth)` 序列的帧数  
- **Δt(dt_prev)**：同一序列中相邻两帧的时间间隔（天），首帧记为 `NA`  
- **dynamic/static**：序列内 `has_root` 是否发生变化（`flips>=1` 为 dynamic）

分桶规则与论文/文档一致：

- seq_len：`1` / `2-3` / `4-6` / `>=7`
- Δt(dt_prev)：`<=30` / `30-90` / `>90`（首帧为 `NA`）
- dynamic：`static(flips=0)` vs `dynamic(flips>=1)`

---

## 1. 目录结构

```text
prmi_stratified_eval_project/
├── prmi_stratified_eval/          # 核心库
│   ├── __init__.py
│   ├── constants.py               # 默认配置、表格文件名
│   ├── io.py                      # 读取 zip/目录中的 JSON
│   ├── parsing.py                 # 从 image_name 解析 timestamp
│   ├── sequences.py               # 重建序列，计算 seq_len/dt_prev/flips
│   ├── aggregation.py             # 输出表格 A/B/C/D/E/F
│   └── plotting.py                # matplotlib 绘图
├── scripts/                       # 可执行脚本
│   ├── 01_build_frame_index.py
│   ├── 02_make_tables.py
│   ├── 03_make_plots.py
│   └── run_all.py                 # 一键跑完
├── data/                          # 放 PRMI_JSON.zip（或解压后的 JSON）
├── outputs/
│   ├── frame_index.csv            # 生成的“按帧”索引（run_all 生成）
│   ├── tables/                    # 生成的表格 CSV
│   └── figures/                   # 生成的 PNG 图
└── requirements.txt
```

---

## 2. 安装依赖

建议使用 Python 3.9+：

```bash
pip install -r requirements.txt
```

---

## 3. 准备数据（JSON）

你可以使用：

- **zip**：`PRMI_JSON.zip`（内部含 `train/val/test/*.json`）
- **目录**：解压后目录，例如 `PRMI_JSON/train/*.json` 等

---

## 4. 运行方式

### 4.1 一键执行（推荐）

```bash
python scripts/run_all.py --json_zip data/PRMI_JSON.zip
```

输出会写入：

- `outputs/frame_index.csv`
- `outputs/tables/*.csv`
- `outputs/figures/*.png`

### 4.2 分步执行

1) 构建 frame_index

```bash
python scripts/01_build_frame_index.py --json_zip data/PRMI_JSON.zip --out outputs/frame_index.csv
```

2) 生成表格

```bash
python scripts/02_make_tables.py --frame_index outputs/frame_index.csv --out_dir outputs/tables
```

3) 绘图

```bash
python scripts/03_make_plots.py --tables_dir outputs/tables --out_dir outputs/figures
```

---

## 5. 输出表格说明

- **Table A**：`tableA_seq_len_buckets.csv`  
  subset × split × {1, 2-3, 4-6, >=7}（单位：帧）

- **Table B**：`tableB_dt_buckets.csv`  
  subset × split × {<=30, 30-90, >90, NA}（单位：帧）

- **Table C**：`tableC_dynamic_static.csv`  
  subset × split × {static, dynamic}（单位：帧）

- **Table D**：`tableD_n_sequences.csv`  
  subset × split 的序列总数（单位：序列）

- **Table E**：`tableE_seq_len_distribution.csv`  
  subset × split 的“序列长度分布”（单位：序列；列名是具体长度 1,2,3,...）

- **Table F（附加）**：`tableF_basic_stats.csv`  
  subset × split 的 root/non-root/总数/比例（单位：帧）

---

## 6. 输出图像说明

默认会生成：

- `fig_tableA_seq_len_buckets_{split}.png`（每个 split 一张，stacked bar）
- `fig_tableB_dt_buckets_{split}.png`
- `fig_tableC_dynamic_static_{split}.png`（并排柱状图）
- `fig_tableD_n_sequences.png`

如需自定义图表样式，可在 `prmi_stratified_eval/plotting.py` 中修改或新增绘图函数。


---

## 7. （可选）分层评估指标（需要你的预测 mask）

如果你已经有模型输出的预测 mask（png），可以用 `scripts/04_stratified_metrics.py` 做分层指标统计。

### 7.1 假设的 GT / Pred 路径组织方式

- GT：`{dataset_root}/{split}/masks_pixel_gt/{subset}/{binary_mask}`
- Pred（默认）：`{pred_root}/{split}/{subset}/{binary_mask}`

其中 `binary_mask` 来自 JSON 字段（例如 `GT_Peanut_T001_L001_2017.06.08_082034_EED_DPI120.png`）。

### 7.2 运行示例

```bash
python scripts/04_stratified_metrics.py \
  --frame_index outputs/frame_index.csv \
  --dataset_root /path/to/PRMI \
  --pred_root /path/to/preds \
  --save_per_frame
```

输出会在 `outputs/metrics/` 下生成多张指标汇总表（overall / by seq_len_bucket / by dt_bucket / by dynamic）。

如果你的预测文件组织方式不同，可通过 `--pred_pattern` 自定义模板，例如：

```bash
python scripts/04_stratified_metrics.py \
  --dataset_root /path/to/PRMI \
  --pred_root /path/to/preds \
  --pred_pattern "{split}/masks_pixel_gt/{subset}/{binary_mask}"
```
