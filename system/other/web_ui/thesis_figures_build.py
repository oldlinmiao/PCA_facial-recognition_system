"""毕业论文 12 张图的 Matplotlib 绘制（无 Streamlit，仅供预计算脚本调用）。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patches
from matplotlib import font_manager as fm

from .thesis_figures_spec import ACC_BAR_MODELS, K_SENSITIVITY_MODELS


def _ensure_cn_font() -> None:
    """与 ui_style 一致的最小中文字体配置（避免循环导入 streamlit 其它逻辑时可单独用）。"""
    import matplotlib as mpl

    mpl.rcParams["axes.unicode_minus"] = False
    preferred = ("Microsoft YaHei", "SimHei", "PingFang SC", "Noto Sans CJK SC")
    for name in preferred:
        try:
            path = fm.findfont(fm.FontProperties(family=name), fallback_to_default=False)
        except TypeError:
            path = fm.findfont(fm.FontProperties(family=name))
        if path and "dejavu" not in path.lower():
            plt.rcParams["font.family"] = ["sans-serif"]
            plt.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
            break
    plt.rcParams["font.size"] = 10


def save_fig(fig: plt.Figure, path: Path, *, dpi: int = 140) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)


def build_accuracy_comparison(
    path: Path,
    *,
    dataset_cn: str,
    k_display: int,
    accuracies: list[float],
    dpi: int = 140,
) -> None:
    """图1-4：9 模型准确率柱状图。"""
    _ensure_cn_font()
    shorts = [m["short"] for m in ACC_BAR_MODELS]
    assert len(accuracies) == len(shorts)
    x = np.arange(len(shorts))
    fig, ax = plt.subplots(figsize=(11, 4.2))
    fill_colors = {
        "PCA+ED": "#4d4d4d",
        "KPCA-RBF+ED": "#08306b",
        "KPCA-Poly+ED": "#2171b5",
        "KPCA-Sig+ED": "#6baed6",
        "PCA+SVM": "#7f0000",
        "KPCA-RBF+SVM": "#b2182b",
        "KPCA-Poly+SVM": "#ef8a62",
        "KPCA-Sig+SVM": "#fddbc7",
        "CNN": "#238b45",
    }
    lws = [2.4 if m["is_baseline"] else 1.0 for m in ACC_BAR_MODELS]
    colors = [fill_colors[s] for s in shorts]
    bw = 0.68
    bars = []
    for i in range(len(shorts)):
        b = ax.bar(x[i], accuracies[i], width=bw, color=colors[i], edgecolor="black", linewidth=lws[i])
        bars.append(b[0])
    for i, (b, acc) in enumerate(zip(bars, accuracies)):
        ax.text(
            b.get_x() + b.get_width() / 2,
            min(acc + 1.2, 102),
            f"{acc:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8,
        )
        if ACC_BAR_MODELS[i]["is_baseline"]:
            ax.text(
                b.get_x() + b.get_width() / 2,
                acc + 4.5,
                "Baseline",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color="#333333",
            )

    baseline_acc = accuracies[0]
    ax.axhline(baseline_acc, color="#666666", linestyle="--", linewidth=1.0, alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(shorts, rotation=22, ha="right", fontsize=9)
    ax.set_ylabel("准确率 (%)")
    ax.set_ylim(0, min(110, max(accuracies) * 1.18 + 8))
    ax.set_title(f"{dataset_cn}数据集识别准确率对比（k={k_display}）")
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_k_sensitivity(
    path: Path,
    *,
    dataset_cn: str,
    k_grid: list[int],
    curves: dict[str, list[float]],
    chosen_k: int,
    dpi: int = 140,
) -> None:
    """图5-6：k 对准确率影响。"""
    _ensure_cn_font()
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for m in K_SENSITIVITY_MODELS:
        short = m["short"]
        ys = curves.get(short)
        if ys is None or len(ys) != len(k_grid):
            continue
        ax.plot(
            k_grid,
            ys,
            marker="o",
            linewidth=2,
            markersize=5,
            color=m["color"],
            label=short,
        )
    ax.set_xlabel("降维维度 k")
    ax.set_ylabel("准确率 (%)")
    ax.set_title(f"降维维度k对识别准确率的影响（{dataset_cn}）")
    ax.grid(True, alpha=0.28)
    ax.legend(loc="lower right", fontsize=8)
    ymax = max((max(v) for v in curves.values() if v), default=100.0)
    ax.set_ylim(0, min(105.0, ymax * 1.12 + 4.0))
    ax.axvline(chosen_k, color="#444444", linestyle="--", linewidth=1.2, alpha=0.9)
    y_hi = ax.get_ylim()[1]
    ax.text(
        chosen_k,
        y_hi * 0.96,
        "选定k",
        ha="center",
        va="top",
        fontsize=9,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", alpha=0.9, edgecolor="#888888"),
    )
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_kernel_comparison(
    path: Path,
    *,
    kernel_labels: list[str],
    k_values: list[int],
    acc_matrix: list[list[float]],
    kernel_colors: list[str],
    dpi: int = 140,
) -> None:
    """图7：三核 × 三根 k 柱子。acc_matrix[ki][j] = 第 ki 个 k × 第 j 种核。"""
    _ensure_cn_font()
    n_k = len(k_values)
    n_ker = len(kernel_labels)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.22
    x0 = np.arange(n_ker)
    for ki, kv in enumerate(k_values):
        offs = (ki - (n_k - 1) / 2) * width
        vals = [acc_matrix[ki][j] for j in range(n_ker)]
        bar_cols = [kernel_colors[j] for j in range(n_ker)]
        ax.bar(
            x0 + offs,
            vals,
            width,
            label=f"k={kv}",
            color=bar_cols,
            edgecolor="black",
            linewidth=0.5,
            alpha=0.92,
        )
    ax.set_xticks(x0)
    ax.set_xticklabels(kernel_labels)
    ax.set_ylabel("准确率 (%)")
    ax.set_title("三种核函数识别性能对比（YaleB，SVM分类器）")
    ax.legend(title="维数 k", fontsize=8)
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_classifier_comparison(
    path: Path,
    *,
    dataset_cn: str,
    acc_pca_ed: float,
    acc_pca_svm: float,
    acc_k_ed: float,
    acc_k_svm: float,
    dpi: int = 140,
) -> None:
    """图8-9：PCA / KPCA-RBF 两组 ED vs SVM。"""
    _ensure_cn_font()
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    groups = ["PCA", "KPCA-RBF"]
    w = 0.36
    ed_c = "#a6cee3"
    svm_c = "#08306b"

    def pair(ax_off: int, ed: float, svm: float) -> None:
        ax.bar(ax_off - w / 2, ed, w, color=ed_c, edgecolor="black", linewidth=0.6)
        ax.bar(ax_off + w / 2, svm, w, color=svm_c, edgecolor="black", linewidth=0.6)
        ax.text(ax_off - w / 2, ed + 1.0, f"{ed:.1f}%", ha="center", fontsize=8)
        ax.text(ax_off + w / 2, svm + 1.0, f"{svm:.1f}%", ha="center", fontsize=8)
        delta = svm - ed
        pct = (delta / ed * 100.0) if ed > 1e-6 else 0.0
        y_arrow = max(ed, svm) + 3
        ax.annotate(
            "",
            xy=(ax_off + w / 2, svm + 0.4),
            xytext=(ax_off - w / 2, ed + 0.4),
            arrowprops=dict(arrowstyle="->", color="#444444", lw=1.2),
        )
        ax.text(ax_off, y_arrow + 4, f"Δ {delta:+.1f}pp ({pct:+.1f}%)", ha="center", fontsize=8, color="#222222")

    pair(0, acc_pca_ed, acc_pca_svm)
    pair(1, acc_k_ed, acc_k_svm)

    ax.set_xticks([0, 1])
    ax.set_xticklabels(groups)
    ax.set_ylabel("准确率 (%)")
    ax.set_title(f"分类器对比：1NN vs SVM（{dataset_cn}）")
    ax.set_ylim(0, max(acc_pca_ed, acc_pca_svm, acc_k_ed, acc_k_svm) * 1.22 + 22)
    ax.grid(True, axis="y", alpha=0.25)
    handles = [
        patches.Patch(facecolor=ed_c, edgecolor="black", label="ED（浅蓝）"),
        patches.Patch(facecolor=svm_c, edgecolor="black", label="SVM（深蓝）"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8)
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_traditional_vs_cnn_radar(
    path: Path,
    *,
    axes_labels: list[str],
    trad_values_0_100: list[float],
    cnn_values_0_100: list[float],
    dpi: int = 140,
) -> None:
    """图10：雷达图。"""
    _ensure_cn_font()
    n = len(axes_labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    trad = np.asarray(trad_values_0_100 + [trad_values_0_100[0]])
    cnn = np.asarray(cnn_values_0_100 + [cnn_values_0_100[0]])
    angles_closed = np.concatenate([angles, [angles[0]]])

    fig = plt.figure(figsize=(6.5, 6.5))
    ax = fig.add_subplot(111, polar=True)
    ax.plot(angles_closed, trad, color="#1f77b4", linewidth=2, label="KPCA-RBF+SVM（四集平均）")
    ax.fill(angles_closed, trad, color="#1f77b4", alpha=0.22)
    ax.plot(angles_closed, cnn, color="#d62728", linewidth=2, linestyle="--", label="CNN（四集平均）")
    ax.fill(angles_closed, cnn, color="#d62728", alpha=0.18)
    ax.set_thetagrids(angles * 180 / np.pi, axes_labels)
    ax.set_ylim(0, 100)
    ax.set_title("传统方法 vs CNN 多维度对比（4数据集平均）", pad=16)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.08), fontsize=8)
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_confusion_matrix_fig(
    path: Path,
    *,
    dataset_cn: str,
    cm_counts: np.ndarray,
    labels: list[str],
    dpi: int = 140,
) -> None:
    """图11：混淆矩阵（百分比 + 高误分格白框）。"""
    _ensure_cn_font()
    total = float(np.sum(cm_counts))
    if total <= 0:
        total = 1.0
    pct = cm_counts.astype(np.float64) / total * 100.0
    n = len(labels)
    fig, ax = plt.subplots(figsize=(min(14, 4 + n * 0.35), min(12, 4 + n * 0.35)))

    for i in range(n):
        for j in range(n):
            val = pct[i, j]
            if i == j:
                face = plt.cm.Greens(0.25 + 0.65 * min(val / max(np.diag(pct).max(), 1e-6), 1.0))
            else:
                face = plt.cm.Reds(0.15 + 0.55 * min(val / 15.0, 1.0))
            rect = patches.Rectangle((j, i), 1, 1, linewidth=0.6, edgecolor="#333333", facecolor=face)
            ax.add_patch(rect)
            ax.text(j + 0.5, i + 0.5, f"{val:.1f}%", ha="center", va="center", fontsize=max(5, 9 - n // 8), color="black")
            if i != j and val > 5.0:
                rect_h = patches.Rectangle(
                    (j + 0.04, i + 0.04),
                    0.92,
                    0.92,
                    linewidth=2.0,
                    edgecolor="white",
                    facecolor="none",
                )
                ax.add_patch(rect_h)

    ax.set_xlim(0, n)
    ax.set_ylim(n, 0)
    ax.set_xticks(np.arange(n) + 0.5)
    ax.set_yticks(np.arange(n) + 0.5)
    ax.set_xticklabels(labels, rotation=75, ha="right", fontsize=max(5, 8 - n // 10))
    ax.set_yticklabels(labels, fontsize=max(5, 8 - n // 10))
    ax.set_xlabel("预测类别")
    ax.set_ylabel("真实类别")
    ax.set_title(f"混淆矩阵：KPCA-RBF+SVM（{dataset_cn}）")
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def build_time_efficiency(
    path: Path,
    *,
    categories: list[str],
    train_ms: list[float],
    infer_ms: list[float],
    annot_train: list[str] | None = None,
    annot_infer: list[str] | None = None,
    dpi: int = 140,
) -> None:
    """图12：对数柱状图。train_ms/infer_ms 可为 0；绘图时用正 floor 避免 log 无效。"""
    _ensure_cn_font()
    floor = 0.1
    pt = np.maximum(np.asarray(train_ms, dtype=float), floor)
    pi = np.maximum(np.asarray(infer_ms, dtype=float), floor)

    fig, ax = plt.subplots(figsize=(10, 4.8))
    x = np.arange(len(categories))
    w = 0.36
    tr_c = "#08306b"
    inf_c = "#6baed6"
    ax.bar(x - w / 2, pt, w, label="训练", color=tr_c, edgecolor="black", linewidth=0.5)
    ax.bar(x + w / 2, pi, w, label="推理", color=inf_c, edgecolor="black", linewidth=0.5)
    ax.set_yscale("log")
    ax.axhline(100.0, color="#e6550d", linestyle="-", linewidth=1.1, label="100 ms 阈值")

    at = annot_train
    ai = annot_infer
    if at is None:
        at = [f"{float(v):.1f}" if float(v) >= 0.15 else "—" for v in train_ms]
    if ai is None:
        ai = [f"{float(v):.1f}" if float(v) >= 0.15 else "—" for v in infer_ms]

    for i in range(len(categories)):
        ax.text(i - w / 2, float(pt[i]) * 1.12, at[i], ha="center", fontsize=7)
        ax.text(i + w / 2, float(pi[i]) * 1.12, ai[i], ha="center", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=22, ha="right")
    ax.set_ylabel("耗时 (ms，对数刻度)")
    ax.set_title("训练与推理时间效率对比（对数坐标，ORL数据集）")
    ax.grid(True, which="both", axis="y", alpha=0.28)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    save_fig(fig, path, dpi=dpi)


def write_manifest(path: Path, payload: dict[str, Any]) -> None:
    import json

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
