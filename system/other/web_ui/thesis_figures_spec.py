"""毕业论文 12 张核心图表：文件名、数据集映射与模型规格（预计算脚本与对比页共用）。"""

from __future__ import annotations

from typing import Any

from test_datasets.unified_face_data import DATASET_OPTIONS

from .dataset_k import K_BASELINE_FROZEN

# 仓库根目录下的缓存目录（与需求一致）
THESIS_MANIFEST_NAME = "thesis_manifest.json"

# 内部数据集名 -> 文件名 slug（Yale B -> YaleB）
DATASET_SLUG: dict[str, str] = {
    "ORL": "ORL",
    "Yale": "Yale",
    "Yale B": "YaleB",
    "AR": "AR",
}

FOUR_DATASETS: tuple[str, ...] = tuple(DATASET_OPTIONS)

# 图1-4：准确率柱状图 — 9 模型顺序与配色角色
ACC_BAR_MODELS: list[dict[str, Any]] = [
    {"short": "PCA+ED", "dim_red": "PCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "rbf", "is_baseline": True},
    {"short": "KPCA-RBF+ED", "dim_red": "KPCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "rbf", "is_baseline": False},
    {"short": "KPCA-Poly+ED", "dim_red": "KPCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "poly", "is_baseline": False},
    {"short": "KPCA-Sig+ED", "dim_red": "KPCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "sigmoid", "is_baseline": False},
    {"short": "PCA+SVM", "dim_red": "PCA", "classifier_mode": "SVM", "kpca_kernel": "rbf", "is_baseline": False},
    {"short": "KPCA-RBF+SVM", "dim_red": "KPCA", "classifier_mode": "SVM", "kpca_kernel": "rbf", "is_baseline": False},
    {"short": "KPCA-Poly+SVM", "dim_red": "KPCA", "classifier_mode": "SVM", "kpca_kernel": "poly", "is_baseline": False},
    {"short": "KPCA-Sig+SVM", "dim_red": "KPCA", "classifier_mode": "SVM", "kpca_kernel": "sigmoid", "is_baseline": False},
    {"short": "CNN", "dim_red": "CNN", "classifier_mode": "欧氏最近邻", "kpca_kernel": "rbf", "is_baseline": False},
]

# 图5-6：k 敏感性曲线
K_SENSITIVITY_GRID: tuple[int, ...] = (10, 20, 30, 40, 50, 60, 80, 100, 120, 150, 200)
K_SENSITIVITY_DATASETS: tuple[tuple[str, str, int], ...] = (
    ("ORL", "ORL", 50),
    ("Yale B", "YaleB", 100),
)
K_SENSITIVITY_MODELS: list[dict[str, Any]] = [
    {"short": "PCA+ED", "dim_red": "PCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "rbf", "color": "#1f77b4"},
    {"short": "KPCA-RBF+ED", "dim_red": "KPCA", "classifier_mode": "欧氏最近邻", "kpca_kernel": "rbf", "color": "#d62728"},
    {"short": "PCA+SVM", "dim_red": "PCA", "classifier_mode": "SVM", "kpca_kernel": "rbf", "color": "#2ca02c"},
    {"short": "KPCA-RBF+SVM", "dim_red": "KPCA", "classifier_mode": "SVM", "kpca_kernel": "rbf", "color": "#9467bd"},
]

# 图7：核函数对比（Yale B，SVM）
KERNEL_COMPARE_DATASET = "Yale B"
KERNEL_COMPARE_KERNELS: tuple[tuple[str, str, str], ...] = (
    ("RBF", "rbf", "#2ca02c"),
    ("Poly", "poly", "#ffbf00"),
    ("Sigmoid", "sigmoid", "#d62728"),
)
KERNEL_COMPARE_KS: tuple[int, ...] = (50, 100, 150)

# 图8-9：分类器对比
CLASSIFIER_COMPARE_SLUGS: tuple[tuple[str, str], ...] = (
    ("ORL", "ORL"),
    ("Yale B", "YaleB"),
)

# 图12：时间效率（ORL）
TIME_EFFICIENCY_DATASET = "ORL"
TIME_EFFICIENCY_K = 50

# 对比页展示顺序（固定 12 张）
THESIS_GALLERY_ROWS: list[dict[str, str]] = [
    {"section": "图1–4　准确率对比（分组柱状图）", "file": "ORL_accuracy_comparison.png", "note": "ORL，k=50"},
    {"section": "", "file": "Yale_accuracy_comparison.png", "note": "Yale，k=50"},
    {"section": "", "file": "YaleB_accuracy_comparison.png", "note": "Yale B，k=100"},
    {"section": "", "file": "AR_accuracy_comparison.png", "note": "AR，k=100"},
    {"section": "图5–6　k 值敏感性（折线图）", "file": "ORL_k_sensitivity.png", "note": "ORL，选定 k=50"},
    {"section": "", "file": "YaleB_k_sensitivity.png", "note": "Yale B，选定 k=100"},
    {"section": "图7　三种核函数对比", "file": "YaleB_kernel_comparison.png", "note": "Yale B，SVM"},
    {"section": "图8–9　分类器对比（1NN vs SVM）", "file": "ORL_classifier_comparison.png", "note": "ORL"},
    {"section": "", "file": "YaleB_classifier_comparison.png", "note": "Yale B"},
    {"section": "图10　传统 vs CNN（雷达图）", "file": "traditional_vs_cnn_radar.png", "note": "四数据集平均"},
    {"section": "图11　混淆矩阵", "file": "confusion_matrix.png", "note": "KPCA-RBF+SVM"},
    {"section": "图12　时间效率（对数坐标）", "file": "time_efficiency.png", "note": "ORL，5 组：…、CNN训练、CNN推理"},
]


def frozen_k_for_dataset(dataset: str) -> int:
    return int(K_BASELINE_FROZEN[dataset])
