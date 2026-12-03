from __future__ import annotations

"""对比页折线图：供 Streamlit 与静态 PNG 导出共用（无 Streamlit 依赖）。"""

from enum import Enum, auto

import matplotlib.pyplot as plt
import pandas as pd

from .compare_presets import COMPARE_GRID_K_REQUESTED

COMPARE_METRIC_LABELS: dict[str, str] = {
    "accuracy": "准确率",
    "macro_f1": "Macro-F1",
    "train_time_sec": "训练耗时(s)",
    "infer_time_sec": "测试集推理总耗时(s)",
    "infer_time_per_image_sec": "单次推理均值(s)",
    "pca_cumulative_variance_ratio": "PCA 累积方差贡献率",
    "kpca_kernel_energy_ratio": "KPCA 核空间能量累积比",
}


class ComparePlotKind(Enum):
    OK = auto()
    NO_DATASET_IN_CACHE = auto()
    ALL_ROWS_FAILED = auto()
    NO_METRIC_VALUES = auto()
    NO_SERIES = auto()


def _is_cnn_config(label: str) -> bool:
    return "CNN" in label


def build_compare_line_figure(
    *,
    ds_name: str,
    df_all: pd.DataFrame,
    df_ok: pd.DataFrame,
    chosen_labels: list[str],
    metric_key: str,
    figsize: tuple[float, float],
) -> tuple[plt.Figure | None, ComparePlotKind, pd.DataFrame]:
    """绘制「单数据集 × 多配置 × k 网格」折线图。返回 (figure, 状态, 用于表格展示的 sub)。"""
    metric_col = metric_key
    sub_any = df_all[df_all["dataset"] == ds_name]
    sub = df_ok[(df_ok["dataset"] == ds_name) & (df_ok["config"].isin(chosen_labels))]
    sub_plot = sub[sub[metric_col].notna()].copy()

    if sub_any.empty:
        return None, ComparePlotKind.NO_DATASET_IN_CACHE, sub
    if sub.empty:
        return None, ComparePlotKind.ALL_ROWS_FAILED, sub
    if sub_plot.empty:
        return None, ComparePlotKind.NO_METRIC_VALUES, sub

    fig, ax = plt.subplots(figsize=figsize)
    x_grid = list(COMPARE_GRID_K_REQUESTED)

    for cfg in sorted(sub_plot["config"].unique()):
        block = sub_plot[sub_plot["config"] == cfg]
        if block.empty:
            continue
        if _is_cnn_config(cfg):
            v = block[metric_col].iloc[0]
            if pd.isna(v):
                continue
            ax.plot(
                [x_grid[0], x_grid[-1]],
                [float(v), float(v)],
                linestyle="--",
                linewidth=1.2,
                marker=None,
                label=f"{cfg}·水平",
            )
            continue
        blk = block[block["k_requested"].notna()].sort_values("k_requested")
        if blk.empty:
            continue
        ax.plot(
            blk["k_requested"],
            blk[metric_col],
            marker="o",
            markersize=3,
            label=cfg,
        )

    ax.set_xlabel("k（网格取值 10–120）")
    ax.set_ylabel(COMPARE_METRIC_LABELS.get(metric_key, metric_key))
    ax.set_xticks(x_grid)
    ax.tick_params(axis="x", rotation=45, labelsize=7)
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(True, alpha=0.3)

    n_series = len(ax.get_legend_handles_labels()[0])
    if n_series == 0:
        plt.close(fig)
        return None, ComparePlotKind.NO_SERIES, sub

    ncol = 2 if n_series > 10 else 1
    fig.subplots_adjust(left=0.11, right=0.54, bottom=0.20, top=0.94)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(1.02, 0.0),
        fontsize=5,
        frameon=True,
        framealpha=0.92,
        ncol=ncol,
        columnspacing=0.7,
        handlelength=1.0,
        handletextpad=0.35,
        labelspacing=0.28,
        borderpad=0.25,
    )
    return fig, ComparePlotKind.OK, sub
