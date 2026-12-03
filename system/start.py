from __future__ import annotations

import argparse
import os
import sys

from debug_log import debug_log


def run_cli_pipeline(*, verbose: bool) -> None:
    from main import run_v1_pipeline

    if verbose:
        run_v1_pipeline()
        return

    with open(os.devnull, "w", encoding="utf-8") as devnull:
        metrics = run_v1_pipeline(stream=devnull)
    print(
        "[完成] ORL 全量测试已跑完。"
        f" 准确率={metrics['accuracy']:.4f}（{metrics['correct']}/{metrics['total']}）。"
        " 逐条日志：网页内「运行 ORL 全量测试并显示日志」，或："
        "python start.py --mode cli --verbose",
        flush=True,
    )


def run_frontend() -> None:
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H1",
        location="start.py:run_frontend",
        message="Entering run_frontend",
        data={},
    )
    # #endregion
    try:
        from streamlit.web import cli as stcli
    except Exception as exc:  # noqa: BLE001
        # #region agent log
        debug_log(
            run_id="run-frontend",
            hypothesis_id="H1",
            location="start.py:run_frontend",
            message="Import streamlit failed",
            data={"exc_type": type(exc).__name__, "exc": str(exc)[:400]},
        )
        # #endregion
        raise RuntimeError("未检测到 streamlit，请先运行: pip install streamlit") from exc

    app_path = os.path.join(os.path.dirname(__file__), "web_app.py")
    sys.argv = ["streamlit", "run", app_path]
    raise SystemExit(stcli.main())


def _print_frontend_hint() -> None:
    system_dir = os.path.normpath(os.path.dirname(os.path.abspath(__file__)))
    print(
        "\n【启动网站】\n"
        "请复制粘贴下面两行（粘贴后按回车）：\n"
        "————————————————————————————————————————————————————————————————\n"
        f'cd "{system_dir}"\n'
        "python start.py --mode frontend\n"
        "————————————————————————————————————————————————————————————————\n"
        "停止网站：在正在运行本网页的该终端窗口中按 Ctrl+C。\n",
        flush=True,
    )


def main() -> None:
    # #region agent log
    debug_log(
        run_id="run-frontend",
        hypothesis_id="H2",
        location="start.py:main",
        message="start.py main entered",
        data={"argv": sys.argv},
    )
    # #endregion
    parser = argparse.ArgumentParser(description="启动 PCA 人脸识别（CLI 或网页界面）。")
    parser.add_argument(
        "--mode",
        choices=["hint", "cli", "frontend"],
        default="hint",
        help="hint=只打印如何启动网站等说明（默认）；cli=终端 ORL 全量测试；frontend=启动网页(Streamlit)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="仅与 --mode cli 联用：在终端打印完整 PCA/测试日志（默认仅一行摘要）",
    )
    args = parser.parse_args()

    if args.verbose and args.mode != "cli":
        parser.error("--verbose 只能与 --mode cli 一起使用")

    if args.mode == "hint":
        _print_frontend_hint()
        return

    if args.mode == "frontend":
        print("\n正在启动 Streamlit 网页（停止：在该终端按 Ctrl+C）…\n", flush=True)
        run_frontend()
        return

    if args.verbose:
        run_cli_pipeline(verbose=True)
    else:
        run_cli_pipeline(verbose=False)


if __name__ == "__main__":
    main()
