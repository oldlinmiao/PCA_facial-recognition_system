"""
核主成分分析（Kernel PCA, KPCA）。

流程与常见教程（如 Schölkopf et al., Kernel PCA, ICANN 1997）及
《Tutorial on PCA and approximate PCA and approximate kernel PCA》中 KPCA 部分一致：

1. 给定训练样本 x_1,…,x_n，选定核函数 K(·,·)（默认 RBF），构造 Gram 矩阵
   K_ij = K(x_i, x_j)，形状 (n, n)。
2. 在特征空间中对核矩阵中心化：K̃ = H K H，其中 H = I - (1/n) 11^T（实现上与
   sklearn.preprocessing.KernelCenterer 等价）。
3. 对 K̃ 做特征分解，取前 k 个最大特征值对应特征向量（对偶系数 α）。
4. 训练样本在核主成分上的坐标由 K̃ 与特征向量给出；新样本 x 通过
   k_i = K(x_i, x) 与同一中心化规则得到 K̃_test，再投影到各主成分。

实现上采用 sklearn.decomposition.KernelPCA，与上述数学步骤一致，数值稳定。
测试/识别阶段在 k 维核投影空间中使用与线性 PCA 相同的欧氏最近邻或（在投影上）
线性 SVM。
"""
from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import List, Optional, TextIO, Tuple

import numpy as np
from sklearn.decomposition import KernelPCA

# 与 PCA.py 中 PcaModel 对齐的字段语义，便于同一套 inference / SVM 接口


@dataclass
class KpcaModel:
    """KPCA 模型：train_projections 形状 (k, n)，列与训练样本顺序一致。"""

    train_projections: np.ndarray
    train_labels: List[str]
    image_shape: Tuple[int, int]
    n_components: int
    kernel: str
    gamma: float
    kpca: KernelPCA
    eigenvalues_: np.ndarray


def extract_kpca_features_full(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    """
    拟合 KPCA 并保留最多 n−1 个核主成分，供按 k 切片复用（避免每次改 k 重建核矩阵与 fit）。
    """
    if len(preprocessed_train_images) == 0:
        raise ValueError("训练图像为空。")
    if len(preprocessed_train_images) != len(train_labels):
        raise ValueError("训练图像/标签长度不匹配。")

    # 把图像变成样本矩阵 X
    image_shape = preprocessed_train_images[0].shape
    x = np.asarray([img.reshape(-1) for img in preprocessed_train_images], dtype=np.float64)
    n_samples = x.shape[0]
    k_eff = max(1, n_samples - 1)

    _out = log_stream if log_stream is not None else sys.stdout
    if verbose:
        print(
            f"【KPCA-full】样本矩阵 X 形状=({n_samples}, {x.shape[1]})，核={kernel}，保留分量={k_eff}。",
            file=_out,
        )

    # 构造 KPCA 求解器（核函数参数在这里）
    kpca = KernelPCA(
        n_components=k_eff,
        kernel=kernel,
        gamma=gamma,
        fit_inverse_transform=False,
    )

    # 拟合并得到核主成分坐标
    x_transformed = kpca.fit_transform(x)
    train_projections = x_transformed.T
    ev = np.asarray(kpca.eigenvalues_, dtype=np.float64)

    # 封装模型对象返回
    return KpcaModel(
        train_projections=train_projections,
        train_labels=train_labels,
        image_shape=image_shape,
        n_components=k_eff,
        kernel=kernel,
        gamma=float(kpca.gamma_),
        kpca=kpca,
        eigenvalues_=ev,
    )


def kpca_select_components(model: KpcaModel, k: int) -> KpcaModel:
    """从完整 KPCA 模型中只取前 k 维（与同一 sklearn KernelPCA 变换后截断一致）。"""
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
    )


def extract_kpca_features(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    k: int = 40,
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    """
    在预处理后的训练图像上拟合 KPCA，得到训练集在核主成分上的投影。

    参数与 PCA.extract_pca_features 对齐：k 为主成分个数上限（实际不超过 n-1）。
    内部先 `extract_kpca_features_full` 再截取，便于与网页缓存策略一致。
    """
    full = extract_kpca_features_full(
        preprocessed_train_images,
        train_labels,
        kernel=kernel,
        gamma=gamma,
        verbose=verbose,
        log_stream=log_stream,
    )
    n_samples = len(preprocessed_train_images)
    k_cap = max(1, min(k, n_samples - 1))
    out = kpca_select_components(full, k_cap)
    _out = log_stream if log_stream is not None else sys.stdout
    if verbose:
        ev = out.eigenvalues_
        print(
            f"【KPCA-步骤3】已取前 {out.n_components} 个核主成分；"
            f"最大特征值={ev[0]:.6f}（中心化核矩阵）。",
            file=_out,
        )
        print(f"【KPCA-步骤4】训练投影形状={out.train_projections.shape}。", file=_out)
    return out


def project_kpca(model: KpcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    """将单张预处理图像投影到已拟合的核主成分空间，返回 (k_active, 1)。
       新样本投影到核主成分空间"""
    flat = preprocessed_image.reshape(1, -1)
    coords = model.kpca.transform(flat)
    k = model.n_components
    coords = coords[:, :k]
    return coords.T.astype(np.float64)
