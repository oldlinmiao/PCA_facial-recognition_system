"""
毕业论文 12 张核心图表：预计算并写入仓库根目录 `cache/thesis_figures/`。

用法（在 `system` 目录）：
    python precompute_thesis_figures.py

依赖：`web_ui.cached_pipeline._evaluate_core`（与网页评测一致）。
"""

from __future__ import annotations

import argparse
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# -----------------------------------------------------------------------------
# 路径：保证可从 system/ 直接运行
# -----------------------------------------------------------------------------
_SYSTEM_DIR = Path(__file__).resolve().parent
if str(_SYSTEM_DIR) not in sys.path:
    sys.path.insert(0, str(_SYSTEM_DIR))


def main() -> None:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="预计算毕业论文 12 张对比图")
    parser.add_argument("--dpi", type=int, default=140, help="导出 PNG 分辨率（默认 140）")
    args = parser.parse_args()

    try:
        _run_precompute(args)
    except KeyboardInterrupt:
        print("\n已中断。", flush=True)
        raise SystemExit(130) from None
    except Exception as exc:
        print("\n[失败] 预计算中止：", exc, flush=True)
        traceback.print_exc()
        print(
            "请确认：① 在仓库根的 `data/` 下已按项目约定放好 ORL / Yale / Yale B / AR；"
            "② 当前终端工作目录为 `system/`；③ 已安装 torch（CNN）与依赖。",
            flush=True,
        )
        raise SystemExit(1) from exc


def _run_precompute(args: argparse.Namespace) -> None:
    from web_ui.cached_pipeline import _evaluate_core, max_k_for_dataset
    from web_ui.constants import THESIS_FIGURES_DIR
    from web_ui.thesis_figures_build import (
        build_accuracy_comparison,
        build_classifier_comparison,
        build_confusion_matrix_fig,
        build_kernel_comparison,
        build_k_sensitivity,
        build_time_efficiency,
        build_traditional_vs_cnn_radar,
        write_manifest,
    )
    from web_ui.thesis_figures_spec import (
        ACC_BAR_MODELS,
        CLASSIFIER_COMPARE_SLUGS,
        FOUR_DATASETS,
        KERNEL_COMPARE_DATASET,
        KERNEL_COMPARE_KERNELS,
        KERNEL_COMPARE_KS,
        K_SENSITIVITY_DATASETS,
        K_SENSITIVITY_GRID,
        K_SENSITIVITY_MODELS,
        DATASET_SLUG,
        THESIS_GALLERY_ROWS,
        THESIS_MANIFEST_NAME,
        TIME_EFFICIENCY_DATASET,
        TIME_EFFICIENCY_K,
        frozen_k_for_dataset,
    )

    out_dir = THESIS_FIGURES_DIR.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"输出目录：{out_dir}", flush=True)

    def k_eff(ds: str, k: int) -> int:
        return max(1, min(int(k), max_k_for_dataset(ds)))

    def run_eval(
        ds: str,
        dim_red: str,
        clf: str,
        k: int,
        ker: str = "rbf",
    ) -> dict:
        kk = k_eff(ds, k) if dim_red != "CNN" else max(1, int(k))
        return _evaluate_core(ds, dim_red, clf, kk, None, ker)

    t0 = time.perf_counter()
    manifest_figures: list[dict[str, str]] = []

    # ----- 图 1-4 -----
    for ds in FOUR_DATASETS:
        slug = DATASET_SLUG[ds]
        k_show = frozen_k_for_dataset(ds)
        accs: list[float] = []
        for m in ACC_BAR_MODELS:
            if m["short"] == "CNN":
                r = run_eval(ds, m["dim_red"], m["classifier_mode"], 40, m["kpca_kernel"])
            else:
                r = run_eval(ds, m["dim_red"], m["classifier_mode"], k_show, m["kpca_kernel"])
            accs.append(float(r["accuracy"]) * 100.0)
        fp = out_dir / f"{slug}_accuracy_comparison.png"
        build_accuracy_comparison(
            fp,
            dataset_cn=slug,
            k_display=k_show,
            accuracies=accs,
            dpi=args.dpi,
        )
        manifest_figures.append({"file": fp.name, "kind": "accuracy_bar", "dataset": ds})

    # ----- 图 5-6 -----
    k_list = list(K_SENSITIVITY_GRID)
    for ds, slug, k_star in K_SENSITIVITY_DATASETS:
        curves: dict[str, list[float]] = {m["short"]: [] for m in K_SENSITIVITY_MODELS}
        for kv in k_list:
            kk = k_eff(ds, kv)
            for m in K_SENSITIVITY_MODELS:
                r = run_eval(ds, m["dim_red"], m["classifier_mode"], kk, m["kpca_kernel"])
                curves[m["short"]].append(float(r["accuracy"]) * 100.0)
        fp = out_dir / f"{slug}_k_sensitivity.png"
        title_ds = "YaleB" if ds == "Yale B" else ds
        build_k_sensitivity(
            fp,
            dataset_cn=title_ds,
            k_grid=k_list,
            curves=curves,
            chosen_k=k_star,
            dpi=args.dpi,
        )
        manifest_figures.append({"file": fp.name, "kind": "k_sensitivity", "dataset": ds})

    # ----- 图 7 -----
    ds_yb = KERNEL_COMPARE_DATASET
    acc_mat: list[list[float]] = []
    for kv in KERNEL_COMPARE_KS:
        row = []
        kk = k_eff(ds_yb, kv)
        for _lab, ker_key, _c in KERNEL_COMPARE_KERNELS:
            r = run_eval(ds_yb, "KPCA", "SVM", kk, ker_key)
            row.append(float(r["accuracy"]) * 100.0)
        acc_mat.append(row)
    fp7 = out_dir / "YaleB_kernel_comparison.png"
    build_kernel_comparison(
        fp7,
        kernel_labels=[x[0] for x in KERNEL_COMPARE_KERNELS],
        k_values=list(KERNEL_COMPARE_KS),
        acc_matrix=acc_mat,
        kernel_colors=[x[2] for x in KERNEL_COMPARE_KERNELS],
        dpi=args.dpi,
    )
    manifest_figures.append({"file": fp7.name, "kind": "kernel_compare"})

    # ----- 图 8-9 -----
    for ds, slug in CLASSIFIER_COMPARE_SLUGS:
        kb = frozen_k_for_dataset(ds)
        r_p_ed = run_eval(ds, "PCA", "欧氏最近邻", kb, "rbf")
        r_p_sv = run_eval(ds, "PCA", "SVM", kb, "rbf")
        r_k_ed = run_eval(ds, "KPCA", "欧氏最近邻", kb, "rbf")
        r_k_sv = run_eval(ds, "KPCA", "SVM", kb, "rbf")
        fp = out_dir / f"{slug}_classifier_comparison.png"
        build_classifier_comparison(
            fp,
            dataset_cn=ds,
            acc_pca_ed=float(r_p_ed["accuracy"]) * 100,
            acc_pca_svm=float(r_p_sv["accuracy"]) * 100,
            acc_k_ed=float(r_k_ed["accuracy"]) * 100,
            acc_k_svm=float(r_k_sv["accuracy"]) * 100,
            dpi=args.dpi,
        )
        manifest_figures.append({"file": fp.name, "kind": "classifier_compare", "dataset": ds})

    # ----- 图 10 雷达 -----
    trad_acc: list[float] = []
    trad_train: list[float] = []
    trad_infer_pi: list[float] = []
    trad_f1: list[float] = []
    cnn_acc: list[float] = []
    cnn_train: list[float] = []
    cnn_infer_pi: list[float] = []
    cnn_f1: list[float] = []
    for ds in FOUR_DATASETS:
        kb = frozen_k_for_dataset(ds)
        rt = run_eval(ds, "KPCA", "SVM", kb, "rbf")
        rc = run_eval(ds, "CNN", "欧氏最近邻", 40, "rbf")
        trad_acc.append(float(rt["accuracy"]))
        trad_train.append(float(rt["train_time_sec"]))
        trad_infer_pi.append(float(rt["infer_time_per_image_sec"]))
        trad_f1.append(float(rt["macro_f1"]))
        cnn_acc.append(float(rc["accuracy"]))
        cnn_train.append(float(rc["train_time_sec"]))
        cnn_infer_pi.append(float(rc["infer_time_per_image_sec"]))
        cnn_f1.append(float(rc["macro_f1"]))

    mean = lambda xs: float(sum(xs) / max(len(xs), 1))
    acc_t, acc_c = mean(trad_acc) * 100, mean(cnn_acc) * 100
    tr_t, tr_c = mean(trad_train), mean(cnn_train)
    inf_t, inf_c = mean(trad_infer_pi), mean(cnn_infer_pi)
    f1_t, f1_c = mean(trad_f1) * 100, mean(cnn_f1) * 100

    def norm_speed_pair(a: float, b: float) -> tuple[float, float]:
        lo = min(a, b)
        hi = max(a, b)
        if hi <= 0:
            return 50.0, 50.0
        return 100.0 * lo / max(a, 1e-9), 100.0 * lo / max(b, 1e-9)

    st_trad, st_cnn = norm_speed_pair(tr_t, tr_c)
    si_trad, si_cnn = norm_speed_pair(inf_t, inf_c)

    interp_trad, interp_cnn = 88.0, 28.0
    axes_cn = ["准确率", "训练速度", "推理速度", "可解释性", "小样本适应性"]
    trad_radar = [acc_t, st_trad, si_trad, interp_trad, f1_t]
    cnn_radar = [acc_c, st_cnn, si_cnn, interp_cnn, f1_c]

    fp10 = out_dir / "traditional_vs_cnn_radar.png"
    build_traditional_vs_cnn_radar(
        fp10,
        axes_labels=axes_cn,
        trad_values_0_100=trad_radar,
        cnn_values_0_100=cnn_radar,
        dpi=args.dpi,
    )
    manifest_figures.append({"file": fp10.name, "kind": "radar"})

    # ----- 图 11：选更难数据集 -----
    kb_yb = frozen_k_for_dataset("Yale B")
    kb_ar = frozen_k_for_dataset("AR")
    r_yb = run_eval("Yale B", "KPCA", "SVM", kb_yb, "rbf")
    r_ar = run_eval("AR", "KPCA", "SVM", kb_ar, "rbf")
    if float(r_yb["accuracy"]) <= float(r_ar["accuracy"]):
        cm_ds, cm_cn = "Yale B", "Yale B"
        r_cm = r_yb
    else:
        cm_ds, cm_cn = "AR", "AR"
        r_cm = r_ar
    cm = np.asarray(r_cm["confusion_matrix"], dtype=float)
    labels = list(r_cm["confusion_labels"])
    fp11 = out_dir / "confusion_matrix.png"
    build_confusion_matrix_fig(fp11, dataset_cn=cm_cn, cm_counts=cm, labels=labels, dpi=args.dpi)
    manifest_figures.append({"file": fp11.name, "kind": "confusion", "dataset": cm_ds})

    # ----- 图 12 -----
    ds_te = TIME_EFFICIENCY_DATASET
    kk_te = k_eff(ds_te, TIME_EFFICIENCY_K)
    r_ed = run_eval(ds_te, "PCA", "欧氏最近邻", kk_te, "rbf")
    r_sv = run_eval(ds_te, "PCA", "SVM", kk_te, "rbf")
    r_ks = run_eval(ds_te, "KPCA", "SVM", kk_te, "rbf")
    r_cn = run_eval(ds_te, "CNN", "欧氏最近邻", 40, "rbf")
    cats = ["PCA+ED", "PCA+SVM", "KPCA-RBF+SVM", "CNN训练", "CNN推理"]
    cnn_train_ms = float(r_cn["train_time_sec"]) * 1000
    cnn_infer_ms = float(r_cn["infer_time_per_image_sec"]) * 1000
    z = 0.0
    train_ms = [
        float(r_ed["train_time_sec"]) * 1000,
        float(r_sv["train_time_sec"]) * 1000,
        float(r_ks["train_time_sec"]) * 1000,
        cnn_train_ms,
        z,
    ]
    infer_ms = [
        float(r_ed["infer_time_per_image_sec"]) * 1000,
        float(r_sv["infer_time_per_image_sec"]) * 1000,
        float(r_ks["infer_time_per_image_sec"]) * 1000,
        z,
        cnn_infer_ms,
    ]
    ann_tr = [
        f"{train_ms[0]:.1f}",
        f"{train_ms[1]:.1f}",
        f"{train_ms[2]:.1f}",
        f"{train_ms[3]:.1f}",
        "—",
    ]
    ann_inf = [
        f"{infer_ms[0]:.1f}",
        f"{infer_ms[1]:.1f}",
        f"{infer_ms[2]:.1f}",
        "—",
        f"{infer_ms[4]:.1f}",
    ]
    fp12 = out_dir / "time_efficiency.png"
    build_time_efficiency(
        fp12,
        categories=cats,
        train_ms=train_ms,
        infer_ms=infer_ms,
        annot_train=ann_tr,
        annot_infer=ann_inf,
        dpi=args.dpi,
    )
    manifest_figures.append({"file": fp12.name, "kind": "time_efficiency"})

    elapsed = time.perf_counter() - t0
    total_bytes = sum((out_dir / row["file"]).stat().st_size for row in THESIS_GALLERY_ROWS if (out_dir / row["file"]).exists())

    manifest = {
        "version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "output_dir": str(out_dir),
        "elapsed_sec": round(elapsed, 2),
        "total_png_bytes": total_bytes,
        "dpi": args.dpi,
        "figures": manifest_figures,
        "gallery": THESIS_GALLERY_ROWS,
    }
    write_manifest(out_dir / THESIS_MANIFEST_NAME, manifest)

    print(f"完成：12 张图已写入 {out_dir}", flush=True)
    print(f"清单：{out_dir / THESIS_MANIFEST_NAME}", flush=True)
    print(f"总 PNG 体积约 {total_bytes / 1024 / 1024:.2f} MB，耗时 {elapsed:.1f}s", flush=True)


if __name__ == "__main__":
    main()
