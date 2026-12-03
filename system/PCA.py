from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import List, Optional, TextIO

import numpy as np


@dataclass
class PcaModel:
    mean_face: np.ndarray
    eigenfaces: np.ndarray
    train_projections: np.ndarray
    train_labels: List[str]
    image_shape: tuple[int, int]
    eigenvalues: np.ndarray
    explained_variance_ratio: np.ndarray
    cumulative_explained_variance_ratio: np.ndarray
    n_components: int


def _pca_fit_eigh(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, tuple[int, int]]:
    """返回 mean, x_std, eigvals(全序), eigvecs_small(全列), explained_ratio, cumulative_ratio, image_shape。"""
    if len(preprocessed_train_images) == 0:
        raise ValueError("训练图像为空。")
    if len(preprocessed_train_images) != len(train_labels):
        raise ValueError("训练图像/标签长度不匹配。")
    image_shape = preprocessed_train_images[0].shape
    x = np.asarray([img.reshape(-1) for img in preprocessed_train_images], dtype=np.float64)
    n = x.shape[0]
    mean = x.sum(axis=0) / n
    a_centered = x - mean
    # 变量口径统一：
    # C = (1/n) * A A^T（样本空间小矩阵，n×n，实际分解此矩阵）
    # L = (1/n) * A^T A（特征空间协方差，d×d，论文/说明中用于对应）
    c_small = (a_centered @ a_centered.T) / n
    _l_large = (a_centered.T @ a_centered) / n
    eigvals, eigvecs_small = np.linalg.eigh(c_small)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs_small = eigvecs_small[:, order]
    eigvals = np.maximum(eigvals, 0.0)
    total = float(np.sum(eigvals))
    if total <= 0:
        raise ValueError("PCA 特征值总和为 0，无法训练。")
    explained_ratio = eigvals / total
    cumulative_ratio = np.cumsum(explained_ratio)
    return mean, a_centered, eigvals, eigvecs_small, explained_ratio, cumulative_ratio, image_shape


def extract_pca_features_full(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    *,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> PcaModel:
    """
    拟合 PCA 并保留**全部**非零主成分（最多 n−1 个），供按 k 或方差阈值切片复用，避免每次改 k 重复特征分解。
    """
    mean, a_centered, eigvals, eigvecs_small, explained_ratio, cumulative_ratio, image_shape = _pca_fit_eigh(
        preprocessed_train_images, train_labels
    )
    n_samples = a_centered.shape[0]
    k_eff = max(1, n_samples - 1)
    _out = log_stream if log_stream is not None else sys.stdout
    if verbose:
        print("【PCA-full】已拟合全部分量，用于后续按 k / 方差截取。", file=_out)
        print(f"【PCA-full】n={n_samples}，保留主成分数={k_eff}。", file=_out)

    eigvecs_small = eigvecs_small[:, :k_eff]
    eigfaces = a_centered.T @ eigvecs_small
    norms = np.linalg.norm(eigfaces, axis=0, keepdims=True)
    eigfaces = eigfaces / (norms + 1e-12)
    mean_face = mean.reshape(-1, 1)
    train_projections = eigfaces.T @ a_centered.T
    return PcaModel(
        mean_face=mean_face,
        eigenfaces=eigfaces,
        train_projections=train_projections,
        train_labels=train_labels,
        image_shape=image_shape,
        eigenvalues=eigvals[:k_eff],
        explained_variance_ratio=explained_ratio[:k_eff],
        cumulative_explained_variance_ratio=cumulative_ratio[:k_eff],
        n_components=k_eff,
    )


def pca_select_components(
    model: PcaModel,
    *,
    k: Optional[int] = None,
    variance_threshold: Optional[float] = None,
) -> PcaModel:
    """
    从 `extract_pca_features_full` 得到的模型中截取前 k 个主成分，或按累计方差阈值取最少数个。
    二者择一：variance_threshold 优先于 k。
    """
    k_max = model.n_components
    if variance_threshold is not None:
        if not (0 < variance_threshold <= 1):
            raise ValueError("variance_threshold 必须在 (0,1] 区间内。")
        cr = model.cumulative_explained_variance_ratio
        k_by_var = int(np.searchsorted(cr, variance_threshold, side="left") + 1)
        k_eff = max(1, min(k_by_var, k_max))
    elif k is not None:
        k_eff = max(1, min(int(k), k_max))
    else:
        raise ValueError("须指定 k 或 variance_threshold。")
    return PcaModel(
        mean_face=model.mean_face,
        eigenfaces=model.eigenfaces[:, :k_eff],
        train_projections=model.train_projections[:k_eff, :],
        train_labels=model.train_labels,
        image_shape=model.image_shape,
        eigenvalues=model.eigenvalues[:k_eff],
        explained_variance_ratio=model.explained_variance_ratio[:k_eff],
        cumulative_explained_variance_ratio=model.cumulative_explained_variance_ratio[:k_eff],
        n_components=k_eff,
    )


def extract_pca_features(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    k: int = 40,
    variance_threshold: Optional[float] = None,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> PcaModel:
    """
    从预处理图像中训练 PCA（特征脸）。内部先做一次完整特征分解，再按 k 或方差截取（与网页分层缓存一致）。
    """
    full = extract_pca_features_full(
        preprocessed_train_images, train_labels, verbose=verbose, log_stream=log_stream
    )
    n_samples = len(preprocessed_train_images)
    k_cap = max(1, min(k, n_samples - 1))
    _out = log_stream if log_stream is not None else sys.stdout

    if variance_threshold is not None:
        out = pca_select_components(full, variance_threshold=variance_threshold)
        if verbose:
            ke = out.n_components
            cr = out.cumulative_explained_variance_ratio[-1]
            print(
                f"【PCA-步骤5】方差阈值={variance_threshold}，k生效={ke}，累计解释方差={cr:.4f}",
                file=_out,
            )
        return out

    out = pca_select_components(full, k=k_cap)
    if verbose:
        ke = out.n_components
        cr = out.cumulative_explained_variance_ratio[ke - 1]
        print(
            f"【PCA-步骤5】k请求={k}，k生效={ke}，累计解释方差={cr:.4f}",
            file=_out,
        )
        print(
            f"【PCA-步骤6/7】特征脸维度={out.eigenfaces.shape}，投影维度={out.train_projections.shape}",
            file=_out,
        )
    return out
