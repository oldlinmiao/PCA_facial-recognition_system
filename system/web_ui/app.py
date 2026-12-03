from __future__ import annotations

import streamlit as st

from debug_log import debug_log
from .constants import SUBTITLE
from .pages import test_page
from .ui_style import configure_matplotlib_chinese, inject_compact_theme


def main() -> None:
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H3",
        location="web_ui/app.py:main",
        message="app.main entered",
        data={},
    )
    # #endregion
    st.set_page_config(page_title="PCA Face Recognizer", layout="wide")
    configure_matplotlib_chinese()
    inject_compact_theme()
    st.markdown(
        f"""
<div style="margin-bottom: 0.2rem;">
  <h1 style="font-size: 2.3rem; font-weight: 700; margin: 0;">{SUBTITLE}</h1>
</div>
""",
        unsafe_allow_html=True,
    )
    try:
        test_page.render()
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H4",
            location="web_ui/app.py:main",
            message="test_page.render returned",
            data={},
        )
        # #endregion
    except Exception as exc:  # noqa: BLE001
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H5",
            location="web_ui/app.py:main",
            message="test_page.render raised",
            data={"exc_type": type(exc).__name__, "exc": str(exc)[:500]},
        )
        # #endregion
        raise


if __name__ == "__main__":
    main()
