"""对比报告页的固定模型配置列表（与预计算脚本共用）。"""

from __future__ import annotations

from typing import Any

from .constants import KPCA_KERNEL_OPTIONS


COMPARE_GRID_K_REQUESTED: tuple[int, ...] = tuple(range(10, 121, 10))


def _kpca_presets_handcrafted() -> list[dict[str, Any]]:
    """手搓 KPCA（system/KPCA.py）：三种核 × 两种分类器。"""
    rows: list[dict[str, Any]] = []
    for ker in KPCA_KERNEL_OPTIONS:
        rows.append(
            {
                "label": f"KPCA({ker})+欧氏最近邻",
                "dim_red": "KPCA",
                "classifier_mode": "欧氏最近邻",
                "kpca_kernel": ker,
            }
        )
        rows.append(
            {
                "label": f"KPCA({ker})+SVM",
                "dim_red": "KPCA",
                "classifier_mode": "SVM",
                "kpca_kernel": ker,
            }
        )
    return rows


COMPARE_PRESETS: list[dict[str, Any]] = [
    {
        "label": "PCA+欧氏最近邻",
        "dim_red": "PCA",
        "classifier_mode": "欧氏最近邻",
        "kpca_kernel": "rbf",
    },
    {
        "label": "PCA+SVM",
        "dim_red": "PCA",
        "classifier_mode": "SVM",
        "kpca_kernel": "rbf",
    },
    *_kpca_presets_handcrafted(),
    {
        "label": "CNN(PyTorch)+嵌入欧氏最近邻",
        "dim_red": "CNN",
        "classifier_mode": "欧氏最近邻",
        "kpca_kernel": "rbf",
    },
]
