from __future__ import annotations
import cv2
from test_datasets.ORL_dataset.orl_data import get_face_sample, get_orl_sample_row, build_orl_sample_table, resolve_orl_root


def preview_face(subject_name: str, image_no: int) -> None:
    """
    无前端阶段的快速手动预览。
    例子：
      preview_face("s1", 1)
      preview_face("s2", 3)
    """
    orl_test_dataset_root = resolve_orl_root()
    sample = get_face_sample(orl_test_dataset_root, subject_name, image_no)

    # 终端打印：身份、第几张、文件名、完整路径（便于与磁盘对照）
    print(f"subject={sample.subject_label} photo_no={sample.image_no}")
    print(f"file_name={sample.file_name}")
    print(f"file_path={sample.file_path}")

    # 保持窗口标题为ASCII字符，以避免中文标题乱码。
    title = f"{subject_name}_photo_{image_no}"
    print(f"{subject_name} 的第 {image_no} 张照片")
    cv2.imshow(title, sample.image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def preview_face_from_sample_table(subject_id: str, image_no: int) -> None:
    """
    Validate the sample-table query path (subject_id + image_no).
    This is for no-frontend debug checks.
    """
    orl_test_dataset_root = resolve_orl_root()
    sample_table = build_orl_sample_table(orl_test_dataset_root)
    row = get_orl_sample_row(sample_table, subject_id, image_no)

    print(f"[TABLE] subject_id={row.subject_label} image_no={row.image_no}")
    print(f"[TABLE] file_name={row.file_name}")
    print(f"[TABLE] file_path={row.file_path}")
    cv2.imshow(f"{subject_id}_photo_{image_no}_table", row.image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    preview_face("s1", 1)
    preview_face("s2", 3)
