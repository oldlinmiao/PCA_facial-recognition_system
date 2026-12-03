from __future__ import annotations

import sys
import warnings
from dataclasses import dataclass
from typing import Callable, List, Optional, TextIO, Tuple

import numpy as np

KpcaProgressCallback = Callable[[float, str], None]


# =========================
# 数据结构：保存训练结果
# =========================
@dataclass
class KpcaModel:
    # 训练样本在KPCA空间的坐标，形状 (k, n)
    train_projections: np.ndarray
    # 训练标签
    train_labels: List[str]
    # 原图尺寸（用于推理时校验）
    image_shape: Tuple[int, int]
    # 保留主成分个数
    n_components: int

    # 核参数
    kernel: str
    gamma: float
    degree: int
    coef0: float

    # 训练时保存内容（供新样本投影）
    x_train: np.ndarray          # (n, d)
    k_train: np.ndarray          # 未中心化核矩阵 K, (n, n)
    k_row_mean: np.ndarray       # K 每行均值, (n,)
    k_all_mean: float            # K 全局均值, scalar

    # 特征分解结果
    eigenvalues_: np.ndarray     # (k,)
    alphas_: np.ndarray          # 归一化特征向量系数, (n, k)


# =========================
# STEP 1: 核函数定义
# =========================
def _kernel(
    x: np.ndarray,
    y: np.ndarray,
    *,
    kernel: str = "rbf",
    gamma: float = 1e-3,
    degree: int = 3,
    coef0: float = 1.0,
) -> float:
    if kernel == "rbf":
        # K(x,y)=exp(-gamma*||x-y||^2)
        return float(np.exp(-gamma * np.sum((x - y) ** 2)))
    if kernel == "poly":
        # K(x,y)=(gamma*x^T*y+coef0)^degree
        return float((gamma * np.dot(x, y) + coef0) ** degree)
    if kernel == "sigmoid":
        # K(x,y)=tanh(gamma*x^T*y+coef0)
        return float(np.tanh(gamma * np.dot(x, y) + coef0))
    raise ValueError(f"未知核函数: {kernel}")


# =========================
# STEP 2: 构造训练核矩阵 K
# =========================
def _build_kernel_matrix(
    x_train: np.ndarray,
    *,
    kernel: str,
    gamma: float,
    degree: int,
    coef0: float,
    progress_callback: KpcaProgressCallback | None = None,
) -> np.ndarray:
    n = x_train.shape[0]
    k_mat = np.zeros((n, n), dtype=np.float64)
    if progress_callback is not None:
        progress_callback(0.0, f"训练图已处理：0/{n}（核矩阵行）")
    # 分块向量化构造核矩阵：与逐元素双循环数学等价，但大幅减少 Python 循环开销。
    block = 64
    norms_all = np.sum(x_train * x_train, axis=1)
    for i0 in range(0, n, block):
        i1 = min(i0 + block, n)
        xb = x_train[i0:i1]  # (b, d)
        gram = xb @ x_train.T  # (b, n)
        if kernel == "rbf":
            sq = norms_all[i0:i1, None] + norms_all[None, :] - 2.0 * gram
            np.maximum(sq, 0.0, out=sq)
            k_mat[i0:i1, :] = np.exp(-gamma * sq)
        elif kernel == "poly":
            k_mat[i0:i1, :] = (gamma * gram + coef0) ** degree
        elif kernel == "sigmoid":
            k_mat[i0:i1, :] = np.tanh(gamma * gram + coef0)
        else:
            raise ValueError(f"未知核函数: {kernel}")

        if progress_callback is not None:
            frac = i1 / max(n, 1)
            progress_callback(frac, f"训练图已处理：{i1}/{n}（核矩阵行）")
    return k_mat


# =========================
# STEP 3: 中心化核矩阵 K~
# K~ = K - 1_n K - K 1_n + 1_n K 1_n
# =========================
def _center_kernel_train(k_mat: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float]:
    # 每行均值: (n,)
    k_row_mean = np.mean(k_mat, axis=1)
    # 全局均值: scalar
    k_all_mean = float(np.mean(k_mat))

    # Kc[i,j] = K[i,j] - row_mean[i] - col_mean[j] + all_mean
    # 对称 K 中 row_mean == col_mean
    k_centered = k_mat - k_row_mean[:, None] - k_row_mean[None, :] + k_all_mean
    return k_centered, k_row_mean, k_all_mean


# =========================
# STEP 4: 对称矩阵特征分解，取前 k 个（训练路径传入 (1/n)K~）
# =========================
def _eigen_decompose_topk(sym_matrix: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
    # 数值安全检查：避免 LAPACK 遇到 NaN/Inf 时行为异常或死锁
    if not np.isfinite(sym_matrix).all():
        raise ValueError(
            "中心化核矩阵包含 NaN 或 Inf，无法完成特征分解。请检查输入数据或 gamma 参数。"
        )

    # eigh 适用于对称矩阵
    # Windows/OpenBLAS 多线程死锁规避：强制单线程执行
    try:
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1, user_api="blas"):
            vals, vecs = np.linalg.eigh(sym_matrix)  # vals 升序
    except ImportError:
        vals, vecs = np.linalg.eigh(sym_matrix)
    order = np.argsort(vals)[::-1]           # 改成降序
    vals = vals[order]
    vecs = vecs[:, order]

    # 过滤掉非正特征值（数值误差可能导致接近0或负）
    # 用相对阈值：最大特征值的 1e-12 倍，且不低于绝对下限 1e-15
    eps = max(1e-15, float(np.max(vals)) * 1e-12)
    keep = vals > eps
    vals = vals[keep]
    vecs = vecs[:, keep]
    if vals.size == 0:
        raise ValueError("中心化核矩阵没有正特征值，无法完成KPCA。")

    k_eff = max(1, min(int(k), vals.size))
    vals = vals[:k_eff]       # (k,)
    vecs = vecs[:, :k_eff]    # (n,k)
    return vals, vecs


# =========================
# STEP 5: 归一化特征向量系数 alpha
# 对 (1/n)K~ 的特征值 λ_m：在调用处使用 u_m/sqrt(λ_m)/sqrt(n)
# =========================
def _normalize_alphas(eigenvalues: np.ndarray, eigenvectors: np.ndarray) -> np.ndarray:
    return eigenvectors / np.sqrt(eigenvalues)[None, :]


# =========================
# STEP 6: 计算训练样本投影
# Z_train = alpha^T * K_centered
# 输出形状 (k, n)
# =========================
def _project_train(alphas: np.ndarray, k_centered: np.ndarray) -> np.ndarray:
    return alphas.T @ k_centered


# =========================
# 外部接口：训练 full 版本
# =========================
def extract_kpca_features_full(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    degree: int = 3,
    coef0: float = 1.0,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
    progress_callback: KpcaProgressCallback | None = None,
) -> KpcaModel:
    # STEP 0: 基本检查
    if len(preprocessed_train_images) == 0:
        raise ValueError("训练图像为空。")
    if len(preprocessed_train_images) != len(train_labels):
        raise ValueError("训练图像与标签数量不一致。")

    _out = log_stream if log_stream is not None else sys.stdout

    image_shape = preprocessed_train_images[0].shape
    x_train = np.asarray([img.reshape(-1) for img in preprocessed_train_images], dtype=np.float64)
    n, d = x_train.shape
    if progress_callback is not None:
        progress_callback(0.02, f"KPCA 初始化：n={n}, d={d}")

    # gamma：若未指定，按训练数据平均方差做尺度归一化
    # 使 RBF 指数项 gamma * ||x-y||^2 的期望量级接近 O(1)
    if gamma is None:
        pixel_var = float(np.mean(np.var(x_train, axis=0)))
        gamma_eff = 1.0 / (d * pixel_var) if pixel_var > 0 else 1.0 / d
    else:
        gamma_eff = float(gamma)
    k_eff = max(1, n - 1)

    if verbose:
        print(
            f"【KPCA-full】n={n}, d={d}, kernel={kernel}, gamma={gamma_eff:.6g}, k_full={k_eff}",
            file=_out,
        )

    # STEP 2: 构造核矩阵 K
    if progress_callback is not None:
        progress_callback(0.05, "开始构造 KPCA 核矩阵…")

    def _kernel_progress(local_frac: float, message: str) -> None:
        if progress_callback is not None:
            progress_callback(0.05 + 0.70 * min(max(local_frac, 0.0), 1.0), message)

    k_mat = _build_kernel_matrix(
        x_train,
        kernel=kernel,
        gamma=gamma_eff,
        degree=degree,
        coef0=coef0,
        progress_callback=_kernel_progress,
    )

    # STEP 3: 中心化 K -> K~
    if progress_callback is not None:
        progress_callback(0.78, "KPCA 核矩阵中心化…")
    k_centered, k_row_mean, k_all_mean = _center_kernel_train(k_mat)

    # STEP 4: 对 (1/n)K~ 做特征分解（与常见写法 K~α=nλα 等价），取前 k_eff
    if progress_callback is not None:
        progress_callback(0.86, "KPCA 特征分解中…")
    eigenvalues, eigenvectors = _eigen_decompose_topk(k_centered / n, k_eff)

    # STEP 5: 得到 alpha（除以 sqrt(n) 使 alphas^T @ K~ 与「直接对 K~ 分解」时一致）
    if progress_callback is not None:
        progress_callback(0.93, "KPCA 归一化主成分…")
    alphas = _normalize_alphas(eigenvalues, eigenvectors) / np.sqrt(n)

    # STEP 6: 训练投影
    if progress_callback is not None:
        progress_callback(0.97, "KPCA 生成训练投影…")
    train_proj = _project_train(alphas, k_centered)  # (k,n)
    if progress_callback is not None:
        progress_callback(1.0, "KPCA full 模型构建完成")

    return KpcaModel(
        train_projections=train_proj,
        train_labels=list(train_labels),
        image_shape=image_shape,
        n_components=train_proj.shape[0],
        kernel=kernel,
        gamma=gamma_eff,
        degree=degree,
        coef0=coef0,
        x_train=x_train,
        k_train=k_mat,
        k_row_mean=k_row_mean,
        k_all_mean=k_all_mean,
        eigenvalues_=eigenvalues,
        alphas_=alphas,
    )


# =========================
# 外部接口：从 full 模型截取前 k 维
# =========================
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
        degree=model.degree,
        coef0=model.coef0,
        x_train=model.x_train,
        k_train=model.k_train,
        k_row_mean=model.k_row_mean,
        k_all_mean=model.k_all_mean,
        eigenvalues_=model.eigenvalues_[:k_eff],
        alphas_=model.alphas_[:, :k_eff],
    )


# =========================
# 外部接口：训练（按指定 k）
# =========================
def extract_kpca_features(
    preprocessed_train_images: List[np.ndarray],
    train_labels: List[str],
    k: int = 40,
    *,
    kernel: str = "rbf",
    gamma: Optional[float] = None,
    degree: int = 3,
    coef0: float = 1.0,
    verbose: bool = False,
    log_stream: Optional[TextIO] = None,
) -> KpcaModel:
    full = extract_kpca_features_full(
        preprocessed_train_images,
        train_labels,
        kernel=kernel,
        gamma=gamma,
        degree=degree,
        coef0=coef0,
        verbose=verbose,
        log_stream=log_stream,
    )
    n_samples = len(preprocessed_train_images)
    k_cap = max(1, min(int(k), n_samples - 1))
    if int(k) > (n_samples - 1):
        warnings.warn(
            f"[KPCA WARNING] k={k} 超过上限 n_samples-1={n_samples - 1}，已截断为 {k_cap}。",
            UserWarning,
            stacklevel=2,
        )
    out = kpca_select_components(full, k_cap)
    if verbose:
        _out = log_stream if log_stream is not None else sys.stdout
        print(
            f"【KPCA】k={out.n_components}, train_projections.shape={out.train_projections.shape}",
            file=_out,
        )
    return out


# =========================
# STEP 8: 新样本投影
# 先算 k(x)=[K(x1,x),...,K(xn,x)]^T
# 再中心化:
# k~(x)=k(x)-row_mean(K)-mean(k(x))+mean(K)
# 最后 z(x)=alpha^T * k~(x)
# =========================
def project_kpca(model: KpcaModel, preprocessed_image: np.ndarray) -> np.ndarray:
    if preprocessed_image.shape != model.image_shape:
        raise ValueError(
            f"输入图像形状 {preprocessed_image.shape} 与训练时 {model.image_shape} 不一致。"
        )

    x = preprocessed_image.reshape(-1).astype(np.float64)
    x_train = model.x_train  # (n, d)

    # 向量化计算未中心化 k(x)，避免 Python 逐元素循环
    if model.kernel == "rbf":
        x_norm_sq = float(np.sum(x * x))
        y_norm_sq = np.sum(x_train * x_train, axis=1)  # (n,)
        dot = x_train @ x  # (n,)
        sq_dists = x_norm_sq + y_norm_sq - 2.0 * dot
        np.maximum(sq_dists, 0.0, out=sq_dists)
        k_vec = np.exp(-model.gamma * sq_dists)
    elif model.kernel == "poly":
        dot = x_train @ x  # (n,)
        k_vec = (model.gamma * dot + model.coef0) ** model.degree
    elif model.kernel == "sigmoid":
        dot = x_train @ x  # (n,)
        k_vec = np.tanh(model.gamma * dot + model.coef0)
    else:
        raise ValueError(f"未知核函数: {model.kernel}")

    # 中心化测试核向量
    k_vec_mean = float(np.mean(k_vec))
    k_vec_centered = k_vec - model.k_row_mean - k_vec_mean + model.k_all_mean

    # 投影 z(x) = alpha^T k~(x)
    z = model.alphas_.T @ k_vec_centered  # (k,)
    return z.reshape(-1, 1).astype(np.float64)


__all__ = [
    "KpcaModel",
    "extract_kpca_features_full",
    "extract_kpca_features",
    "kpca_select_components",
    "project_kpca",
]
