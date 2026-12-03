from __future__ import annotations

from typing import Any, Dict, List, Tuple, Union

import numpy as np

from classifier_heads import topk_by_euclidean, topk_by_svm_scores
from KPCA import KpcaModel, project_kpca
from PCA import PcaModel


# 投影
def project_image(model: PcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    x = preprocessed_image.reshape(-1, 1)
    centered = x - model.mean_face
    return model.eigenfaces.T @ centered  # (k,1)


def project_face(
    model: Union[PcaModel, KpcaModel], preprocessed_image: np.ndarray, *, dim_red: str
) -> np.ndarray:
    """线性 PCA 或手搓 KPCA 投影到 (k,1)。"""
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
    在 PCA / KPCA 投影空间中的最近邻（训练样本级）。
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


def top2_nearest_training_samples(
    *,
    model: PcaModel | KpcaModel | None,
    img_gray: np.ndarray,
    train_labels: list[str],
    classifier_mode: str,
    svm_clf: Any,
    cnn_bundle: dict[str, Any] | None,
    dim_red: str,
    cnn_input_hw: int | tuple[int, int] = 64,
) -> list[dict[str, Any]]:
    """
    统一的 Top-2 候选计算入口（与 Top-1 同文件维护）：
    - CNN：嵌入空间最近邻
    - PCA/KPCA + 欧氏最近邻：投影空间最近邻
    - PCA/KPCA + SVM：按决策函数分数 Top-2 类，再映射到该类最近训练样本
    """
    if dim_red == "CNN":
        from CNN import orl_cnn_query_embedding

        assert cnn_bundle is not None
        cnn = cnn_bundle["cnn"]
        train_embeddings: np.ndarray = cnn_bundle["train_embeddings"]
        if isinstance(cnn_input_hw, tuple):
            hw = int(cnn_input_hw[0])
        else:
            hw = int(cnn_input_hw)
        q_emb = orl_cnn_query_embedding(cnn, img_gray, input_hw=hw)
        return topk_by_euclidean(train_embeddings, q_emb, train_labels, topk=2)

    from preprocess import normalize_face_image

    assert model is not None
    pre = normalize_face_image(img_gray, size=(64, 64), equalize_hist=True)
    q_proj = project_face(model, pre, dim_red=dim_red)

    if classifier_mode == "SVM" and svm_clf is not None:
        return topk_by_svm_scores(model, train_labels, q_proj, svm_clf, topk=2)

    train_rows = np.asarray(model.train_projections.T, dtype=np.float64)
    return topk_by_euclidean(train_rows, q_proj.reshape(-1), train_labels, topk=2)


# 评估
def evaluate_predictions(
    y_true: List[str], y_pred: List[str]
) -> Dict[str, float]:
    total = len(y_true)
    if total == 0:
        return {"total": 0, "correct": 0, "accuracy": 0.0}
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    return {"total": total, "correct": correct, "accuracy": correct / total}
