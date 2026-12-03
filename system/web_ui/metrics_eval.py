from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support


def build_label_order(y_true: list[str], y_pred: list[str]) -> list[str]:
    return sorted(set(y_true) | set(y_pred))


def per_class_prf1_macro(
    y_true: list[str], y_pred: list[str], labels: list[str]
) -> tuple[list[dict[str, Any]], dict[str, float]]:
    """
    每类一行 P/R/F1，另返回 macro 平均（对 precision/recall/f1 分别 macro）。
    """
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    rows: list[dict[str, Any]] = []
    for i, lab in enumerate(labels):
        rows.append(
            {
                "class": lab,
                "precision": float(prec[i]),
                "recall": float(rec[i]),
                "f1": float(f1[i]),
            }
        )
    macro = {
        "macro_precision": float(np.mean(prec)) if len(prec) else 0.0,
        "macro_recall": float(np.mean(rec)) if len(rec) else 0.0,
        "macro_f1": float(np.mean(f1)) if len(f1) else 0.0,
    }
    return rows, macro


def confusion_counts(y_true: list[str], y_pred: list[str], labels: list[str]) -> np.ndarray:
    return confusion_matrix(y_true, y_pred, labels=labels)


def pca_cumulative_variance_ratio(model: Any) -> float | None:
    if not hasattr(model, "cumulative_explained_variance_ratio"):
        return None
    arr = getattr(model, "cumulative_explained_variance_ratio")
    if arr is None or len(arr) == 0:
        return None
    return float(arr[-1])


def improvement_percent(acc_new: float, acc_base: float) -> float | None:
    if acc_base <= 0:
        return None
    return (acc_new - acc_base) / acc_base * 100.0


def neighbor_rank_accuracy_stats(
    y_true: list[str],
    rank1_labels: list[str],
    rank2_labels: list[str],
) -> dict[str, float | int]:
    """第 1 / 第 2 近训练样本身份与真值一致的准确率与计数（与页面 Top-2 几何定义一致）。"""
    n = len(y_true)
    if n == 0:
        return {
            "accuracy_neighbor_rank1": 0.0,
            "accuracy_neighbor_rank2": 0.0,
            "accuracy_neighbor_top2_hit": 0.0,
            "accuracy_neighbor_both": 0.0,
            "correct_neighbor_rank1": 0,
            "correct_neighbor_rank2": 0,
            "correct_neighbor_top2_hit": 0,
            "correct_neighbor_both": 0,
        }
    c1 = sum(1 for a, b in zip(y_true, rank1_labels) if a == b)
    c2 = sum(1 for a, b in zip(y_true, rank2_labels) if a == b)
    ch = sum(1 for a, b1, b2 in zip(y_true, rank1_labels, rank2_labels) if a == b1 or a == b2)
    cb = sum(1 for a, b1, b2 in zip(y_true, rank1_labels, rank2_labels) if a == b1 and a == b2)
    return {
        "accuracy_neighbor_rank1": float(c1 / n),
        "accuracy_neighbor_rank2": float(c2 / n),
        "accuracy_neighbor_top2_hit": float(ch / n),
        "accuracy_neighbor_both": float(cb / n),
        "correct_neighbor_rank1": int(c1),
        "correct_neighbor_rank2": int(c2),
        "correct_neighbor_top2_hit": int(ch),
        "correct_neighbor_both": int(cb),
    }
