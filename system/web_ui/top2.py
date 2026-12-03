from __future__ import annotations

from typing import Any

import numpy as np

from inference import top2_nearest_training_samples as _top2_core
from KPCA import KpcaModel
from PCA import PcaModel


def top2_nearest_training_samples(
    *,
    model: PcaModel | KpcaModel | None,
    img_gray: np.ndarray,
    train_labels: list[str],
    classifier_mode: str,
    svm_clf: Any,
    cnn_bundle: dict[str, Any] | None,
    dim_red: str,
) -> list[dict[str, Any]]:
    """兼容入口：核心 Top-2 逻辑已统一到 `inference.py`。"""
    return _top2_core(
        model=model,
        img_gray=img_gray,
        train_labels=train_labels,
        classifier_mode=classifier_mode,
        svm_clf=svm_clf,
        cnn_bundle=cnn_bundle,
        dim_red=dim_red,
    )
