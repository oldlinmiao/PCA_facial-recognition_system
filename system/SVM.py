from __future__ import annotations

from typing import Sequence, Union

import numpy as np

from debug_log import debug_log
from KPCA import KpcaModel
from PCA import PcaModel


class LinearSVM:
    """
    多分类线性 SVM（公式实现，SGD + multi-class hinge loss）。
    目标函数：
        L = (1/N) * Σ_i Σ_{j!=y_i} max(0, s_j - s_{y_i} + delta) + (lambda/2) * ||W||^2
    其中：
        s = XW^T + b
    """

    def __init__(
        self,
        n_classes: int,
        n_features: int,
        *,
        lambda_reg: float = 1e-2,
        lr: float = 1e-2,
        delta: float = 1.0,
        random_state: int = 42,
    ) -> None:
        rng = np.random.default_rng(random_state)
        self.W = 1e-3 * rng.standard_normal((n_classes, n_features))
        self.b = np.zeros(n_classes, dtype=np.float64)
        self.lambda_reg = float(lambda_reg)
        self.lr = float(lr)
        self.delta = float(delta)
        self.classes_: np.ndarray = np.array([], dtype=object)
        self.X_mean: np.ndarray | None = None
        self.X_std: np.ndarray | None = None

    def _scale(self, X: np.ndarray) -> np.ndarray:
        if self.X_mean is None or self.X_std is None:
            return X
        return (X - self.X_mean) / (self.X_std + 1e-12)

    def fit(
        self,
        X_train: np.ndarray,
        y_train_idx: np.ndarray,
        *,
        epochs: int = 200,
        batch_size: int = 32,
        shuffle: bool = True,
    ) -> "LinearSVM":
        n_samples = int(X_train.shape[0])
        rng = np.random.default_rng(42)

        # 基于训练集计算标准化参数
        self.X_mean = np.mean(X_train, axis=0)
        self.X_std = np.std(X_train, axis=0)

        for epoch in range(int(epochs)):
            current_lr = self.lr * (0.5 ** (epoch // 40))
            indices = rng.permutation(n_samples) if shuffle else np.arange(n_samples)
            for start in range(0, n_samples, int(batch_size)):
                batch_idx = indices[start : start + int(batch_size)]
                X_batch = self._scale(X_train[batch_idx])
                y_batch = y_train_idx[batch_idx]

                n_batch = int(X_batch.shape[0])
                scores = X_batch @ self.W.T + self.b
                correct_scores = scores[np.arange(n_batch), y_batch].reshape(-1, 1)
                margins = np.maximum(0.0, scores - correct_scores + self.delta)
                margins[np.arange(n_batch), y_batch] = 0.0

                binary = (margins > 0.0).astype(np.float64)
                row_sum = np.sum(binary, axis=1)
                binary[np.arange(n_batch), y_batch] = -row_sum

                dW = (binary.T @ X_batch) / n_batch + self.lambda_reg * self.W
                db = np.sum(binary, axis=0) / n_batch

                self.W -= current_lr * dW
                self.b -= current_lr * db
        return self

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        X2d = np.asarray(X, dtype=np.float64)
        X2d = self._scale(X2d)
        return X2d @ self.W.T + self.b

    def predict(self, X: np.ndarray) -> np.ndarray:
        scores = self.decision_function(X)
        pred_idx = np.argmax(scores, axis=1)
        return self.classes_[pred_idx]


def _encode_labels(train_labels: Sequence[Union[str, int]]) -> tuple[np.ndarray, np.ndarray]:
    y = np.asarray(train_labels, dtype=object)
    classes, y_idx = np.unique(y, return_inverse=True)
    return classes, y_idx.astype(np.int64)


def fit_linear_svm(
    model: Union[PcaModel, KpcaModel],
    train_labels: list[str],
) -> LinearSVM:
    """系统入口：训练集投影由 (k,n) 转为 (n,k)，返回可直接 predict 的线性 SVM。"""
    X = np.asarray(model.train_projections.T, dtype=np.float64)
    classes, y_idx = _encode_labels(train_labels)
    clf = LinearSVM(
        n_classes=int(len(classes)),
        n_features=int(X.shape[1]),
        lambda_reg=1e-2,
        lr=1e-2,
    )
    clf.classes_ = classes
    clf.fit(X, y_idx, epochs=120, batch_size=32)
    try:
        train_pred = clf.predict(X)
        train_acc = float(np.mean(train_pred == np.asarray(train_labels, dtype=object)))
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H16",
            location="SVM.py:fit_linear_svm",
            message="linear svm fit complete",
            data={
                "n_samples": int(X.shape[0]),
                "n_features": int(X.shape[1]),
                "n_classes": int(len(classes)),
                "epochs": 120,
                "batch_size": 32,
                "lambda_reg": 1e-2,
                "lr": 1e-2,
                "impl": "handwritten_sgd_hinge",
                "train_accuracy": train_acc,
            },
        )
        # #endregion
    except Exception:
        pass
    return clf


def decision_scores_one_sample(clf: LinearSVM, q_proj: np.ndarray) -> np.ndarray:
    """单样本投影 (k,1) -> 各类决策分数 (n_classes,)。"""
    z = np.asarray(q_proj, dtype=np.float64).reshape(1, -1)
    return clf.decision_function(z)[0]