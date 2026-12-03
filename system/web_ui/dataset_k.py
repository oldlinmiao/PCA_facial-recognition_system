from __future__ import annotations

"""数据集复杂度 α、冻结基准 k 与推荐维数公式（与 product-requirements §9.5 对齐）。"""

# 数据集名与 unified_face_data.DATASET_OPTIONS 一致
DATASET_ALPHA: dict[str, float] = {
    "ORL": 1.0,
    "Yale": 1.2,
    "Yale B": 1.5,
    "AR": 2.0,
}

# 论文/答辩对齐用冻结基准 k（PCA baseline 主维数）
K_BASELINE_FROZEN: dict[str, int] = {
    "ORL": 50,
    "Yale": 50,
    "Yale B": 100,
    "AR": 100,
}

BETA_MIN = 0.8
BETA_MAX = 1.2
K_CAP = 200


def alpha_for_dataset(dataset: str) -> float:
    if dataset not in DATASET_ALPHA:
        raise KeyError(f"未知数据集: {dataset}")
    return DATASET_ALPHA[dataset]


def k_baseline_frozen(dataset: str) -> int:
    if dataset not in K_BASELINE_FROZEN:
        raise KeyError(f"未知数据集: {dataset}")
    return int(K_BASELINE_FROZEN[dataset])


def suggested_k(n_train: int, n_classes: int, dataset: str, beta: float = 1.0) -> int:
    """
    k = min(round((N_total/P) * alpha * beta), 200)
    N_total 为训练集总张数，P 为类别数。
    """
    beta = float(min(max(beta, BETA_MIN), BETA_MAX))
    if n_classes <= 0:
        raise ValueError("n_classes 必须为正。")
    avg = float(n_train) / float(n_classes)
    alpha = alpha_for_dataset(dataset)
    k = int(round(avg * alpha * beta))
    return max(1, min(k, K_CAP))


def format_k_formula_hint(n_train: int, n_classes: int, dataset: str, beta: float) -> str:
    avg = n_train / max(n_classes, 1)
    k_sug = suggested_k(n_train, n_classes, dataset, beta)
    kb = k_baseline_frozen(dataset)
    return (
        f"人均训练样本≈{avg:.2f}，α={alpha_for_dataset(dataset)}，β={beta:.2f} → "
        f"公式推荐 k≈{k_sug}；**冻结基准 k={kb}**（提升幅度参照 PCA+欧氏 NN，k 取冻结值）。"
    )
