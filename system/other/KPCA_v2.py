"""
KPCA 增强版（网页「KPCA2.0」）：保留 full/select 接口，并补充：
- normalize（minmax/standard/none）
- sklearn 旧版本属性兼容
- 投影白化与输入尺寸校验
"""
from __future__ import annotations

import sys
import warnings
from dataclasses import dataclass, field
from typing import List, Optional, TextIO, Tuple

import numpy as np
from sklearn.decomposition import KernelPCA
from sklearn.preprocessing import StandardScaler


def _get_eigenvalues(kpca: KernelPCA) -> np.ndarray:
    for attr in ("eigenvalues_", "lambdas_"):
        val = getattr(kpca, attr, None)
        if val is not None:
            return np.asarray(val, dtype=np.float64)
    raise AttributeError("无法从 KernelPCA 对象中读取特征值。")


def _get_gamma(kpca: KernelPCA, fallback: float) -> float:
    val = getattr(kpca, "gamma_", None)
    if val is not None:
        return float(val)
    raw = getattr(kpca, "gamma", None)
    return float(raw) if raw is not None else fallback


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
    whiten_scale_: np.ndarray = field(default_factory=lambda: np.array([]))
    normalize: str = "none"  # 'none' | 'minmax' | 'standard'
    scaler_: Optional[StandardScaler] = None


def _apply_normalize(
    x: np.ndarray,
    normalize: str,
    scaler: Optional[StandardScaler] = None,
    *,
    fit: bool = False,
) -> tuple[np.ndarray, Optional[StandardScaler]]:
    if normalize == "minmax":
        return x / 255.0, scaler
    if normalize == "standard":
        if fit:
            s = StandardScaler()
            return s.fit_transform(x), s
        if scaler is None:
            raise ValueError("standard 归一化缺少已拟合 scaler。")
        return scaler.transform(x), scaler
    return x, scaler


def extract_kpca_features_full(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    whiten: bool = False,
    normalize: str = "minmax",
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    if len(preprocessed_train_images) == 0:
        raise ValueError("训练图像为空。")
    if len(preprocessed_train_images) != len(train_labels):
        raise ValueError("训练图像/标签长度不匹配。")
    if normalize not in ("none", "minmax", "standard"):
        raise ValueError("normalize 仅支持 'none'/'minmax'/'standard'。")

    image_shape = preprocessed_train_images[0].shape
    x = np.asarray([img.reshape(-1) for img in preprocessed_train_images], dtype=np.float64)
    n_samples, n_features = x.shape
    k_eff = max(1, n_samples - 1)
    _out = log_stream if log_stream is not None else sys.stdout

    x, scaler_ = _apply_normalize(x, normalize, fit=True)

    if verbose:
        print(
            f"【KPCA2.0-full】n={n_samples}，分量={k_eff}，whiten={whiten}，normalize={normalize}。",
            file=_out,
        )

    kpca = KernelPCA(
        n_components=k_eff,
        kernel=kernel,
        gamma=gamma,
        fit_inverse_transform=False,
    )
    x_transformed = kpca.fit_transform(x)
    ev = _get_eigenvalues(kpca)
    gamma_actual = _get_gamma(kpca, fallback=1.0 / n_features)

    if whiten:
        whiten_scale = np.sqrt(np.maximum(ev, 0.0) + 1e-8)
        x_transformed = x_transformed / whiten_scale
    else:
        whiten_scale = np.ones(k_eff, dtype=np.float64)

    train_projections = x_transformed.T
    return KpcaModel(
        train_projections=train_projections,
        train_labels=list(train_labels),
        image_shape=image_shape,
        n_components=k_eff,
        kernel=kernel,
        gamma=gamma_actual,
        kpca=kpca,
        eigenvalues_=ev,
        whiten=whiten,
        whiten_scale_=whiten_scale,
        normalize=normalize,
        scaler_=scaler_,
    )


def kpca_select_components(model: KpcaModel, k: int) -> KpcaModel:
    k_max = model.train_projections.shape[0]
    k_eff = max(1, min(int(k), k_max))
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
        whiten_scale_=model.whiten_scale_[:k_eff],
        normalize=model.normalize,
        scaler_=model.scaler_,
    )


def extract_kpca_features(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    k: int = 40,
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    whiten: bool = False,
    normalize: str = "minmax",
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    full = extract_kpca_features_full(
        preprocessed_train_images,
        train_labels,
        kernel=kernel,
        gamma=gamma,
        whiten=whiten,
        normalize=normalize,
        verbose=verbose,
        log_stream=log_stream,
    )
    n_samples = len(preprocessed_train_images)
    k_cap = max(1, min(int(k), n_samples - 1))
    if k_cap < int(k):
        warnings.warn(
            f"[KPCA WARNING] k={k} 超过上限 n_samples-1={n_samples - 1}，已截断为 {k_cap}。",
            UserWarning,
            stacklevel=2,
        )
    return kpca_select_components(full, k_cap)


def project_kpca(model: KpcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    if preprocessed_image.shape != model.image_shape:
        raise ValueError(
            f"输入图像形状 {preprocessed_image.shape} 与训练时 {model.image_shape} 不一致。"
        )

    flat = preprocessed_image.reshape(1, -1).astype(np.float64)
    flat, _ = _apply_normalize(flat, model.normalize, scaler=model.scaler_, fit=False)

    coords = model.kpca.transform(flat).astype(np.float64)
    k = model.n_components
    coords = coords[:, :k]
    if model.whiten:
        coords = coords / model.whiten_scale_[:k].reshape(1, -1)
    return coords.T
