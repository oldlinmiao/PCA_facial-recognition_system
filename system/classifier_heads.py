from __future__ import annotations

from typing import Any

import numpy as np

from KPCA import KpcaModel
from PCA import PcaModel


def topk_by_euclidean(
    train_vectors_by_row: np.ndarray,
    query_vector: np.ndarray,
    train_labels: list[str],
    *,
    topk: int = 2,
) -> list[dict[str, Any]]:
    """欧氏距离分类器：返回距离最近的 Top-k 训练样本。"""
    q = np.asarray(query_vector, dtype=np.float64).reshape(1, -1)
    x = np.asarray(train_vectors_by_row, dtype=np.float64)
    dists = np.linalg.norm(x - q, axis=1)
    order = np.argsort(dists)[: max(int(topk), 1)]
    out: list[dict[str, Any]] = []
    for idx in order:
        out.append(
            {
                "label": train_labels[int(idx)],
                "index": int(idx),
                "metric_value": float(dists[int(idx)]),
                "metric_kind": "distance",
            }
        )
    return out


def topk_by_svm_scores(
    model: PcaModel | KpcaModel,
    train_labels: list[str],
    q_proj: np.ndarray,
    svm_clf: Any,
    *,
    topk: int = 2,
) -> list[dict[str, Any]]:
    """SVM 分类器：按 decision_function 分数排序并返回 Top-k 类。"""
    from SVM import decision_scores_one_sample

    scores = decision_scores_one_sample(svm_clf, q_proj)
    order = np.argsort(scores)[::-1][: max(int(topk), 1)]
    out: list[dict[str, Any]] = []
    for cls_idx in order:
        label = str(svm_clf.classes_[int(cls_idx)])
        best_i = _best_train_index_for_label(model, train_labels, label, q_proj)
        out.append(
            {
                "label": label,
                "index": int(best_i),
                "metric_value": float(scores[int(cls_idx)]),
                "metric_kind": "score",
            }
        )
    return out


def _best_train_index_for_label(
    model: PcaModel | KpcaModel,
    train_labels: list[str],
    label: str,
    q_proj: np.ndarray,
) -> int:
    """在训练集中找到与 q_proj 欧氏距离最小且标签匹配的样本下标。"""
    diffs = model.train_projections - q_proj
    dists = np.linalg.norm(diffs, axis=0)
    best_i = 0
    best_d = float("inf")
    for i, y in enumerate(train_labels):
        if y == label and dists[i] < best_d:
            best_d = float(dists[i])
            best_i = int(i)
    return best_i

