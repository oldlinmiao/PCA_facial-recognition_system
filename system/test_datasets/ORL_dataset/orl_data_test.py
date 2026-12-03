from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

# 允许从任何工作目录运行此脚本。
_SYSTEM = Path(__file__).resolve().parents[2]
if str(_SYSTEM) not in sys.path:
    sys.path.insert(0, str(_SYSTEM))

from test_datasets.ORL_dataset.orl_data import (
    build_orl_data_by_person,
    build_orl_sample_table,
    get_dataset_summary,
    get_face_sample,
    get_orl_face_image,
    get_orl_sample_row,
    resolve_orl_root,
)


def _arrays_close(a: np.ndarray, b: np.ndarray) -> bool:
    if a.shape != b.shape:
        return False
    return bool(np.allclose(a.astype(np.float64), b.astype(np.float64)))


def find_face(person: str, number: int) -> np.ndarray:
    """
    查找指定人的第 number 张图片（1-based）。
    例子: find_face("s1", 3)
    """
    orl_root = resolve_orl_root()
    sample = get_face_sample(orl_root, person, number)
    return sample.image


def _parse_query_text(raw: str) -> tuple[str, int]:
    text = raw.strip().replace("，", ",")
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) != 2:
        raise ValueError("格式错误，请输入：人名,编号 例如 s1,3")
    person = parts[0]
    try:
        number = int(parts[1])
    except ValueError as exc:
        raise ValueError("编号必须是整数，例如 3") from exc
    return person, number


def run_checks(subject: str, image_no: int, show_gui: bool) -> None:
    orl_root = resolve_orl_root()
    print(f"ORL root: {orl_root}")

    summary = get_dataset_summary(orl_root)
    print(f"summary: subjects={summary['subjects']} images={summary['images']}")

    sample = get_face_sample(orl_root, subject, image_no)
    image = find_face(subject, image_no)
    print(
        f"[get_face_sample] {subject} photo {image_no} -> "
        f"file_name={sample.file_name} file_path={sample.file_path}"
    )

    by_person = build_orl_data_by_person(orl_root)
    img_dict = get_orl_face_image(by_person, subject, image_no)
    if not _arrays_close(image, img_dict):
        raise RuntimeError(
            "get_orl_face_image disagrees with get_face_sample for the same subject and image_no."
        )

    table = build_orl_sample_table(orl_root)
    row = get_orl_sample_row(table, subject, image_no)
    if not _arrays_close(image, row.image):
        raise RuntimeError(
            "get_orl_sample_row disagrees with get_face_sample for the same subject and image_no."
        )

    print("[OK] Three retrieval paths (direct / dict / sample table) return the same pixels.")

    if show_gui:
        title = f"{subject}_photo_{image_no}_orl_data_test"
        print(f"OpenCV window: {title} (press any key to close)")
        cv2.imshow(title, image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


def run_interactive(show_gui: bool) -> None:
    print("查询格式：人名,编号 例如 s1,3（也支持中文逗号：s1，3）")
    print("输入 q / quit / exit 退出。")
    while True:
        raw = input("请输入要查询的照片 > ").strip()
        if not raw:
            continue
        if raw.lower() in {"q", "quit", "exit"}:
            print("Exit interactive mode.")
            break

        try:
            subject, image_no = _parse_query_text(raw)
        except ValueError as exc:
            print(f"[ERROR] {exc}")
            continue

        try:
            run_checks(subject, image_no, show_gui=show_gui)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERROR] {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Smoke test ORL helpers in orl_data.py.")
    parser.add_argument("--subject", default="s1", help="Subject folder name, e.g. s1")
    parser.add_argument("--image-no", type=int, default=3, dest="image_no", help="1-based photo index")
    parser.add_argument("--no-gui", action="store_true", help="Do not open cv2 windows")
    parser.add_argument("--interactive", action="store_true", help="Interactive query mode, input: <subject> <image_no>")
    args = parser.parse_args()
    if args.interactive:
        run_interactive(show_gui=not args.no_gui)
    else:
        run_checks(args.subject, args.image_no, show_gui=not args.no_gui)


if __name__ == "__main__":
    main()
