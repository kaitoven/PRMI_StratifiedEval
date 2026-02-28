from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple, Union

import pandas as pd


@dataclass(frozen=True)
class JsonSource:
    """一个 JSON 文件的来源信息"""
    path: str  # zip 内路径或磁盘路径
    subset: str
    split: str  # train/val/test


def _infer_subset_split_from_name(name: str) -> Tuple[Optional[str], Optional[str]]:
    """从文件名/路径推断 subset 与 split。

    支持：
    - PRMI_JSON/train/Cotton_736x552_DPI150_train.json
    - Cotton_736x552_DPI150_train.json
    """
    p = Path(name)
    split = None
    # 优先用父目录（train/val/test）
    if p.parent.name in {"train", "val", "test"}:
        split = p.parent.name

    stem = p.stem  # 去掉 .json
    # 若 stem 末尾是 _train/_val/_test，也可推断
    for s in ("train", "val", "test"):
        if stem.endswith(f"_{s}"):
            split = split or s
            subset = stem[: -(len(s) + 1)]
            return subset, split

    return None, split


def discover_json_sources_from_zip(zip_path: Union[str, Path]) -> List[JsonSource]:
    """扫描 zip，返回其中所有 PRMI labels_image_gt JSON 的来源列表。"""
    zip_path = Path(zip_path)
    sources: List[JsonSource] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for name in zf.namelist():
            if not name.endswith(".json"):
                continue
            subset, split = _infer_subset_split_from_name(name)
            if subset is None or split is None:
                # 无法推断就跳过
                continue
            sources.append(JsonSource(path=name, subset=subset, split=split))
    return sorted(sources, key=lambda s: (s.split, s.subset, s.path))


def load_prmi_from_zip(zip_path: Union[str, Path]) -> pd.DataFrame:
    """从 PRMI_JSON.zip 读取全部 JSON，合并为一个 DataFrame（按帧记录）。"""
    zip_path = Path(zip_path)
    records = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        sources = discover_json_sources_from_zip(zip_path)
        for src in sources:
            raw = zf.read(src.path)
            data = json.loads(raw)
            if not isinstance(data, list):
                raise ValueError(f"JSON 不是 list: {src.path}")
            for item in data:
                if not isinstance(item, dict):
                    continue
                r = dict(item)
                r["subset"] = src.subset
                r["split"] = src.split
                records.append(r)
    df = pd.DataFrame.from_records(records)
    return df


def discover_json_sources_from_dir(json_root: Union[str, Path]) -> List[JsonSource]:
    """扫描目录，返回其中所有 JSON 的来源列表。

    期望结构：
        json_root/train/*.json
        json_root/val/*.json
        json_root/test/*.json
    """
    json_root = Path(json_root)
    sources: List[JsonSource] = []
    for split in ("train", "val", "test"):
        d = json_root / split
        if not d.exists():
            continue
        for f in sorted(d.glob("*.json")):
            subset, inferred_split = _infer_subset_split_from_name(str(f))
            if subset is None:
                continue
            sources.append(JsonSource(path=str(f), subset=subset, split=inferred_split or split))
    return sources


def load_prmi_from_dir(json_root: Union[str, Path]) -> pd.DataFrame:
    """从目录读取全部 JSON，合并为一个 DataFrame（按帧记录）。"""
    json_root = Path(json_root)
    records = []
    for src in discover_json_sources_from_dir(json_root):
        with open(src.path, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        if not isinstance(data, list):
            raise ValueError(f"JSON 不是 list: {src.path}")
        for item in data:
            if not isinstance(item, dict):
                continue
            r = dict(item)
            r["subset"] = src.subset
            r["split"] = src.split
            records.append(r)
    return pd.DataFrame.from_records(records)
