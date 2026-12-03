"""
一次性脚本：ORL 固定划分下扫描 KPCA+线性 SVM 的准确率随 k 的变化。
运行：在 system 目录下 python kpca_svm_k_sweep.py
"""
from __future__ import annotations

from preprocess import normalize_face_image
from test_datasets.ORL_dataset.orl_data import build_fixed_split, resolve_orl_root
from test_datasets.unified_face_data import test_images_per_subject
from KPCA import extract_kpca_features, project_kpca
from SVM import fit_linear_svm
from inference import evaluate_predictions


def main() -> None:
    orl_root = resolve_orl_root()
    t = test_images_per_subject("ORL")
    x_train, y_train, x_test, y_test = build_fixed_split(orl_root, test_per_subject=t)
    x_train_p = [normalize_face_image(img, size=(64, 64), equalize_hist=True) for img in x_train]
    x_test_p = [normalize_face_image(img, size=(64, 64), equalize_hist=True) for img in x_test]

    n_train = len(x_train_p)
    max_k = n_train - 1
    print(f"训练样本 n={n_train}，k 最大可取 {max_k}，测试样本={len(x_test_p)}")

    best_acc = -1.0
    best_k = -1
    best_nc = -1
    above_95: list[tuple[int, float]] = []

    # 先粗扫 5 步长，再在最优附近细扫（可选）
    for k in range(5, max_k + 1, 5):
        model = extract_kpca_features(
            x_train_p, y_train, k=k, kernel="rbf", gamma=None
        )
        clf = fit_linear_svm(model, y_train)
        y_pred: list[str] = []
        for img in x_test_p:
            q = project_kpca(model, img)
            y_pred.append(str(clf.predict(q.reshape(1, -1))[0]))
        m = evaluate_predictions(y_test, y_pred)
        acc = float(m["accuracy"])
        nc = model.n_components
        if acc > best_acc + 1e-9 or (abs(acc - best_acc) < 1e-9 and k < best_k):
            best_acc = acc
            best_k = k
            best_nc = nc
        if acc >= 0.95:
            above_95.append((k, acc))
        print(f"k_req={k:3d} n_comp={nc:3d} accuracy={acc * 100:.2f}%")

    print("---")
    print(
        f"最高准确率: {best_acc * 100:.2f}%  (请求 k={best_k}, 实际主成分数 n_components={best_nc})"
    )
    if above_95:
        print(f"达到 >=95% 的 k 请求值: {[t[0] for t in above_95]}")
    else:
        print("本次扫描：没有任何 k 使准确率 >= 95%（ORL 固定划分、RBF 默认 gamma、线性 SVM）。")
        print("提示：在 k≈46～60 区间往往较高；细扫见同目录下说明或自行将本脚本 step 改为 1。")


if __name__ == "__main__":
    main()
