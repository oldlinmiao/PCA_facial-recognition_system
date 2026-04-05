"""
线性 SVM 分类（与课程 chp3_svm_demo / chp3_svm_iris_ans 一致：sklearn.svm.SVC(kernel='linear')）。
在 PCA 投影特征上训练多类分类器，使用 decision_function_shape='ovr' 便于取各类得分。
"""
from __future__ import annotations
from typing import List
import numpy as np
from sklearn.svm import SVC
from typing import Union

from PCA import PcaModel
from KPCA import KpcaModel


def fit_linear_svm(model: Union[PcaModel, KpcaModel], train_labels: List[str]) -> SVC:
    """训练样本投影为行向量 X (n, k)，标签 y，线性核 SVM。"""
    X = model.train_projections.T
    y = np.array(train_labels)
    clf = SVC(kernel="linear", decision_function_shape="ovr")
    clf.fit(X, y)
    return clf


def decision_scores_one_sample(clf: SVC, q_proj: np.ndarray) -> np.ndarray:
    """q_proj: (k, 1) 列向量，返回各类 decision_function 得分，长度 n_classes。"""
    z = q_proj.reshape(1, -1)
    return clf.decision_function(z)[0]
