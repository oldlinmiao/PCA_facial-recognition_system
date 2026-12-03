from __future__ import annotations

import sys
from typing import Any, TextIO

from test_datasets.ORL_dataset.orl_data import (
    build_orl_data_by_person,
    build_fixed_split,
    get_dataset_summary,
    get_orl_face_image,
    resolve_orl_root,
)
from test_datasets.unified_face_data import test_images_per_subject
from inference import evaluate_predictions, match_face_identity
from preprocess import preprocess_batch
from PCA import extract_pca_features


def run_v1_pipeline(*, stream: TextIO | None = None) -> dict[str, Any]:
    """
    ORL 固定划分下的全量测试流程。默认 stream 为 stdout；
    传入 StringIO 可在网页中收集同款日志，传入 devnull 可静默运行。
    """
    out = stream if stream is not None else sys.stdout
    orl_root = resolve_orl_root()
    summary = get_dataset_summary(orl_root)
    print(f"[信息] ORL 数据集：人数={summary['subjects']}，图像总数={summary['images']}", file=out)

    # Demonstrate requested access style:
    # - all images of first subject (s1)
    # - third image of second subject (s2)
    orl_data_by_person = build_orl_data_by_person(orl_root)
    s1_images = orl_data_by_person["s1"]
    s2_img3 = get_orl_face_image(orl_data_by_person, "s2", 3)
    print(f"[信息] s1 的图像数量={len(s1_images)}", file=out)
    print(f"[信息] s2 的第3张图像尺寸={s2_img3.shape}", file=out)

    t_test = test_images_per_subject("ORL")
    x_train, y_train, x_test, y_test = build_fixed_split(orl_root, test_per_subject=t_test)
    x_train_p = preprocess_batch(x_train, size=(64, 64), equalize_hist=True)
    x_test_p = preprocess_batch(x_test, size=(64, 64), equalize_hist=True)
    print(
        f"[信息] 固定划分完成：训练集={len(x_train_p)}（每人除最后{t_test}张外），"
        f"测试集={len(x_test_p)}（每人最后{t_test}张）",
        file=out,
    )

    model = extract_pca_features(x_train_p, y_train, k=40, verbose=True, log_stream=out)
    print(f"[信息] PCA 训练完成：主成分数 k={model.n_components}", file=out)

    y_pred = []
    for idx, img in enumerate(x_test_p):
        pred, dist = match_face_identity(model, img)
        y_pred.append(pred)
        print(
            f"[测试 {idx:03d}] 真实={y_test[idx]}，预测={pred}，距离={dist:.6f}",
            file=out,
        )

    metrics = evaluate_predictions(y_test, y_pred)
    print(
        f"[结果] 总样本={metrics['total']}，预测正确={metrics['correct']}，"
        f"准确率={metrics['accuracy']:.4f}",
        file=out,
    )
    return metrics


if __name__ == "__main__":
    run_v1_pipeline()
