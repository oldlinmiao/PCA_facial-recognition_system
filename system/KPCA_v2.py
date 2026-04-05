"""
KPCA 增强版（网页「KPCA2.0」）：在 sklearn KernelPCA 基础上可选投影白化（各维除以 sqrt(λ+ε)）。
与 KPCA.py 共用推理接口语义；提供 full / select 以配合网页按 k 切片而不重复 fit。
"""
from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import List, Optional, TextIO, Tuple

import numpy as np
from sklearn.decomposition import KernelPCA


@dataclass
class KpcaModel:
    train_projections: np.ndarray
    train_labels: List[str]
    image_shape: Tuple[int, int]
    n_components: int
    kernel: str
    gamma: float
    kpca: KernelPCA
    eigenvalues_: np.ndarray
    whiten: bool = False
    """为 True 时 train_projections 与 project 均按特征值做了尺度归一。"""
    _whiten_scale: Optional[np.ndarray] = None
    """长度与 KernelPCA 实际分量数一致；project 时取前 n_components 维。"""


def _apply_whiten(
    train_proj: np.ndarray,
    eigenvalues: np.ndarray,
    *,
    whiten: bool,
) -> tuple[np.ndarray, Optional[np.ndarray]]:
    """train_proj 形状 (k_max, n)；返回白化后的投影与 scale 向量 (k_max,)。"""
    if not whiten:
        return train_proj, None
    ev = np.maximum(np.asarray(eigenvalues, dtype=np.float64), 1e-12)
    scale = 1.0 / np.sqrt(ev)
    out = train_proj * scale.reshape(-1, 1)
    return out, scale


def extract_kpca_features_full(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    whiten: bool = False,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    if len(preprocessed_train_images) == 0:
        raise ValueError("训练图像为空。")
    if len(preprocessed_train_images) != len(train_labels):
        raise ValueError("训练图像/标签长度不匹配。")
    image_shape = preprocessed_train_images[0].shape
    x = np.asarray([img.reshape(-1) for img in preprocessed_train_images], dtype=np.float64)
    n_samples = x.shape[0]
    k_eff = max(1, n_samples - 1)
    _out = log_stream if log_stream is not None else sys.stdout
    if verbose:
        print(
            f"【KPCA2.0-full】n={n_samples}，分量={k_eff}，whiten={whiten}。",
            file=_out,
        )
    kpca = KernelPCA(
        n_components=k_eff,
        kernel=kernel,
        gamma=gamma,
        fit_inverse_transform=False,
    )
    x_transformed = kpca.fit_transform(x)
    train_projections = x_transformed.T
    ev = np.asarray(kpca.eigenvalues_, dtype=np.float64)
    train_projections, scale = _apply_whiten(train_projections, ev, whiten=whiten)
    return KpcaModel(
        train_projections=train_projections,
        train_labels=train_labels,
        image_shape=image_shape,
        n_components=k_eff,
        kernel=kernel,
        gamma=float(kpca.gamma_),
        kpca=kpca,
        eigenvalues_=ev,
        whiten=whiten,
        _whiten_scale=scale,
    )


def kpca_select_components(model: KpcaModel, k: int) -> KpcaModel:
    k_max = model.train_projections.shape[0]
    k_eff = max(1, min(int(k), k_max))
    scale = model._whiten_scale
    scale_s = scale[:k_eff] if scale is not None else None
    return KpcaModel(
        train_projections=model.train_projections[:k_eff, :],
        train_labels=model.train_labels,
        image_shape=model.image_shape,
        n_components=k_eff,
        kernel=model.kernel,
        gamma=model.gamma,
        kpca=model.kpca,
        eigenvalues_=model.eigenvalues_[:k_eff],
        whiten=model.whiten,
        _whiten_scale=scale_s,
    )


def extract_kpca_features(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    k: int = 40,
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    whiten: bool = False,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    full = extract_kpca_features_full(
        preprocessed_train_images,
        train_labels,
        kernel=kernel,
        gamma=gamma,
        whiten=whiten,
        verbose=verbose,
        log_stream=log_stream,
    )
    n_samples = len(preprocessed_train_images)
    k_cap = max(1, min(k, n_samples - 1))
    return kpca_select_components(full, k_cap)


def project_kpca(model: KpcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    flat = preprocessed_image.reshape(1, -1)
    coords = model.kpca.transform(flat).astype(np.float64)
    k = model.n_components
    coords = coords[:, :k]
    if model.whiten and model._whiten_scale is not None:
        coords = coords * model._whiten_scale[:k].reshape(1, -1)
    return coords.T
