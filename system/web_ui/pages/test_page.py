from __future__ import annotations

import io
from datetime import datetime
import numpy as np
import streamlit as st

from main import run_v1_pipeline
from debug_log import debug_log
from inference import top2_nearest_training_samples
from test_datasets.unified_face_data import (
    DATASET_OPTIONS,
    get_face_sample,
    list_subject_labels,
    test_image_no_options,
)

from ..cached_pipeline import evaluate_configuration, max_k_for_dataset
from ..constants import (
    CNN_TRAIN_EPOCHS,
    DIM_RED_OPTIONS,
    KPCA_KERNEL_LABELS,
    KPCA_KERNEL_OPTIONS,
    KPCA_K_DEFAULT,
    PCA_K_DEFAULT,
    PCA_VARIANCE_DEFAULT,
)
from ..history_io import load_history, metric_caption, render_history_panel, save_history
from ..image_io import decode_upload_to_gray, gray_to_png_bytes
from ..ui_text import k_reference_caption

_PREVIEW_FACE_W = 200


def _format_milliseconds_display(sec: float) -> str:
    """Display elapsed time in milliseconds."""
    ms = sec * 1000.0
    if ms < 1.0:
        txt = f"{ms:.3f}".rstrip("0").rstrip(".")
        return txt if txt else "0"
    return f"{ms:.3f}"


def render() -> None:
    sb = st.sidebar
    dataset_name = sb.selectbox("数据集", list(DATASET_OPTIONS))
    dim_red = sb.selectbox("降维方式", tuple(DIM_RED_OPTIONS))
    if dim_red == "CNN":
        sb.selectbox(
            "分类器",
            ("欧氏最近邻",),
            index=0,
            disabled=True,
            help="CNN 在嵌入空间做欧氏最近邻；本路线不使用 SVM。",
            key="test_sidebar_clf_cnn",
        )
        classifier_mode = "欧氏最近邻"
    else:
        classifier_mode = sb.selectbox("分类器", ("欧氏最近邻", "SVM"), key="test_sidebar_clf_linear")

    from ..cached_pipeline import cached_preprocessed_split

    d0 = cached_preprocessed_split(dataset_name)
    n_train = len(d0["y_train"])

    pca_variance_threshold: float | None = None
    kpca_energy_threshold: float | None = None
    kpca_kernel = "rbf"
    k_components = PCA_K_DEFAULT

    if dim_red != "CNN":
        _max_k = max_k_for_dataset(dataset_name)
        _k_req = KPCA_K_DEFAULT if dim_red == "KPCA" else PCA_K_DEFAULT
        _k_def = min(_k_req, _max_k)
        k_pick = sb.radio(
            "k 值选取",
            options=["固定规则：η(k)≥0.9 的最小 k", "手动设置 k"],
            help="PCA 与 KPCA 均支持这两种方式。",
        )
        if dim_red == "PCA":
            if k_pick == "固定规则：η(k)≥0.9 的最小 k":
                pca_variance_threshold = PCA_VARIANCE_DEFAULT
                k_components = _max_k
                sb.caption(f"PCA 自动选取最小 k，使 η(k)≥{PCA_VARIANCE_DEFAULT:.2f}。")
            else:
                k_components = sb.slider(
                    "特征维数 k（主成分个数）",
                    min_value=1,
                    max_value=_max_k,
                    value=_k_def,
                    step=1,
                )
        else:
            kpca_kernel = sb.selectbox(
                "KPCA 核函数",
                options=list(KPCA_KERNEL_OPTIONS),
                format_func=lambda k: KPCA_KERNEL_LABELS[k],
            )
            if k_pick == "固定规则：η(k)≥0.9 的最小 k":
                kpca_energy_threshold = PCA_VARIANCE_DEFAULT
                k_components = _max_k
                sb.caption(f"KPCA 自动选取最小 k，使 η(k)≥{PCA_VARIANCE_DEFAULT:.2f}。")
            else:
                k_components = sb.slider(
                    "特征维数 k（主成分个数）",
                    min_value=1,
                    max_value=_max_k,
                    value=_k_def,
                    step=1,
                )
        sb.caption(k_reference_caption(dataset_name, dim_red, classifier_mode))
    else:
        sb.caption(
            "CNN：卷积网络提取嵌入，分类固定为 **嵌入空间欧氏最近邻**；无 PCA/KPCA 的 k。"
            f"首次训练约 {CNN_TRAIN_EPOCHS} epoch。"
        )

    eval_key = (
        dataset_name,
        dim_red,
        classifier_mode,
        k_components,
        pca_variance_threshold,
        kpca_kernel,
        kpca_energy_threshold,
    )
    need_test_metrics = st.session_state.get("test_eval_key") != eval_key or "test_ev" not in st.session_state
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H6",
        location="web_ui/pages/test_page.py:render",
        message="computed need_test_metrics",
        data={
            "need_test_metrics": bool(need_test_metrics),
            "dataset_name": dataset_name,
            "dim_red": dim_red,
            "classifier_mode": classifier_mode,
        },
    )
    # #endregion
    if need_test_metrics:
        st.info(
            "首次打开或侧边栏配置已变更：请先点击 **计算测试集指标**。"
            " Yale B + KPCA 等组合可能耗时很长，期间请查看下方进度条。"
        )
        if not st.button("计算测试集指标", type="primary", key="test_compute_test_metrics"):
            # #region agent log
            debug_log(
                run_id="run-frontend",
                hypothesis_id="H7",
                location="web_ui/pages/test_page.py:render",
                message="waiting for user click on compute metrics button",
                data={},
            )
            # #endregion
            st.stop()
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H8",
            location="web_ui/pages/test_page.py:render",
            message="compute metrics button clicked",
            data={},
        )
        # #endregion
        with st.spinner("正在计算测试集指标…"):
            eval_progress = st.progress(0.0, text="正在计算测试集指标…")
            try:
                def _on_eval_progress(progress: float, text: str) -> None:
                    eval_progress.progress(
                        min(max(float(progress), 0.0), 1.0),
                        text=text,
                    )

                ev = evaluate_configuration(
                    dataset_name,
                    dim_red,
                    classifier_mode,
                    k_components,
                    pca_variance_threshold,
                    kpca_kernel,
                    kpca_energy_threshold,
                    progress_callback=_on_eval_progress,
                )
                eval_progress.progress(1.0, text="评估完成")
            except Exception as exc:  # noqa: BLE001
                eval_progress.empty()
                st.error(f"评估失败：{exc}")
                st.stop()
            eval_progress.empty()
        st.session_state["test_ev"] = ev
        st.session_state["test_eval_key"] = eval_key
        st.rerun()
    else:
        ev = st.session_state["test_ev"]

    model = ev["model"]
    svm_clf = ev["svm_clf"]
    cnn_bundle = ev["cnn_bundle"]
    y_train: list[str] = list(ev["y_train"])
    x_train_raw: list[np.ndarray] = list(ev.get("x_train_raw") or [])

    if dim_red == "CNN":
        if cnn_bundle is None:
            st.error("CNN 状态异常。")
            st.stop()
        x_train_raw = list(cnn_bundle["x_train"])
    else:
        if model is None:
            st.error("模型状态异常。")
            st.stop()

    m1, m2 = st.columns(2)
    m1.metric(
        "第一结果准确率",
        f"{ev['accuracy_neighbor_rank1'] * 100:.2f}%",
        help="第一结果正确数 / 总测试人数。",
    )
    m2.metric(
        "第二结果准确率",
        f"{ev['accuracy_neighbor_rank2'] * 100:.2f}%",
        help="第二结果正确数 / 总测试人数。",
    )
    row_time = st.columns(3)
    row_time[0].metric("训练耗时(ms)", _format_milliseconds_display(float(ev["train_time_sec"])))
    row_time[1].metric("推理总耗时(ms)", _format_milliseconds_display(float(ev["infer_time_sec"])))
    row_time[2].metric("单次推理均值(ms)", f"{ev['infer_time_per_image_sec'] * 1000:.3f}")

    row2 = st.columns(5)
    if ev["pca_cumulative_variance_ratio"] is not None:
        row2[0].metric("PCA 累积方差贡献率", f"{ev['pca_cumulative_variance_ratio']:.4f}")
    else:
        row2[0].metric("PCA 累积方差贡献率", "—")
    if ev["kpca_kernel_energy_ratio"] is not None:
        row2[1].metric("KPCA 核空间能量累积比", f"{ev['kpca_kernel_energy_ratio']:.4f}")
    else:
        row2[1].metric("KPCA 核空间能量累积比", "—")
    row2[2].metric("测试样本数", int(ev["total"]))
    row2[3].metric("第一结果正确数", int(ev["correct_neighbor_rank1"]))
    row2[4].metric("第二结果正确数", int(ev["correct_neighbor_rank2"]))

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
            st.info("当前处于暂停状态，请先点一次「清除」再重新开始检测。")
        else:
            try:
                if query_mode == "自定义上传":
                    if upload is None:
                        st.warning("请选择图片")
                        query_gray = None
                        query_name = "N/A"
                    else:
                        query_gray = decode_upload_to_gray(upload)
                        query_name = upload.name
                else:
                    sample = get_face_sample(dataset_name, selected_subject, int(selected_image_no))
                    query_gray = sample.image
                    query_name = f"{sample.subject_label}_{sample.file_name}"

                if query_gray is None:
                    return

                top2 = top2_nearest_training_samples(
                    model=model,
                    img_gray=query_gray,
                    train_labels=y_train,
                    classifier_mode=classifier_mode,
                    svm_clf=svm_clf,
                    cnn_bundle=cnn_bundle,
                    dim_red=dim_red,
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

                    rows = load_history()
                    rows.append(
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
                    save_history(rows)
            except Exception as exc:  # noqa: BLE001
                st.error(f"检测失败：{exc}")

    st.divider()
    st.subheader("测试结果")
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
            height=260,
            disabled=True,
        )

    left, right = st.columns(2)
    with left:
        st.subheader("左侧：待识别图片")
        if st.session_state.result is not None:
            st.image(gray_to_png_bytes(st.session_state.result["query_gray"]), width=_PREVIEW_FACE_W)
        elif query_mode == "划分内测试集（与训练不重叠）":
            try:
                sample = get_face_sample(dataset_name, selected_subject, int(selected_image_no))
                st.image(gray_to_png_bytes(sample.image), width=_PREVIEW_FACE_W)
            except Exception:
                st.info("测试图预览失败，请重新选择。")
        elif upload is not None:
            try:
                preview = decode_upload_to_gray(upload)
                st.image(gray_to_png_bytes(preview), width=_PREVIEW_FACE_W)
            except Exception:
                st.info("图片预览失败，请重新选择。")
        else:
            st.info("尚未选择图片。")

    with right:
        st.subheader("右侧：识别结果（Top-1 / Top-2）")
        if st.session_state.result is not None:
            r = st.session_state.result
            col_r1, col_r2 = st.columns(2)
            with col_r1:
                st.caption("Top-1")
                st.image(gray_to_png_bytes(r["match_top1_gray"]), width=_PREVIEW_FACE_W)
            with col_r2:
                st.caption("Top-2")
                st.image(gray_to_png_bytes(r["match_top2_gray"]), width=_PREVIEW_FACE_W)
        else:
            st.info("暂无匹配结果。")

    st.subheader("检测结果")
    if st.session_state.result is None:
        st.info("暂无结果。点击「开始检测」后显示。")
    else:
        r = st.session_state.result
        cap = metric_caption(r["metric_kind"])
        st.write(f"Top-1 身份：{r['top1_name']}，{cap}：{r['top1_metric_value']:.6f}")
        st.write(f"Top-2 身份：{r['top2_name']}，{cap}：{r['top2_metric_value']:.6f}")

    render_history_panel(st.session_state.show_history)
