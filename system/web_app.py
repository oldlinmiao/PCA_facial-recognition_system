from __future__ import annotations

import io
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import streamlit as st

from main import run_v1_pipeline
from preprocess import normalize_face_image
from test_datasets.unified_face_data import (
    DATASET_OPTIONS,
    LARGE_DATASET_IMAGE_THRESHOLD,
    build_fixed_split,
    get_dataset_summary,
    get_face_sample,
    list_subject_labels,
    test_image_no_options,
    test_images_per_subject,
    train_count_for_dataset,
)
from PCA import PcaModel, extract_pca_features_full, pca_select_components
from KPCA import KpcaModel, extract_kpca_features_full, kpca_select_components
from inference import (
    _get_kpca_v2_module,
    best_train_index_for_label,
    evaluate_predictions,
    match_face_identity,
    project_face,
)
from SVM import decision_scores_one_sample, fit_linear_svm

HISTORY_PATH = Path(__file__).resolve().parent / "history" / "recognition_history.json"

DIM_RED_OPTIONS = ["PCA", "KPCA", "KPCA2.0"]
CLASSIFIER_OPTIONS = ["欧氏最近邻", "SVM", "CNN"]

CNN_INPUT_HW = 64
CNN_TRAIN_EPOCHS = 5
# 脚本 kpca_svm_k_sweep.py：KPCA+RBF+线性 SVM 在本划分下最高约 87.5%（k≈46–60），未达 95%
KPCA_K_DEFAULT = 50
PCA_K_DEFAULT = 40
PCA_VARIANCE_DEFAULT = 0.90


def _split_line_for_caption(dataset: str) -> str:
    t = test_images_per_subject(dataset)
    tot = int(get_dataset_summary(dataset)["images"])
    if tot > LARGE_DATASET_IMAGE_THRESHOLD:
        return (
            f"全库总图数 {tot}>{LARGE_DATASET_IMAGE_THRESHOLD}：每人排序后**最后 {t} 张**为测试，"
            "**前面全部为训练**（不固定训练张数）。"
        )
    return (
        f"全库总图数≤{LARGE_DATASET_IMAGE_THRESHOLD}：每人排序后**最后 {t} 张**为测试，"
        "**前面全部为训练**。"
    )


def _k_reference_caption(dataset: str, dim_red: str, classifier_mode: str) -> str:
    if dataset == "ORL" and dim_red in ("KPCA", "KPCA2.0") and classifier_mode == "SVM":
        return (
            "扫参参考（ORL+KPCA+线性 SVM，`system/kpca_svm_k_sweep.py`，与本页相同固定划分）："
            "k≈46～60 时常较高（约 87.5%）；k=40 约 82.5%。"
            "KPCA2.0 与 KPCA 同属 sklearn KernelPCA 路线，可滑动 k 对照上方准确率。"
        )
    if dataset == "ORL" and dim_red in ("KPCA", "KPCA2.0"):
        return (
            "KPCA/KPCA2.0 的 k 为核空间主成分个数；改变 k 会改变投影子空间，通常影响准确率。"
            "若选 SVM，可参考上述脚本中的 k 区间与准确率。"
        )
    return (
        "本数据集/分类器组合未预置完整扫参表；"
        "k 为主成分个数，改变 k 一般会改变投影子空间与上方准确率，请以页面指标为准。"
    )


def _ensure_history_file() -> None:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not HISTORY_PATH.exists():
        HISTORY_PATH.write_text("[]", encoding="utf-8")


def _load_history() -> list[dict[str, Any]]:
    _ensure_history_file()
    try:
        data = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except Exception:
        pass
    return []


def _save_history(rows: list[dict[str, Any]]) -> None:
    _ensure_history_file()
    HISTORY_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


@st.cache_resource
def _cached_preprocessed_split(dataset: str) -> dict[str, Any]:
    """
    按数据集缓存：磁盘划分 + 训练/测试预处理图。
    换 k 不重跑本步；仅换数据集、或数据文件变化时重算。
    """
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
def _cached_pca_full(dataset: str) -> PcaModel:
    d = _cached_preprocessed_split(dataset)
    return extract_pca_features_full(d["x_train_p"], d["y_train"])


@st.cache_resource
def _cached_kpca_full(dataset: str) -> KpcaModel:
    d = _cached_preprocessed_split(dataset)
    return extract_kpca_features_full(d["x_train_p"], d["y_train"], kernel="rbf", gamma=None)


@st.cache_resource
def _cached_kpca2_full(dataset: str, kpca_v2_whiten: bool) -> Any:
    d = _cached_preprocessed_split(dataset)
    return _get_kpca_v2_module().extract_kpca_features_full(
        d["x_train_p"],
        d["y_train"],
        kernel="rbf",
        gamma=None,
        whiten=kpca_v2_whiten,
    )


def _prepare_pca_classifier_bundle(
    dim_red: str,
    classifier_mode: str,
    dataset: str,
    k_components: int,
    pca_variance_threshold: float | None,
    kpca_v2_whiten: bool = False,
) -> tuple[Any, list[np.ndarray], list[str], dict[str, int], Any]:
    """
    固定划分：全库总图数≤1000 时每人最后 3 张为测试，否则最后 5 张；其余全部训练。不含 CNN。
    PCA/KPCA：完整拟合由 `_cached_*_full` 缓存；本函数仅按 k / 方差截取并重训 SVM（轻量）。
    """
    d = _cached_preprocessed_split(dataset)
    summary = d["summary"]
    x_train = d["x_train"]
    y_train = d["y_train"]
    n_train = len(d["x_train_p"])
    k_cap = max(1, min(int(k_components), n_train - 1))

    if dim_red == "KPCA2.0":
        full = _cached_kpca2_full(dataset, kpca_v2_whiten)
        model = _get_kpca_v2_module().kpca_select_components(full, k_cap)
    elif dim_red == "KPCA":
        full = _cached_kpca_full(dataset)
        model = kpca_select_components(full, k_cap)
    elif pca_variance_threshold is not None:
        full = _cached_pca_full(dataset)
        model = pca_select_components(full, variance_threshold=pca_variance_threshold)
    else:
        full = _cached_pca_full(dataset)
        model = pca_select_components(full, k=k_cap)

    svm_clf = None
    if classifier_mode == "SVM":
        svm_clf = fit_linear_svm(model, y_train)
    return model, x_train, y_train, summary, svm_clf


@st.cache_resource
def _prepare_cnn_bundle(dataset: str) -> dict[str, Any]:
    """
    在选定数据集的训练集上训练 `NndlStyleCNN`；缓存深度特征供特征空间最近邻。
    """
    try:
        from CNN import compute_train_embeddings, train_orl_cnn
    except ImportError as exc:
        raise RuntimeError(
            "无法加载 CNN：请先安装 PyTorch。示例：pip install torch torchvision"
        ) from exc
    summary = get_dataset_summary(dataset)
    x_train, y_train, _, _ = build_fixed_split(dataset)
    cnn_model, stoi, itos = train_orl_cnn(
        dataset=dataset,
        input_hw=CNN_INPUT_HW,
        epochs=CNN_TRAIN_EPOCHS,
    )
    train_embeddings = compute_train_embeddings(
        cnn_model, x_train, input_hw=CNN_INPUT_HW
    )
    return {
        "cnn": cnn_model,
        "stoi": stoi,
        "itos": itos,
        "x_train": x_train,
        "y_train": y_train,
        "train_embeddings": train_embeddings,
        "summary": summary,
    }


@st.cache_resource
def _compute_fixed_split_metrics(
    dim_red: str,
    classifier_mode: str,
    dataset: str,
    k_components: int,
    pca_variance_threshold: float | None,
    kpca_v2_whiten: bool = False,
) -> dict[str, float]:
    """在固定划分测试集上评估：PCA/KPCA+最近邻或 SVM，或 CNN 特征空间最近邻。"""
    split = _cached_preprocessed_split(dataset)
    x_test = split["x_test"]
    x_test_p = split["x_test_p"]
    y_test = split["y_test"]
    y_pred: list[str] = []

    if classifier_mode == "CNN":
        from CNN import predict_orl_embedding_nn_label

        b = _prepare_cnn_bundle(dataset)
        cnn = b["cnn"]
        emb = b["train_embeddings"]
        y_tr = b["y_train"]
        for img in x_test:
            pred = predict_orl_embedding_nn_label(
                cnn, img, emb, y_tr, input_hw=CNN_INPUT_HW
            )
            y_pred.append(pred)
    else:
        model, _, _, _, svm_clf = _prepare_pca_classifier_bundle(
            dim_red,
            classifier_mode,
            dataset,
            k_components,
            pca_variance_threshold,
            kpca_v2_whiten,
        )
        for img in x_test_p:
            if classifier_mode == "欧氏最近邻":
                pred, _ = match_face_identity(model, img, dim_red=dim_red)
                y_pred.append(pred)
            else:
                q = project_face(model, img, dim_red=dim_red)
                pred = str(svm_clf.predict(q.reshape(1, -1))[0])
                y_pred.append(pred)
    return evaluate_predictions(y_test, y_pred)


def _decode_upload_to_gray(upload) -> np.ndarray:
    upload.seek(0)
    file_bytes = np.asarray(bytearray(upload.read()), dtype=np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("无法解析图片，请重新选择图片文件。")
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def _predict_top2(
    model: PcaModel | KpcaModel | None,
    img_gray: np.ndarray,
    train_labels: list[str],
    classifier_mode: str,
    svm_clf: Any,
    cnn_bundle: dict[str, Any] | None,
    dim_red: str,
) -> list[dict[str, Any]]:
    if classifier_mode == "CNN":
        assert cnn_bundle is not None
        from CNN import orl_cnn_query_embedding

        cnn = cnn_bundle["cnn"]
        train_embeddings: np.ndarray = cnn_bundle["train_embeddings"]
        q_emb = orl_cnn_query_embedding(cnn, img_gray, input_hw=CNN_INPUT_HW)
        dists = np.linalg.norm(train_embeddings - q_emb, axis=1)
        best_per_label: dict[str, tuple[float, int]] = {}
        for idx, (label, dist) in enumerate(zip(train_labels, dists)):
            current = best_per_label.get(label)
            d = float(dist)
            if current is None or d < current[0]:
                best_per_label[label] = (d, idx)
        ranked = sorted(best_per_label.items(), key=lambda kv: kv[1][0])
        top2: list[dict[str, Any]] = []
        for label, (dist, idx) in ranked[:2]:
            top2.append(
                {"label": label, "index": idx, "metric_value": dist, "metric_kind": "distance"}
            )
        return top2

    assert model is not None
    pre = normalize_face_image(img_gray, size=(64, 64), equalize_hist=True)
    q_proj = project_face(model, pre, dim_red=dim_red)

    if classifier_mode == "欧氏最近邻":
        dists = np.linalg.norm(model.train_projections - q_proj, axis=0)
        best_per_label: dict[str, tuple[float, int]] = {}
        for idx, (label, dist) in enumerate(zip(train_labels, dists)):
            current = best_per_label.get(label)
            d = float(dist)
            if current is None or d < current[0]:
                best_per_label[label] = (d, idx)
        ranked = sorted(best_per_label.items(), key=lambda kv: kv[1][0])
        top2: list[dict[str, Any]] = []
        for label, (dist, idx) in ranked[:2]:
            top2.append(
                {"label": label, "index": idx, "metric_value": dist, "metric_kind": "distance"}
            )
        return top2

    scores = decision_scores_one_sample(svm_clf, q_proj)
    classes = svm_clf.classes_
    order = np.argsort(-scores)
    top2 = []
    for j in range(min(2, len(order))):
        lab = str(classes[order[j]])
        idx = best_train_index_for_label(model, train_labels, lab, q_proj)
        top2.append(
            {
                "label": lab,
                "index": idx,
                "metric_value": float(scores[order[j]]),
                "metric_kind": "score",
            }
        )
    return top2


def _metric_caption(kind: str) -> str:
    if kind == "distance":
        return "距离"
    if kind == "prob":
        return "softmax 概率"
    return "决策函数得分"


def _render_history_panel(show_history: bool) -> None:
    if not show_history:
        return
    rows = _load_history()
    st.subheader("历史记录")
    if not rows:
        st.info("当前没有历史记录。")
        return
    for i, row in enumerate(reversed(rows[-20:]), start=1):
        k1 = row.get("metric_kind", "distance")
        cap = _metric_caption(k1)
        v1 = float(row.get("top1_metric_value", row.get("top1_distance", 0.0)))
        v2 = float(row.get("top2_metric_value", row.get("top2_distance", 0.0)))
        st.write(
            f"{i}. {row['time']} | query={row['query_name']} | "
            f"top1={row['top1_name']}({cap}={v1:.6f}) | "
            f"top2={row['top2_name']}({cap}={v2:.6f})"
        )


def main() -> None:
    st.set_page_config(page_title="PCA Face Recognizer", layout="wide")
    st.title("基于PCA的人脸识别方法研究及系统实现")

    c_opt1, c_opt2, c_opt3 = st.columns(3)
    dim_red = c_opt1.selectbox("降维方式", DIM_RED_OPTIONS)
    classifier_mode = c_opt2.selectbox("分类方式", CLASSIFIER_OPTIONS)
    dataset_name = c_opt3.selectbox("数据库", list(DATASET_OPTIONS))

    pca_variance_threshold: float | None = None
    kpca_v2_whiten = False
    if classifier_mode != "CNN":
        _max_k = max(1, train_count_for_dataset(dataset_name) - 1)
        _k_req = KPCA_K_DEFAULT if dim_red in ("KPCA", "KPCA2.0") else PCA_K_DEFAULT
        _k_def = min(_k_req, _max_k)
        if dim_red == "PCA":
            pca_pick = st.radio(
                "PCA 主成分选取",
                options=["固定 k", "按累计方差比例 ≥ p"],
                horizontal=True,
                help="「按累计方差比例」与 sklearn.PCA(n_components=小数) 一致：p 为累计解释方差下限。",
            )
            if pca_pick == "按累计方差比例 ≥ p":
                pca_variance_threshold = float(
                    st.slider(
                        "累计解释方差比例下限 p",
                        min_value=0.50,
                        max_value=0.99,
                        value=PCA_VARIANCE_DEFAULT,
                        step=0.01,
                        help="取最少数个主成分使累计解释方差 ≥ p；对应 sklearn.PCA(n_components=p)。",
                    )
                )
                k_components = _max_k
                st.caption(
                    "按 p 自动决定主成分个数 k（不超过训练样本数−1）；"
                    "与 chp4 中 PCA(n_components=小数) 的用法一致。"
                )
            else:
                k_components = st.slider(
                    "特征维数 k（主成分个数）",
                    min_value=1,
                    max_value=_max_k,
                    value=_k_def,
                    step=1,
                    help="k ≤ 训练样本数−1；主成分个数决定投影子空间维数。",
                )
                st.caption(
                    "k 为 PCA 保留的主成分个数（投影子空间维数）；"
                    "改变 k 通常会改变最近邻或投影上的 SVM 表现。"
                )
        else:
            if dim_red == "KPCA2.0":
                kpca_v2_whiten = st.checkbox(
                    "KPCA2.0：投影白化 whiten",
                    value=False,
                    help="将各核主成分除以 sqrt(λ+ε)，使欧氏距离对各维更公平（见 KPCA2.0.py）。",
                )
            k_components = st.slider(
                "特征维数 k（主成分个数）",
                min_value=1,
                max_value=_max_k,
                value=_k_def,
                step=1,
                help="k ≤ 训练样本数−1；主成分个数决定投影子空间维数。",
            )
            if dim_red == "KPCA2.0":
                st.caption(
                    "k 为核主成分个数；KPCA2.0 在初版 KPCA 上增强 sklearn 兼容、截断告警与可选白化（见 KPCA2.0.py）。"
                )
            else:
                st.caption(
                    "k 为 KPCA 保留的核主成分个数（投影子空间维数）；"
                    "改变 k 通常会改变最近邻或投影上的 SVM 表现，请以页顶准确率为准。"
                )
        st.caption(_k_reference_caption(dataset_name, dim_red, classifier_mode))
    else:
        k_components = PCA_K_DEFAULT
        st.caption(
            "选用 CNN 时不显示「特征维数 k」：网络输出的是深度特征向量，"
            "不经过 PCA/KPCA 的线性/核主成分子空间，因此没有「主成分个数 k」可选。"
        )

    cnn_bundle: dict[str, Any] | None = None
    model: PcaModel | KpcaModel | None = None
    svm_clf: Any = None

    if classifier_mode == "CNN":
        try:
            cnn_bundle = _prepare_cnn_bundle(dataset_name)
        except Exception as exc:  # noqa: BLE001 — 含缺 torch、训练失败等
            st.error(f"加载 CNN 失败：{exc}")
            st.stop()
        x_train_raw = cnn_bundle["x_train"]
        y_train = cnn_bundle["y_train"]
        summary = cnn_bundle["summary"]
        st.caption(
            f"{dataset_name}：subjects={summary['subjects']} images={summary['images']}；"
            f"{_split_line_for_caption(dataset_name)}"
            f"**CNN**：深度特征 + 特征空间最近邻；"
            f"首次训练约 {CNN_TRAIN_EPOCHS} epoch（大数据集更慢）。"
        )
    else:
        model, x_train_raw, y_train, summary, svm_clf = _prepare_pca_classifier_bundle(
            dim_red,
            classifier_mode,
            dataset_name,
            k_components,
            pca_variance_threshold,
            kpca_v2_whiten,
        )
        if dim_red == "KPCA":
            dr_note = "KPCA（RBF 核，Gram 矩阵中心化后取前 k 个主成分）"
        elif dim_red == "KPCA2.0":
            dr_note = "KPCA2.0（sklearn KernelPCA + 可选白化，见 system/KPCA2.0.py）"
        else:
            dr_note = "PCA（特征脸）"
        if dim_red == "PCA" and pca_variance_threshold is not None:
            cum = float(model.cumulative_explained_variance_ratio[-1])
            st.caption(
                f"{dataset_name}：subjects={summary['subjects']} images={summary['images']}；"
                f"{_split_line_for_caption(dataset_name)}"
                f"降维：**{dr_note}**，累计方差下限 p={pca_variance_threshold:.2f}，"
                f"实际 k={model.n_components}，达到累计解释方差={cum:.4f}。"
            )
        elif dim_red == "KPCA2.0":
            w = bool(getattr(model, "whiten", False))
            st.caption(
                f"{dataset_name}：subjects={summary['subjects']} images={summary['images']}；"
                f"{_split_line_for_caption(dataset_name)}"
                f"降维：**{dr_note}**，k={k_components}，whiten={w}。"
            )
        else:
            st.caption(
                f"{dataset_name}：subjects={summary['subjects']} images={summary['images']}；"
                f"{_split_line_for_caption(dataset_name)}"
                f"降维：**{dr_note}**，k={k_components}。"
            )
    metrics = _compute_fixed_split_metrics(
        dim_red,
        classifier_mode,
        dataset_name,
        k_components,
        pca_variance_threshold,
        kpca_v2_whiten,
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("分类器准确率(固定划分)", f"{metrics['accuracy'] * 100:.2f}%")
    m2.metric("测试样本数", int(metrics["total"]))
    m3.metric("预测正确数", int(metrics["correct"]))

    if "result" not in st.session_state:
        st.session_state.result = None
    if "show_history" not in st.session_state:
        st.session_state.show_history = False
    if "stopped" not in st.session_state:
        st.session_state.stopped = False
    if "orl_full_log" not in st.session_state:
        st.session_state.orl_full_log = ""

    query_mode = st.radio(
        "测试图片来源",
        options=["划分内测试集（与训练不重叠）", "自定义上传"],
        horizontal=True,
    )
    upload = None
    _subs = list_subject_labels(dataset_name)
    _default_sub = _subs[0] if _subs else "s1"
    selected_subject = _default_sub
    selected_image_no = 9
    if query_mode == "自定义上传":
        upload = st.file_uploader("请选择要识别的测试图片", type=["png", "jpg", "jpeg", "pgm", "bmp"])
    else:
        col_pick1, col_pick2 = st.columns(2)
        selected_subject = col_pick1.selectbox("选择测试身份", _subs, index=0)
        _img_opts = test_image_no_options(dataset_name, selected_subject)
        if not _img_opts:
            _img_opts = [9]
        selected_image_no = col_pick2.selectbox("图像编号（每人排序第几张）", _img_opts, index=0)
        _t_cap = test_images_per_subject(dataset_name)
        _tot_cap = int(get_dataset_summary(dataset_name)["images"])
        _cap_test = (
            f"全库共 {_tot_cap} 张（阈值 {LARGE_DATASET_IMAGE_THRESHOLD}）：每人排序后**最后 {_t_cap} 张**为测试，"
            "编号为每人第「总张数−测试数+1」至最后一张。"
        )
        st.caption(_cap_test + " 不同库每人总张数不同。")

    col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)
    start_clicked = col_btn1.button("开始检测", use_container_width=True)
    stop_clicked = col_btn2.button("暂停", use_container_width=True)
    clear_clicked = col_btn3.button("清除", use_container_width=True)
    history_clicked = col_btn4.button("历史记录", use_container_width=True)

    if history_clicked:
        st.session_state.show_history = not st.session_state.show_history

    if clear_clicked:
        st.session_state.result = None
        st.session_state.stopped = False
        st.session_state.orl_full_log = ""
        st.success("已清除当前结果。")

    if stop_clicked:
        st.session_state.stopped = True
        st.session_state.result = None
        st.warning("已暂停并强制停止，本次不显示结果。")

    if start_clicked:
        if st.session_state.stopped:
            st.info("当前处于暂停状态，请先点一次“清除”再重新开始检测。")
        else:
            try:
                if query_mode == "自定义上传":
                    if upload is None:
                        st.warning("请选择图片")
                        query_gray = None
                        query_name = "N/A"
                    else:
                        query_gray = _decode_upload_to_gray(upload)
                        query_name = upload.name
                else:
                    sample = get_face_sample(dataset_name, selected_subject, int(selected_image_no))
                    query_gray = sample.image
                    query_name = f"{sample.subject_label}_{sample.file_name}"

                if query_gray is None:
                    return

                top2 = _predict_top2(
                    model,
                    query_gray,
                    y_train,
                    classifier_mode,
                    svm_clf,
                    cnn_bundle,
                    dim_red,
                )
                if len(top2) < 2:
                    st.error("可用候选不足 2 个，请检查训练数据。")
                else:
                    top1 = top2[0]
                    top2_row = top2[1]
                    matched_image_top1 = x_train_raw[top1["index"]]
                    matched_image_top2 = x_train_raw[top2_row["index"]]
                    st.session_state.result = {
                        "query_gray": query_gray,
                        "match_top1_gray": matched_image_top1,
                        "match_top2_gray": matched_image_top2,
                        "top1_name": top1["label"],
                        "top1_metric_value": top1["metric_value"],
                        "top2_name": top2_row["label"],
                        "top2_metric_value": top2_row["metric_value"],
                        "metric_kind": top1["metric_kind"],
                    }

                    history_rows = _load_history()
                    history_rows.append(
                        {
                            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "query_name": str(query_name),
                            "top1_name": str(top1["label"]),
                            "top1_metric_value": float(top1["metric_value"]),
                            "top2_name": str(top2_row["label"]),
                            "top2_metric_value": float(top2_row["metric_value"]),
                            "metric_kind": str(top1["metric_kind"]),
                        }
                    )
                    _save_history(history_rows)
            except Exception as exc:  # noqa: BLE001
                st.error(f"检测失败：{exc}")

    st.divider()
    st.subheader("全量测试")
    full_run = st.button("运行全量测试并显示日志", key="btn_full_orl")
    if full_run:
        buf = io.StringIO()
        with st.spinner("正在运行全量测试，请稍候…"):
            run_v1_pipeline(stream=buf)
        st.session_state.orl_full_log = buf.getvalue()
    if st.session_state.orl_full_log:
        st.text_area(
            "全量测试输出",
            value=st.session_state.orl_full_log,
            height=420,
            disabled=True,
        )

    left, right = st.columns(2)
    with left:
        st.subheader("左侧：待识别图片")
        if st.session_state.result is not None:
            st.image(st.session_state.result["query_gray"], channels="GRAY")
        elif query_mode == "划分内测试集（与训练不重叠）":
            try:
                sample = get_face_sample(dataset_name, selected_subject, int(selected_image_no))
                st.image(sample.image, channels="GRAY")
            except Exception:
                st.info("测试图预览失败，请重新选择。")
        elif upload is not None:
            try:
                preview = _decode_upload_to_gray(upload)
                st.image(preview, channels="GRAY")
            except Exception:
                st.info("图片预览失败，请重新选择。")
        else:
            st.info("尚未选择图片。")

    with right:
        st.subheader("右侧：匹配候选图片")
        if st.session_state.result is not None:
            r = st.session_state.result
            col_r1, col_r2 = st.columns(2)
            with col_r1:
                st.caption("第一可能")
                st.image(r["match_top1_gray"], channels="GRAY")
            with col_r2:
                st.caption("第二可能")
                st.image(r["match_top2_gray"], channels="GRAY")
        else:
            st.info("暂无匹配结果。")

    st.subheader("检测结果")
    if st.session_state.result is None:
        st.info("暂无结果。点击“开始检测”后显示。")
    else:
        r = st.session_state.result
        cap = _metric_caption(r["metric_kind"])
        st.write(f"第一可能：{r['top1_name']}，{cap}：{r['top1_metric_value']:.6f}")
        st.write(f"第二可能：{r['top2_name']}，{cap}：{r['top2_metric_value']:.6f}")

    _render_history_panel(st.session_state.show_history)


if __name__ == "__main__":
    main()
