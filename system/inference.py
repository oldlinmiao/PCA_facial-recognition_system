from __future__ import annotations

from typing import Dict, List, Tuple, Union

import numpy as np

import KPCA_v2 as _kpca_v2
from KPCA import KpcaModel, project_kpca
from PCA import PcaModel


def _get_kpca_v2_module():
    """KPCA 增强版实现见 KPCA_v2.py（勿用 importlib 加载 KPCA2.0.py，以免 sys.modules 缓存残缺模块）。"""
    return _kpca_v2


# 投影
def project_image(model: PcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    x = preprocessed_image.reshape(-1, 1)
    centered = x - model.mean_face
    return model.eigenfaces.T @ centered  # (k,1)


def project_face(
    model: Union[PcaModel, KpcaModel], preprocessed_image: np.ndarray, *, dim_red: str
) -> np.ndarray:
    """线性 PCA、KPCA 或 KPCA2.0 投影到 (k,1)。"""
    if dim_red == "KPCA2.0":
        return _get_kpca_v2_module().project_kpca(model, preprocessed_image)
    if dim_red == "KPCA":
        return project_kpca(model, preprocessed_image)
    return project_image(model, preprocessed_image)  # type: ignore[arg-type]


# 匹配
def match_face_identity(
    model: Union[PcaModel, KpcaModel],
    preprocessed_image: np.ndarray,
    *,
    dim_red: str = "PCA",
) -> Tuple[str, float]:
    """
    在 PCA / KPCA / KPCA2.0 投影空间中的最近邻（训练样本级）。
    返回：（predicted_label，min_distance）
    """
    q = project_face(model, preprocessed_image, dim_red=dim_red)
    diffs = model.train_projections - q  # (k,n)
    dists = np.linalg.norm(diffs, axis=0)  # (n,)
    idx = int(np.argmin(dists))
    return model.train_labels[idx], float(dists[idx])


def best_train_index_for_label(
    model: Union[PcaModel, KpcaModel], train_labels: List[str], label: str, q_proj: np.ndarray
) -> int:
    """在训练集中找到与 q_proj 欧氏距离最小的、标签为 label 的样本下标。"""
    diffs = model.train_projections - q_proj
    dists = np.linalg.norm(diffs, axis=0)
    best_i = 0
    best_d = float("inf")
    for i, y in enumerate(train_labels):
        if y == label and dists[i] < best_d:
            best_d = dists[i]
            best_i = i
    return best_i


# 评估
def evaluate_predictions(
    y_true: List[str], y_pred: List[str]
) -> Dict[str, float]:
    total = len(y_true)
    if total == 0:
        return {"total": 0, "correct": 0, "accuracy": 0.0}
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    return {"total": total, "correct": correct, "accuracy": correct / total}
