from __future__ import annotations

"""界面紧凑样式与 Matplotlib 中文显示（避免坐标轴标签方块乱码）。"""

import streamlit as st


def configure_matplotlib_chinese() -> None:
    """优先使用系统里的黑体/雅黑等，保证「真实」「预测」等中文正常渲染。"""
    import matplotlib as mpl
    import matplotlib.font_manager as fm
    import matplotlib.pyplot as plt

    mpl.rcParams["axes.unicode_minus"] = False

    preferred_names = (
        "Microsoft YaHei",
        "Microsoft YaHei UI",
        "SimHei",
        "PingFang SC",
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "STHeiti",
    )
    found: list[str] = []
    for name in preferred_names:
        try:
            path = fm.findfont(fm.FontProperties(family=name), fallback_to_default=False)
        except TypeError:
            path = fm.findfont(fm.FontProperties(family=name))
        except Exception:
            path = ""
        if path and "dejavu" not in path.lower():
            found.append(name)
            break

    if not found:
        for f in fm.fontManager.ttflist:
            n = f.name
            if any(k in n for k in ("YaHei", "SimHei", "PingFang", "Heiti", "Noto Sans CJK", "Songti")):
                found.append(n)
                break

    if found:
        plt.rcParams["font.family"] = ["sans-serif"]
        plt.rcParams["font.sans-serif"] = found + ["DejaVu Sans"]

    plt.rcParams["font.size"] = 9
    plt.rcParams["axes.titlesize"] = 10
    plt.rcParams["axes.labelsize"] = 9
    plt.rcParams["legend.fontsize"] = 8
    plt.rcParams["xtick.labelsize"] = 7
    plt.rcParams["ytick.labelsize"] = 7
    plt.rcParams["figure.dpi"] = 96


def inject_compact_theme() -> None:
    """全局略缩小字号与表格/图表区域观感（Streamlit 组件）。"""
    st.markdown(
        """
<style>
  .block-container {
    padding-top: 0.75rem !important;
    padding-bottom: 1rem !important;
    max-width: 1100px;
  }
  h1 { font-size: 1.45rem !important; font-weight: 600 !important; }
  h2 { font-size: 1.12rem !important; font-weight: 600 !important; }
  h3 { font-size: 1rem !important; font-weight: 600 !important; }
  .stMarkdown p, .stMarkdown li { font-size: 0.86rem; line-height: 1.45; }
  [data-testid="stCaption"] { font-size: 0.74rem !important; }
  [data-testid="stMetricValue"] { font-size: 0.95rem !important; }
  [data-testid="stMetricLabel"] div {
    font-size: 0.68rem !important;
    white-space: normal !important;
  }
  [data-testid="stRadio"] label, [data-testid="stRadio"] div { font-size: 0.82rem !important; }
  [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] label { font-size: 0.82rem !important; }
  [data-testid="stSidebar"] .stSlider label { font-size: 0.78rem !important; }
  div[data-testid="stDataFrame"] { font-size: 0.76rem !important; }
  div[data-testid="column"] .stImage img { max-width: 100%; }
  .stTextArea textarea { font-size: 0.78rem !important; min-height: 120px; }
  button { font-size: 0.82rem !important; }
</style>
""",
        unsafe_allow_html=True,
    )


def figure_confusion_matrix(n_labels: int) -> tuple[float, float]:
    """混淆矩阵图尺寸上限缩小，类多时略放大。"""
    w = min(8.5, 3.2 + n_labels * 0.11)
    h = min(7.0, 3.0 + n_labels * 0.11)
    return (max(3.8, w), max(3.6, h))


def figure_compare_line(*, overlay: bool) -> tuple[float, float]:
    # 略增宽度，便于图例放在坐标轴外侧且不挤占曲线区
    return (7.5, 3.2) if overlay else (7.0, 3.0)
