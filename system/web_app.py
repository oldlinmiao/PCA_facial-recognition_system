from __future__ import annotations

"""
Streamlit 入口：逻辑已拆至 `system/web_ui/`（按页面与流水线模块组织）。
启动方式不变：`python start.py --mode frontend` 或在本目录下 `streamlit run web_app.py`。
"""

from web_ui.app import main

if __name__ == "__main__":
    main()
