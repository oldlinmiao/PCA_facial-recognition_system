from __future__ import annotations

from test_datasets.unified_face_data import (
    LARGE_DATASET_IMAGE_THRESHOLD,
    get_dataset_summary,
    test_images_per_subject,
)


def split_line_for_caption(dataset: str) -> str:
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


def k_reference_caption(dataset: str, dim_red: str, classifier_mode: str) -> str:
    if dataset == "ORL" and dim_red == "KPCA" and classifier_mode == "SVM":
        return (
            "扫参参考（ORL+KPCA+线性 SVM，`system/kpca_svm_k_sweep.py`，与本页相同固定划分）："
            "k≈46～60 时常较高（约 87.5%）；k=40 约 82.5%。"
            "可滑动 k 对照上方准确率。"
        )
    if dataset == "ORL" and dim_red == "KPCA":
        return (
            "KPCA 的 k 为核空间主成分个数；改变 k 会改变投影子空间，通常影响准确率。"
            "若选 SVM，可参考上述脚本中的 k 区间与准确率。"
        )
    return (
        "本数据集/分类器组合未预置完整扫参表；"
        "k 为主成分个数，改变 k 一般会改变投影子空间与上方准确率，请以页面指标为准。"
    )
