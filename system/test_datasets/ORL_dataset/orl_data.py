from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np


@dataclass(frozen=True)
class FaceSample:
    """Single ORL sample row for debug and retrieval."""

    image: np.ndarray
    subject_label: str
    image_no: int
    file_name: str
    file_path: Path


def resolve_orl_root() -> Path:
    base = Path(__file__).resolve().parents[3]
    return base / "data" / "ORL dataset" / "ORL Faces Database"


def list_subject_dirs(orl_root: Path) -> List[Path]:
    if not orl_root.exists():
        raise FileNotFoundError(f"ORL dataset path not found: {orl_root}")
    dirs = [p for p in orl_root.iterdir() if p.is_dir() and p.name.lower().startswith("s")]
    return sorted(dirs, key=lambda p: int(p.name[1:]) if p.name[1:].isdigit() else 10**9)


def _natural_image_sort_key(path: Path) -> tuple:
    stem = path.stem
    if stem.isdigit():
        return (0, int(stem), path.name.lower())
    m = re.match(r"^(\d+)", stem)
    if m:
        return (0, int(m.group(1)), path.name.lower())
    return (1, path.name.lower())


def list_subject_image_paths(subject_dir: Path) -> List[Path]:
    paths = [p for p in subject_dir.iterdir() if p.is_file()]
    return sorted(paths, key=_natural_image_sort_key)


def load_subject_images(subject_dir: Path) -> List[np.ndarray]:
    images: List[np.ndarray] = []
    for p in list_subject_image_paths(subject_dir):
        img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            images.append(img)
    return images


def get_subject_images(orl_root: Path, subject_name: str) -> List[np.ndarray]:
    subject_dir = orl_root / subject_name
    if not subject_dir.exists():
        raise FileNotFoundError(f"Subject folder not found: {subject_dir}")
    return load_subject_images(subject_dir)


def get_face_sample(orl_root: Path, subject_name: str, image_no: int) -> FaceSample:
    subject_dir = orl_root / subject_name
    if not subject_dir.exists():
        raise FileNotFoundError(f"Subject folder not found: {subject_dir}")
    if image_no <= 0:
        raise ValueError("image_no must start from 1.")

    paths = list_subject_image_paths(subject_dir)
    idx = image_no - 1
    if idx >= len(paths):
        raise IndexError(f"{subject_name} has only {len(paths)} images, got image_no={image_no}")

    file_path = paths[idx]
    img = cv2.imread(str(file_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise RuntimeError(f"Failed to read image: {file_path}")

    return FaceSample(
        image=img,
        subject_label=subject_name,
        image_no=image_no,
        file_name=file_path.name,
        file_path=file_path.resolve(),
    )


def build_orl_data_by_person(orl_root: Path) -> Dict[str, List[np.ndarray]]:
    data_by_person: Dict[str, List[np.ndarray]] = {}
    for subject_dir in list_subject_dirs(orl_root):
        data_by_person[subject_dir.name] = load_subject_images(subject_dir)
    return data_by_person


def get_orl_face_image(
    orl_data_by_person: Dict[str, List[np.ndarray]], subject_name: str, image_no: int
) -> np.ndarray:
    if subject_name not in orl_data_by_person:
        raise KeyError(f"Subject not found: {subject_name}")
    if image_no <= 0:
        raise ValueError("image_no must start from 1.")
    images = orl_data_by_person[subject_name]
    idx = image_no - 1
    if idx >= len(images):
        raise IndexError(f"{subject_name} has only {len(images)} images, got image_no={image_no}")
    return images[idx]


def build_orl_sample_table(orl_root: Path) -> List[FaceSample]:
    rows: List[FaceSample] = []
    for subject_dir in list_subject_dirs(orl_root):
        subject_id = subject_dir.name
        paths = list_subject_image_paths(subject_dir)
        for idx, p in enumerate(paths):
            image_no = idx + 1
            img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            rows.append(
                FaceSample(
                    image=img,
                    subject_label=subject_id,
                    image_no=image_no,
                    file_name=p.name,
                    file_path=p.resolve(),
                )
            )
    return rows


def get_orl_sample_row(sample_table: List[FaceSample], subject_id: str, image_no: int) -> FaceSample:
    for row in sample_table:
        if row.subject_label == subject_id and row.image_no == image_no:
            return row
    raise KeyError(f"Sample row not found: subject_id={subject_id}, image_no={image_no}")


def build_fixed_split(
    orl_root: Path, *, test_per_subject: int = 3
) -> Tuple[List[np.ndarray], List[str], List[np.ndarray], List[str]]:
    """
    按文件名排序后：每人**最后** test_per_subject 张为测试，**前面全部为训练**。
    """
    x_train: List[np.ndarray] = []
    y_train: List[str] = []
    x_test: List[np.ndarray] = []
    y_test: List[str] = []

    for subject_dir in list_subject_dirs(orl_root):
        subject = subject_dir.name
        images = load_subject_images(subject_dir)
        n = len(images)
        if n <= test_per_subject:
            raise ValueError(
                f"Not enough images in {subject}. Need > {test_per_subject} for train+test, got {n}"
            )
        train_imgs = images[: n - test_per_subject]
        test_imgs = images[n - test_per_subject :]
        x_train.extend(train_imgs)
        y_train.extend([subject] * len(train_imgs))
        x_test.extend(test_imgs)
        y_test.extend([subject] * len(test_imgs))

    return x_train, y_train, x_test, y_test


def get_dataset_summary(orl_root: Path) -> Dict[str, int]:
    subjects = list_subject_dirs(orl_root)
    total_images = 0
    for s in subjects:
        total_images += len([p for p in s.iterdir() if p.is_file()])
    return {"subjects": len(subjects), "images": total_images}
