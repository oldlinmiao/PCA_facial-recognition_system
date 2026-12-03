from __future__ import annotations

import time
from typing import Any, Callable

import numpy as np
import streamlit as st

from debug_log import debug_log
from classifier_heads import topk_by_euclidean, topk_by_svm_scores
from inference import evaluate_predictions, project_face
from KPCA import KpcaModel, extract_kpca_features_full, kpca_select_components
from PCA import PcaModel, extract_pca_features_full, pca_select_components
from preprocess import normalize_face_image
from SVM import fit_linear_svm
from test_datasets.unified_face_data import build_fixed_split, get_dataset_summary, train_count_for_dataset

from .constants import CNN_INPUT_HW, CNN_TRAIN_EPOCHS
from .dataset_k import k_baseline_frozen
from .metrics_eval import (
    build_label_order,
    confusion_counts,
    improvement_percent,
    neighbor_rank_accuracy_stats,
    per_class_prf1_macro,
    pca_cumulative_variance_ratio,
)

ProgressCallback = Callable[[float, str], None]
_YALE_B_HEAVY_DATASET = "Yale B"
_YALE_B_SUBSET_PER_SUBJECT = 12
_YALE_B_SVM_KPCA_MIN_K = 100


def _balanced_train_subset(
    x_train: list[np.ndarray],
    y_train: list[str],
    *,
    max_per_subject: int,
) -> tuple[list[np.ndarray], list[str]]:
    counts: dict[str, int] = {}
    xs: list[np.ndarray] = []
    ys: list[str] = []
    for img, label in zip(x_train, y_train):
        c = counts.get(label, 0)
        if c >= max_per_subject:
            continue
        counts[label] = c + 1
        xs.append(img)
        ys.append(label)
    return xs, ys


def _min_k_by_energy_ratio(eigenvalues: np.ndarray, threshold: float) -> int:
    vals = np.maximum(np.asarray(eigenvalues, dtype=np.float64), 0.0)
    if vals.size == 0:
        return 1
    total = float(np.sum(vals))
    if total <= 0:
        return 1
    cum_ratio = np.cumsum(vals) / total
    return int(np.searchsorted(cum_ratio, float(threshold), side="left") + 1)


def _kernel_energy_cumulative_ratio(
    model: Any,
    dataset: str,
    kpca_kernel: str,
) -> float | None:
    """前 k 个核特征值能量占 **完整可训练谱** 的比例（PRD：核空间能量累积比）。"""
    if dataset == _YALE_B_HEAVY_DATASET:
        return None
    full = cached_kpca_full(dataset, kpca_kernel)
    ev_f = np.maximum(np.asarray(full.eigenvalues_, dtype=np.float64), 0.0)
    ev_m = np.maximum(np.asarray(model.eigenvalues_, dtype=np.float64), 0.0)
    s_f = float(np.sum(ev_f))
    if s_f <= 0:
        return None
    return float(np.sum(ev_m) / s_f)


@st.cache_resource
def cached_preprocessed_split(dataset: str, _cache_version: int = 3) -> dict[str, Any]:
    summary = get_dataset_summary(dataset)
    x_train, y_train, x_test, y_test = build_fixed_split(dataset)
    x_train_p = [normalize_face_image(img, size=(64, 64), equalize_hist=True) for img in x_train]
    x_test_p = [normalize_face_image(img, size=(64, 64), equalize_hist=True) for img in x_test]
    return {
        "summary": summary,
        "x_train": x_train,
        "y_train": y_train,
        "x_test": x_test,
        "y_test": y_test,
        "x_train_p": x_train_p,
        "x_test_p": x_test_p,
    }


@st.cache_resource
def cached_pca_full(dataset: str) -> PcaModel:
    d = cached_preprocessed_split(dataset)
    return extract_pca_features_full(d["x_train_p"], d["y_train"])


def cached_kpca_full(
    dataset: str,
    kpca_kernel: str,
    _progress_callback: ProgressCallback | None = None,
) -> KpcaModel:
    d = cached_preprocessed_split(dataset)
    return extract_kpca_features_full(
        d["x_train_p"],
        d["y_train"],
        kernel=kpca_kernel,
        gamma=None,
        progress_callback=_progress_callback,
    )


@st.cache_resource
def prepare_cnn_bundle(
    dataset: str,
    _progress_callback: ProgressCallback | None = None,
) -> dict[str, Any]:
    from CNN import compute_train_embeddings, train_orl_cnn

    summary = get_dataset_summary(dataset)
    x_train, y_train, _, _ = build_fixed_split(dataset)
    # 大图库需要更多迭代
    cnn_epochs = int(CNN_TRAIN_EPOCHS) if dataset != _YALE_B_HEAVY_DATASET else 60
    cnn_model, stoi, itos = train_orl_cnn(
        dataset=dataset,
        input_hw=CNN_INPUT_HW,
        epochs=cnn_epochs,
        x_train_override=x_train,
        y_train_override=y_train,
        progress_callback=_progress_callback,
    )
    train_embeddings = compute_train_embeddings(cnn_model, x_train, input_hw=CNN_INPUT_HW)
    return {
        "cnn": cnn_model,
        "stoi": stoi,
        "itos": itos,
        "x_train": x_train,
        "y_train": y_train,
        "train_embeddings": train_embeddings,
        "summary": summary,
    }


def prepare_pca_classifier_bundle(
    dim_red: str,
    classifier_mode: str,
    dataset: str,
    k_components: int,
    pca_variance_threshold: float | None,
    kpca_kernel: str = "rbf",
    progress_callback: ProgressCallback | None = None,
    kpca_energy_threshold: float | None = None,
) -> tuple[Any, list[np.ndarray], list[str], dict[str, int], Any]:
    if dim_red == "CNN":
        raise ValueError("dim_red=CNN 应使用 prepare_cnn_bundle，不应调用 prepare_pca_classifier_bundle。")
    d = cached_preprocessed_split(dataset, _cache_version=4)
    summary = d["summary"]
    x_train = list(d["x_train"])
    y_train = list(d["y_train"])
    x_train_p = list(d["x_train_p"])
    n_train = len(x_train_p)
    k_cap = max(1, min(int(k_components), n_train - 1))
    if (
        dataset == _YALE_B_HEAVY_DATASET
        and dim_red == "KPCA"
        and classifier_mode == "SVM"
        and kpca_energy_threshold is not None
    ):
        # 对齐参考脚本思路：Yale B + KPCA + SVM 采用足够大的固定维度，
        # 避免能量阈值自动选维把 k 压得过小导致线性 SVM 欠拟合。
        k_cap = max(k_cap, min(_YALE_B_SVM_KPCA_MIN_K, n_train - 1))

    if dim_red == "KPCA":
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H12",
            location="web_ui/cached_pipeline.py:prepare_pca_classifier_bundle",
            message="enter KPCA branch",
            data={"dataset": dataset, "kpca_kernel": kpca_kernel, "k_components": k_components},
        )
        # #endregion
        if progress_callback is not None:
            progress_callback(0.05, "正在构建 KPCA full 模型（首次会较慢）…")

            def _kpca_progress(local_frac: float, message: str) -> None:
                progress_callback(0.05 + 0.12 * min(max(local_frac, 0.0), 1.0), message)

        else:
            _kpca_progress = None
        try:
            full = cached_kpca_full(dataset, kpca_kernel, _progress_callback=_kpca_progress)
        except Exception as exc:  # noqa: BLE001
            # #region agent log
            debug_log(
                run_id="run-frontend",
                hypothesis_id="H12",
                location="web_ui/cached_pipeline.py:prepare_pca_classifier_bundle",
                message="cached_kpca_full failed",
                data={"exc_type": type(exc).__name__, "exc": str(exc)[:500]},
            )
            # #endregion
            raise
        if kpca_energy_threshold is not None:
            k_cap = _min_k_by_energy_ratio(full.eigenvalues_, kpca_energy_threshold)
            if dataset == _YALE_B_HEAVY_DATASET and classifier_mode == "SVM":
                k_cap = max(k_cap, min(_YALE_B_SVM_KPCA_MIN_K, n_train - 1))
        model = kpca_select_components(full, k_cap)
    elif pca_variance_threshold is not None:
        full = cached_pca_full(dataset)
        model = pca_select_components(full, variance_threshold=pca_variance_threshold)
    else:
        full = cached_pca_full(dataset)
        model = pca_select_components(full, k=k_cap)

    svm_clf = None
    if classifier_mode == "SVM":
        svm_clf = fit_linear_svm(model, y_train)
    return model, x_train, y_train, summary, svm_clf


def _evaluate_core(
    dataset: str,
    dim_red: str,
    classifier_mode: str,
    k_components: int,
    pca_variance_threshold: float | None,
    kpca_kernel: str,
    progress_callback: ProgressCallback | None = None,
    kpca_energy_threshold: float | None = None,
) -> dict[str, Any]:
    """固定划分上的预测与指标（不含 baseline / 提升幅度，避免递归）。"""
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H9",
        location="web_ui/cached_pipeline.py:_evaluate_core",
        message="enter _evaluate_core",
        data={"dataset": dataset, "dim_red": dim_red, "classifier_mode": classifier_mode},
    )
    # #endregion
    split = cached_preprocessed_split(dataset)
    x_test_p = split["x_test_p"]
    y_test = split["y_test"]

    train_time = 0.0
    infer_time = 0.0
    model: PcaModel | KpcaModel | None = None
    svm_clf: Any = None

    t0 = time.perf_counter()
    if progress_callback is not None:
        progress_callback(0.02, "准备数据与模型…")
    if dim_red == "CNN":
        from CNN import orl_cnn_query_embedding

        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H10",
            location="web_ui/cached_pipeline.py:_evaluate_core",
            message="enter CNN branch",
            data={"dataset": dataset},
        )
        # #endregion
        if progress_callback is not None:
            progress_callback(0.08, "正在训练/加载 CNN…")
            def _cnn_train_progress(local_frac: float, message: str) -> None:
                progress_callback(0.08 + 0.47 * min(max(float(local_frac), 0.0), 1.0), message)
        else:
            _cnn_train_progress = None
        try:
            bundle = prepare_cnn_bundle(dataset, _progress_callback=_cnn_train_progress)
        except Exception as exc:  # noqa: BLE001
            # #region agent log
            debug_log(
                run_id="run-frontend",
                hypothesis_id="H10",
                location="web_ui/cached_pipeline.py:_evaluate_core",
                message="prepare_cnn_bundle failed",
                data={"exc_type": type(exc).__name__, "exc": str(exc)[:500]},
            )
            # #endregion
            raise
        cnn = bundle["cnn"]
        emb = bundle["train_embeddings"]
        y_tr = bundle["y_train"]
        train_time = time.perf_counter() - t0

        t1 = time.perf_counter()
        y_pred: list[str] = []
        rank1_labels: list[str] = []
        rank2_labels: list[str] = []
        total_test = len(split["x_test"])
        if progress_callback is not None:
            progress_callback(0.56, "开始评估测试集…")
        for idx, img in enumerate(split["x_test"], start=1):
            q_emb = orl_cnn_query_embedding(cnn, img, input_hw=CNN_INPUT_HW)
            top2 = topk_by_euclidean(emb, q_emb, y_tr, topk=2)
            rank1_labels.append(str(top2[0]["label"]))
            rank2_labels.append(str(top2[1]["label"] if len(top2) > 1 else top2[0]["label"]))
            y_pred.append(str(top2[0]["label"]))
            if progress_callback is not None:
                frac = idx / max(total_test, 1)
                progress_callback(0.56 + 0.42 * frac, f"测试图已评估：{idx}/{total_test}")
        infer_time = time.perf_counter() - t1

        basic = evaluate_predictions(y_test, y_pred)
        labels = build_label_order(y_test, y_pred)
        pr_rows, macro = per_class_prf1_macro(y_test, y_pred, labels)
        cm = confusion_counts(y_test, y_pred, labels)
        nstats = neighbor_rank_accuracy_stats(y_test, rank1_labels, rank2_labels)

        return {
            "dataset": dataset,
            "dim_red": dim_red,
            "classifier_mode": "欧氏最近邻",
            "k_requested": k_components,
            "pca_variance_threshold": pca_variance_threshold,
            "model": None,
            "svm_clf": None,
            "cnn_bundle": bundle,
            "x_train_raw": bundle["x_train"],
            "summary": bundle["summary"],
            "y_train": y_tr,
            "y_test": y_test,
            "y_pred": y_pred,
            "accuracy": float(basic["accuracy"]),
            "correct": int(basic["correct"]),
            "total": int(basic["total"]),
            "train_time_sec": train_time,
            "infer_time_sec": infer_time,
            "infer_time_per_image_sec": infer_time / max(len(y_test), 1),
            "per_class_metrics": pr_rows,
            "macro_precision": macro["macro_precision"],
            "macro_recall": macro["macro_recall"],
            "macro_f1": macro["macro_f1"],
            "confusion_matrix": cm.tolist(),
            "confusion_labels": labels,
            "pca_cumulative_variance_ratio": None,
            "kpca_kernel_energy_ratio": None,
            "effective_k": None,
            **nstats,
        }

    model, x_train_raw, y_train, summary, svm_clf = prepare_pca_classifier_bundle(
        dim_red,
        classifier_mode,
        dataset,
        k_components,
        pca_variance_threshold,
        kpca_kernel,
        progress_callback=progress_callback,
        kpca_energy_threshold=kpca_energy_threshold,
    )
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H11",
        location="web_ui/cached_pipeline.py:_evaluate_core",
        message="linear/KPCA model bundle ready",
        data={"dataset": dataset, "dim_red": dim_red, "classifier_mode": classifier_mode},
    )
    # #endregion
    train_time = time.perf_counter() - t0
    if progress_callback is not None:
        progress_callback(0.18, "模型准备完成，开始评估测试集…")

    t1 = time.perf_counter()
    y_pred: list[str] = []
    rank1_labels: list[str] = []
    rank2_labels: list[str] = []
    total_test = len(x_test_p)
    for idx, img in enumerate(x_test_p, start=1):
        q = project_face(model, img, dim_red=dim_red)
        if classifier_mode == "SVM" and svm_clf is not None:
            top2 = topk_by_svm_scores(model, y_train, q, svm_clf, topk=2)
            y_pred.append(str(top2[0]["label"]))
        else:
            train_rows = np.asarray(model.train_projections.T, dtype=np.float64)
            top2 = topk_by_euclidean(train_rows, q.reshape(-1), y_train, topk=2)
            y_pred.append(str(top2[0]["label"]))
        rank1_labels.append(str(top2[0]["label"]))
        rank2_labels.append(str(top2[1]["label"] if len(top2) > 1 else top2[0]["label"]))
        if progress_callback is not None:
            frac = idx / max(total_test, 1)
            progress_callback(0.18 + 0.80 * frac, f"测试图已评估：{idx}/{total_test}")
    infer_time = time.perf_counter() - t1

    basic = evaluate_predictions(y_test, y_pred)
    labels = build_label_order(y_test, y_pred)
    pr_rows, macro = per_class_prf1_macro(y_test, y_pred, labels)
    cm = confusion_counts(y_test, y_pred, labels)
    nstats = neighbor_rank_accuracy_stats(y_test, rank1_labels, rank2_labels)
    if classifier_mode == "SVM":
        pred_unique = int(len(set(y_pred)))
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H17",
            location="web_ui/cached_pipeline.py:_evaluate_core",
            message="svm prediction distribution summary",
            data={
                "dataset": dataset,
                "dim_red": dim_red,
                "pred_unique_labels": pred_unique,
                "test_total": int(len(y_test)),
                "accuracy": float(basic["accuracy"]),
            },
        )
        # #endregion

    cum_pca = None
    cum_kpca = None
    if dim_red == "PCA":
        cum_pca = pca_cumulative_variance_ratio(model)
    elif dim_red == "KPCA":
        cum_kpca = _kernel_energy_cumulative_ratio(model, dataset, kpca_kernel)

    eff_k = int(getattr(model, "n_components", k_components))

    return {
        "dataset": dataset,
        "dim_red": dim_red,
        "classifier_mode": classifier_mode,
        "k_requested": k_components,
        "pca_variance_threshold": pca_variance_threshold,
        "model": model,
        "svm_clf": svm_clf,
        "cnn_bundle": None,
        "x_train_raw": x_train_raw,
        "summary": summary,
        "y_train": y_train,
        "y_test": y_test,
        "y_pred": y_pred,
        "accuracy": float(basic["accuracy"]),
        "correct": int(basic["correct"]),
        "total": int(basic["total"]),
        "train_time_sec": train_time,
        "infer_time_sec": infer_time,
        "infer_time_per_image_sec": infer_time / max(len(y_test), 1),
        "per_class_metrics": pr_rows,
        "macro_precision": macro["macro_precision"],
        "macro_recall": macro["macro_recall"],
        "macro_f1": macro["macro_f1"],
        "confusion_matrix": cm.tolist(),
        "confusion_labels": labels,
        "pca_cumulative_variance_ratio": cum_pca,
        "kpca_kernel_energy_ratio": cum_kpca,
        "effective_k": eff_k,
        **nstats,
    }


def evaluate_configuration(
    dataset: str,
    dim_red: str,
    classifier_mode: str,
    k_components: int,
    pca_variance_threshold: float | None,
    kpca_kernel: str,
    kpca_energy_threshold: float | None = None,
    *,
    measure_time: bool = True,
    progress_callback: ProgressCallback | None = None,
) -> dict[str, Any]:
    _ = measure_time
    out = _evaluate_core(
        dataset,
        dim_red,
        classifier_mode,
        k_components,
        pca_variance_threshold,
        kpca_kernel,
        progress_callback,
        kpca_energy_threshold,
    )
    if progress_callback is not None:
        progress_callback(0.98, "正在汇总指标…")
    acc_base = cached_baseline_accuracy(dataset)
    out["baseline_accuracy"] = float(acc_base)
    out["improvement_percent"] = improvement_percent(
        float(out["accuracy_neighbor_rank1"]),
        float(acc_base),
    )
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H15",
        location="web_ui/cached_pipeline.py:evaluate_configuration",
        message="evaluation metrics ready",
        data={
            "dataset": dataset,
            "dim_red": dim_red,
            "classifier_mode": classifier_mode,
            "accuracy_rank1": float(out["accuracy_neighbor_rank1"]),
            "accuracy_rank2": float(out["accuracy_neighbor_rank2"]),
            "macro_f1": float(out["macro_f1"]),
            "baseline_accuracy": float(acc_base),
            "effective_k": out.get("effective_k"),
        },
    )
    # #endregion
    if progress_callback is not None:
        progress_callback(1.0, "评估完成")
    return out


@st.cache_data(show_spinner=False)
def cached_baseline_accuracy(dataset: str) -> float:
    kb = k_baseline_frozen(dataset)
    r = _evaluate_core(dataset, "PCA", "欧氏最近邻", kb, None, "rbf")
    return float(r["accuracy_neighbor_rank1"])


def max_k_for_dataset(dataset: str) -> int:
    return max(1, train_count_for_dataset(dataset) - 1)
