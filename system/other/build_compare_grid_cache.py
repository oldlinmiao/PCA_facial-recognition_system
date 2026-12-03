"""
一次性生成对比报告用缓存：`history/compare_grid_cache.json`
固定 k 网格 10..120 步长 10 × 数据集 × 预设模型。

写入 JSON 后会自动尝试生成「全选模型」折线图 PNG → `history/compare_line_pngs/`。

用法（在 `system` 目录下）：
    python build_compare_grid_cache.py                  # 四数据集 + 含 CNN（最慢）
    python build_compare_grid_cache.py --quick          # 仅 ORL + 含 CNN（仍较快）
    python build_compare_grid_cache.py --precompute-all-pngs   # JSON 出来后离线生成全部「模型子集×指标×数据集」PNG（数量多、耗时长）
"""

from __future__ import annotations

import argparse
import sys

import pandas as pd


def _coerce_compare_metrics(df: pd.DataFrame) -> pd.DataFrame:
    cols = (
        "accuracy",
        "macro_f1",
        "train_time_sec",
        "infer_time_sec",
        "infer_time_per_image_sec",
        "pca_cumulative_variance_ratio",
        "kpca_kernel_energy_ratio",
    )
    out = df.copy()
    for col in cols:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    if "error" not in out.columns:
        out["error"] = None
    return out


def main() -> None:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="生成 compare_grid_cache.json")
    parser.add_argument(
        "--quick",
        action="store_true",
        help="仅 ORL 数据集（仍包含 CNN 一条曲线；比四数据集全量少得多）",
    )
    parser.add_argument(
        "--precompute-all-pngs",
        action="store_true",
        help="在 JSON 写入并同步「全选模型」PNG 之后，再离线生成所有模型非空子集 × 指标 × 数据集的 PNG（耗时很长）",
    )
    parser.add_argument(
        "--no-sync-png",
        action="store_true",
        help="仅写 JSON，不写「全选模型」折线图 PNG",
    )
    args = parser.parse_args()

    from test_datasets.unified_face_data import DATASET_OPTIONS

    from web_ui.compare_grid_cache import build_compare_grid_rows, save_compare_grid_cache
    from web_ui.compare_line_png import precompute_all_label_subsets

    if args.quick:
        ds: tuple[str, ...] = ("ORL",)
        include_cnn = True
        print("快速模式：仅 ORL（含 KPCA 三核 + CNN）…", flush=True)
    else:
        ds = DATASET_OPTIONS
        include_cnn = True
        print("完整模式：全部数据集 + CNN（耗时取决于本机与数据）…", flush=True)

    rows = build_compare_grid_rows(
        datasets=ds,
        include_cnn=include_cnn,
        on_progress=lambda done, total: print(f"  进度 {done}/{total}", flush=True),
    )
    save_compare_grid_cache(rows, sync_line_pngs=not args.no_sync_png)
    print(f"已写入 {len(rows)} 条记录 → history/compare_grid_cache.json", flush=True)

    if args.precompute_all_pngs:
        df = _coerce_compare_metrics(pd.DataFrame(rows))
        print("预生成全部模型子集折线图 PNG（耗时很长）…", flush=True)

        def _cb(done: int, total: int) -> None:
            if done == 1 or done == total or done % 500 == 0:
                print(f"  PNG 进度 {done}/{total}", flush=True)

        n_w, n_ex, n_bad = precompute_all_label_subsets(df, on_progress=_cb)
        print(
            f"PNG：新写入 {n_w}，已存在跳过 {n_ex}，无曲线跳过 {n_bad}。",
            flush=True,
        )


if __name__ == "__main__":
    main()
