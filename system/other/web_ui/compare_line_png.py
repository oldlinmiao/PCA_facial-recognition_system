from __future__ import annotations

"""对比折线图静态 PNG：路径由 数据集 + 指标 + 所选模型标签集合 决定；可与缓存同步预生成。"""

import hashlib
import itertools
import re
import sys
from collections.abc import Callable
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from test_datasets.unified_face_data import DATASET_OPTIONS

from .compare_line_chart import COMPARE_METRIC_LABELS, ComparePlotKind, build_compare_line_figure
from .compare_presets import COMPARE_PRESETS
from .constants import COMPARE_LINE_PNG_DIR
from .ui_style import configure_matplotlib_chinese, figure_compare_line


_NUMERIC_COLS = tuple(COMPARE_METRIC_LABELS.keys())


def coerce_compare_metrics_for_plots(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in _NUMERIC_COLS:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    if "error" not in out.columns:
        out["error"] = None
    return out


def _safe_slug(text: str) -> str:
    s = text.strip().replace(" ", "_")
    s = re.sub(r"[^\w\u4e00-\u9fff\-]+", "_", s, flags=re.UNICODE)
    return s or "x"


def compare_line_png_path(dataset_name: str, metric_key: str, model_labels: tuple[str, ...]) -> Path:
    """同一筛选条件始终对应同一文件，便于提前批量生成与下次直接读取。"""
    COMPARE_LINE_PNG_DIR.mkdir(parents=True, exist_ok=True)
    fp = hashlib.sha256("|".join(sorted(model_labels)).encode("utf-8")).hexdigest()[:14]
    return COMPARE_LINE_PNG_DIR / f"{_safe_slug(dataset_name)}__{_safe_slug(metric_key)}__{fp}.png"


def ensure_compare_line_png(
    df_all: pd.DataFrame,
    df_ok: pd.DataFrame,
    *,
    ds_name: str,
    metric_key: str,
    chosen_labels: list[str],
    dpi: int = 150,
) -> tuple[Path | None, ComparePlotKind | None, pd.DataFrame]:
    """
    若磁盘已有 PNG 则直接返回路径；否则尝试绘制并写入。
    返回 (路径或 None, 状态供提示, 当前筛选下的 sub 表)。
    """
    configure_matplotlib_chinese()
    labels_t = tuple(sorted(chosen_labels))
    path = compare_line_png_path(ds_name, metric_key, labels_t)
    sub = df_ok[(df_ok["dataset"] == ds_name) & (df_ok["config"].isin(chosen_labels))]

    if path.is_file():
        return path, ComparePlotKind.OK, sub

    fw, fh = figure_compare_line(overlay=False)
    fig, kind, sub_from_fig = build_compare_line_figure(
        ds_name=ds_name,
        df_all=df_all,
        df_ok=df_ok,
        chosen_labels=list(chosen_labels),
        metric_key=metric_key,
        figsize=(fw, fh),
    )
    table = sub_from_fig if not sub_from_fig.empty else sub

    if kind != ComparePlotKind.OK or fig is None:
        return None, kind, table

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path, ComparePlotKind.OK, table


def precompute_full_preset_pngs(df: pd.DataFrame, *, dpi: int = 150) -> None:
    """缓存写入后调用：对每个已在数据中出现的数据集 × 每个指标 × 全选模型各保证一张 PNG（已存在则跳过）。"""
    configure_matplotlib_chinese()
    preset_labels = [p["label"] for p in COMPARE_PRESETS]
    df_ok = df[df["error"].isna()].copy() if "error" in df.columns else df.copy()
    datasets = [d for d in DATASET_OPTIONS if d in set(df["dataset"].dropna().unique())]
    metrics = tuple(COMPARE_METRIC_LABELS.keys())
    fw, fh = figure_compare_line(overlay=False)

    for ds_name in datasets:
        for mk in metrics:
            path = compare_line_png_path(ds_name, mk, tuple(sorted(preset_labels)))
            if path.is_file():
                continue
            fig, kind, _ = build_compare_line_figure(
                ds_name=ds_name,
                df_all=df,
                df_ok=df_ok,
                chosen_labels=preset_labels,
                metric_key=mk,
                figsize=(fw, fh),
            )
            if kind != ComparePlotKind.OK or fig is None:
                if fig is not None:
                    plt.close(fig)
                continue
            fig.savefig(path, dpi=dpi, bbox_inches="tight")
            plt.close(fig)


def precompute_all_label_subsets(
    df: pd.DataFrame,
    *,
    dpi: int = 150,
    on_progress: Callable[[int, int], None] | None = None,
) -> tuple[int, int, int]:
    """
    离线：对缓存中出现的每个数据集 × 每个指标 × 模型标签的每个非空子集各生成一张 PNG（数量较大）。
    返回 (新写入张数, 已存在跳过, 无有效曲线跳过)。
    """
    configure_matplotlib_chinese()
    labels = [p["label"] for p in COMPARE_PRESETS]
    df_ok = df[df["error"].isna()].copy() if "error" in df.columns else df.copy()
    datasets = [d for d in DATASET_OPTIONS if d in set(df["dataset"].dropna().unique())]
    metrics = tuple(COMPARE_METRIC_LABELS.keys())

    subsets: list[tuple[str, ...]] = []
    for r in range(1, len(labels) + 1):
        for comb in itertools.combinations(labels, r):
            subsets.append(tuple(sorted(comb)))

    total = len(datasets) * len(metrics) * len(subsets)
    done = 0
    n_written = n_existing = n_bad = 0
    fw, fh = figure_compare_line(overlay=False)

    for ds_name in datasets:
        for mk in metrics:
            for labels_t in subsets:
                done += 1
                if on_progress:
                    on_progress(done, total)
                path = compare_line_png_path(ds_name, mk, labels_t)
                if path.is_file():
                    n_existing += 1
                    continue
                fig, kind, _ = build_compare_line_figure(
                    ds_name=ds_name,
                    df_all=df,
                    df_ok=df_ok,
                    chosen_labels=list(labels_t),
                    metric_key=mk,
                    figsize=(fw, fh),
                )
                if kind != ComparePlotKind.OK or fig is None:
                    if fig is not None:
                        plt.close(fig)
                    n_bad += 1
                    continue
                fig.savefig(path, dpi=dpi, bbox_inches="tight")
                plt.close(fig)
                n_written += 1

    return n_written, n_existing, n_bad


def warn_png_sync_failed(exc: BaseException) -> None:
    print(f"[compare_grid_cache] 同步折线图 PNG 失败（JSON 已保存）: {exc}", file=sys.stderr)
