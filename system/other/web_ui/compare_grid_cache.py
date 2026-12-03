from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from test_datasets.unified_face_data import DATASET_OPTIONS

from .cached_pipeline import evaluate_configuration, max_k_for_dataset
from .compare_presets import COMPARE_GRID_K_REQUESTED, COMPARE_PRESETS
from .constants import COMPARE_GRID_CACHE_PATH


def _row_from_ev(
    dataset: str,
    config_label: str,
    k_requested: int | None,
    ev: dict[str, Any],
) -> dict[str, Any]:
    return {
        "dataset": dataset,
        "config": config_label,
        "k_requested": k_requested,
        "k_effective": int(ev.get("effective_k") or k_requested or 0),
        "accuracy": float(ev["accuracy"]),
        "macro_f1": float(ev["macro_f1"]),
        "train_time_sec": float(ev["train_time_sec"]),
        "infer_time_sec": float(ev["infer_time_sec"]),
        "infer_time_per_image_sec": float(ev["infer_time_per_image_sec"]),
        "pca_cumulative_variance_ratio": ev.get("pca_cumulative_variance_ratio"),
        "kpca_kernel_energy_ratio": ev.get("kpca_kernel_energy_ratio"),
        "error": None,
    }


def _error_row(
    dataset: str,
    config_label: str,
    k_requested: int | None,
    exc: BaseException,
) -> dict[str, Any]:
    return {
        "dataset": dataset,
        "config": config_label,
        "k_requested": k_requested,
        "k_effective": int(k_requested or 0),
        "accuracy": None,
        "macro_f1": None,
        "train_time_sec": None,
        "infer_time_sec": None,
        "infer_time_per_image_sec": None,
        "pca_cumulative_variance_ratio": None,
        "kpca_kernel_energy_ratio": None,
        "error": str(exc),
    }


def _count_runs(datasets: tuple[str, ...], *, include_cnn: bool) -> int:
    presets = (
        COMPARE_PRESETS
        if include_cnn
        else [p for p in COMPARE_PRESETS if p["dim_red"] != "CNN"]
    )
    n = 0
    for ds in datasets:
        mk = max(1, max_k_for_dataset(ds))
        for p in presets:
            if p["dim_red"] == "CNN":
                n += 1
                continue
            for k_req in COMPARE_GRID_K_REQUESTED:
                k_use = min(int(k_req), mk)
                if k_use >= 1:
                    n += 1
    return n


def build_compare_grid_rows(
    *,
    on_progress: Callable[[int, int], None] | None = None,
    datasets: tuple[str, ...] | None = None,
    include_cnn: bool = True,
) -> list[dict[str, Any]]:
    """跑完全部网格（离线脚本或页面内一次性生成）。不含 Streamlit。"""
    ds_list = datasets if datasets is not None else DATASET_OPTIONS
    presets = (
        COMPARE_PRESETS
        if include_cnn
        else [p for p in COMPARE_PRESETS if p["dim_red"] != "CNN"]
    )
    rows: list[dict[str, Any]] = []
    total = _count_runs(ds_list, include_cnn=include_cnn)
    done = 0

    for ds in ds_list:
        mk = max(1, max_k_for_dataset(ds))
        for p in presets:
            if p["dim_red"] == "CNN":
                try:
                    ev = evaluate_configuration(
                        ds,
                        p["dim_red"],
                        p["classifier_mode"],
                        40,
                        None,
                        str(p["kpca_kernel"]),
                    )
                    rows.append(_row_from_ev(ds, p["label"], None, ev))
                except Exception as exc:  # noqa: BLE001
                    rows.append(_error_row(ds, p["label"], None, exc))
                done += 1
                if on_progress:
                    on_progress(done, total)
                continue

            for k_req in COMPARE_GRID_K_REQUESTED:
                k_use = min(int(k_req), mk)
                if k_use < 1:
                    continue
                try:
                    ev = evaluate_configuration(
                        ds,
                        p["dim_red"],
                        p["classifier_mode"],
                        k_use,
                        None,
                        str(p["kpca_kernel"]),
                    )
                    rows.append(_row_from_ev(ds, p["label"], int(k_req), ev))
                except Exception as exc:  # noqa: BLE001
                    rows.append(_error_row(ds, p["label"], int(k_req), exc))
                done += 1
                if on_progress:
                    on_progress(done, total)

    return rows


def ensure_compare_cache_dir(path: Path | None = None) -> None:
    p = path or COMPARE_GRID_CACHE_PATH
    p.parent.mkdir(parents=True, exist_ok=True)


def upsert_compare_grid_rows(
    *,
    datasets: tuple[str, ...],
    existing_rows: list[dict[str, Any]] | None = None,
    path: Path | None = None,
    include_cnn: bool = True,
    on_progress: Callable[[int, int], None] | None = None,
) -> list[dict[str, Any]]:
    """替换指定数据集在缓存中的全部行，再写入新跑出来的网格结果（保留其它数据集）。"""
    p = path or COMPARE_GRID_CACHE_PATH
    ds_set = set(datasets)
    base = existing_rows
    if base is None:
        cur = load_compare_grid_cache(p)
        base = list(cur["rows"]) if cur and isinstance(cur.get("rows"), list) else []
    kept = [r for r in base if r.get("dataset") not in ds_set]
    fresh = build_compare_grid_rows(
        datasets=datasets,
        include_cnn=include_cnn,
        on_progress=on_progress,
    )
    return kept + fresh


def save_compare_grid_cache(
    rows: list[dict[str, Any]],
    path: Path | None = None,
    *,
    sync_line_pngs: bool = True,
) -> None:
    ensure_compare_cache_dir(path)
    p = path or COMPARE_GRID_CACHE_PATH
    payload = {
        "version": 1,
        "k_grid_requested": list(COMPARE_GRID_K_REQUESTED),
        "rows": rows,
    }
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if sync_line_pngs:
        try:
            import pandas as pd

            from .compare_line_png import coerce_compare_metrics_for_plots, precompute_full_preset_pngs, warn_png_sync_failed

            df = coerce_compare_metrics_for_plots(pd.DataFrame(rows))
            precompute_full_preset_pngs(df)
        except Exception as exc:  # noqa: BLE001
            warn_png_sync_failed(exc)


def load_compare_grid_cache(path: Path | None = None) -> dict[str, Any] | None:
    p = path or COMPARE_GRID_CACHE_PATH
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("rows"), list):
            return data
    except Exception:
        pass
    return None
