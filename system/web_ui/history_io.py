from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .constants import HISTORY_PATH


def ensure_history_file(path: Path | None = None) -> None:
    p = path or HISTORY_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text("[]", encoding="utf-8")


def load_history(path: Path | None = None) -> list[dict[str, Any]]:
    ensure_history_file(path)
    p = path or HISTORY_PATH
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except Exception:
        pass
    return []


def save_history(rows: list[dict[str, Any]], path: Path | None = None) -> None:
    ensure_history_file(path)
    p = path or HISTORY_PATH
    p.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


def append_history_row(row: dict[str, Any], path: Path | None = None) -> None:
    rows = load_history(path)
    rows.append(row)
    save_history(rows, path)


def metric_caption(kind: str) -> str:
    if kind == "distance":
        return "距离"
    if kind == "prob":
        return "softmax 概率"
    return "决策函数得分"


def render_history_panel(show_history: bool, path: Path | None = None) -> None:
    import streamlit as st

    if not show_history:
        return
    rows = load_history(path)
    st.subheader("历史记录")
    if not rows:
        st.info("当前没有历史记录。")
        return
    for i, row in enumerate(reversed(rows[-20:]), start=1):
        k1 = row.get("metric_kind", "distance")
        cap = metric_caption(k1)
        v1 = float(row.get("top1_metric_value", row.get("top1_distance", 0.0)))
        v2 = float(row.get("top2_metric_value", row.get("top2_distance", 0.0)))
        t = row.get("time", "")
        st.write(
            f"{i}. {t} | query={row['query_name']} | "
            f"top1={row['top1_name']}({cap}={v1:.6f}) | "
            f"top2={row['top2_name']}({cap}={v2:.6f})"
        )
