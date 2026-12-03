"""
多数据集统一接口：ORL、Yale A、Yale B（裁剪版）、AR（按人分目录的 jpg）。

路径通过 `data/` 下目录自动发现，避免在代码里写死中文文件夹名（仍依赖实际目录存在）。
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

from test_datasets.ORL_dataset.orl_data import (
    FaceSample,
    build_fixed_split as _orl_build_fixed_split,
    get_dataset_summary as _orl_get_dataset_summary,
    get_face_sample as _orl_get_face_sample,
    list_subject_image_paths,
    resolve_orl_root,
)

# -----------------------------------------------------------------------------
# 数据集名（与网页 selectbox 一致）
# -----------------------------------------------------------------------------

DATASET_OPTIONS: Tuple[str, ...] = ("ORL", "Yale", "Yale B", "AR")

# Yale B：仅用于 get_dataset_summary 的估算展示（每人最多张数上限）。
YALE_B_MAX_IMAGES_PER_SUBJECT = 48

# 全库总图数 > 阈值：每人最后 TEST_IMAGES_WHEN_LARGE 张为测试；否则最后 TEST_IMAGES_WHEN_SMALL 张为测试。
# 训练集 = 每人除测试外的**全部**图像（不再固定每人 8 张训练）。
LARGE_DATASET_IMAGE_THRESHOLD = 1000
TEST_IMAGES_WHEN_LARGE = 5
TEST_IMAGES_WHEN_SMALL = 3

# -----------------------------------------------------------------------------


def _data_base() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def imread_gray(path: Path) -> np.ndarray | None:
    """灰度读图：GIF/无扩展名/PGM 等优先 PIL，其余 OpenCV。"""
    suf = path.suffix.lower()
    if suf in (".gif", ".pgm", ".ppm") or suf == "":
        try:
            from PIL import Image

            return np.array(Image.open(path).convert("L"))
        except Exception:
            pass
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is not None:
        return img
    try:
        from PIL import Image

        return np.array(Image.open(path).convert("L"))
    except Exception:
        return None


def resolve_yale_a_root() -> Path:
    base = _data_base()
    for p in base.glob("**/yale-face-database"):
        if p.is_dir() and any(p.glob("subject*.centerlight")):
            return p
    raise FileNotFoundError("未找到 Yale 人脸库（yale-face-database，内含 subject*.centerlight 等）。")


def resolve_yale_b_cropped_root() -> Path:
    base = _data_base()
    fixed_root = base / "耶鲁人脸数据库B" / "Yale Face Database B（剪切版）"
    if not fixed_root.is_dir():
        raise FileNotFoundError(f"未找到固定 Yale B 数据目录: {fixed_root}")

    # 结构 A：root 下直接是 yaleB* 子目录
    subjects = [d for d in fixed_root.iterdir() if d.is_dir() and d.name.lower().startswith("yaleb")]
    if subjects:
        print(f"[DEBUG] Yale B root selected: {fixed_root}, subjects={len(subjects)}")
        return fixed_root

    # 结构 B：root/CroppedYalePNG 下平铺 yaleBxx_*.png
    flat_dir = fixed_root / "CroppedYalePNG"
    if flat_dir.is_dir():
        print(f"[DEBUG] Yale B root selected: {flat_dir} (flat-file layout)")
        return flat_dir

    raise FileNotFoundError(
        "固定 Yale B 数据目录结构不符合预期（既无 yaleB* 子目录，也无 CroppedYalePNG）: "
        f"{fixed_root}"
    )


def resolve_ar_root() -> Path:
    """AR：每人一个子目录（如 s1…s100），其下为 jpg。见 project-info/datasets.md。"""
    p = _data_base() / "AR Face Database" / "AR"
    if p.is_dir() and any(p.iterdir()):
        return p
    raise FileNotFoundError(
        f"未找到 AR 数据目录（期望每人一个子文件夹，内含 jpg）: {p}"
    )


def _ar_subject_dirs(root: Path) -> List[Path]:
    dirs = [
        p
        for p in root.iterdir()
        if p.is_dir() and len(p.name) > 1 and p.name[0].lower() == "s" and p.name[1:].isdigit()
    ]
    return sorted(dirs, key=lambda p: int(p.name[1:]))


def _ar_list_paths_for_subject(subject_dir: Path) -> List[Path]:
    paths = [
        p
        for p in subject_dir.iterdir()
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg")
    ]
    return sorted(paths, key=lambda p: int(p.stem) if p.stem.isdigit() else 10**9)


def _ar_subject_dir_from_label(ar_root: Path, subject_name: str) -> Path:
    """接受文件夹名 s12，或兼容旧写法 ar_12。"""
    m = re.match(r"^s(\d+)$", subject_name.strip(), re.IGNORECASE)
    if m:
        name = f"s{int(m.group(1))}"
    else:
        m = re.match(r"^ar_(\d+)$", subject_name.strip(), re.IGNORECASE)
        if m:
            name = f"s{int(m.group(1))}"
        else:
            raise ValueError(f"AR 身份应为 s数字 或 ar_数字，例如 s1、ar_12: {subject_name}")
    d = ar_root / name
    if not d.is_dir():
        raise FileNotFoundError(f"未找到 AR 身份目录: {d}")
    return d


def resolve_dataset_root(dataset: str) -> Path:
    if dataset == "ORL":
        return resolve_orl_root()
    if dataset == "Yale":
        return resolve_yale_a_root()
    if dataset == "Yale B":
        return resolve_yale_b_cropped_root()
    if dataset == "AR":
        return resolve_ar_root()
    raise ValueError(f"未知数据集: {dataset}")


def _yale_a_subject_ids(root: Path) -> List[str]:
    stems = {p.name.split(".")[0] for p in root.iterdir() if p.is_file() and p.name.startswith("subject")}
    # subject01
    ids = sorted(
        stems,
        key=lambda s: int(s.replace("subject", "")) if s.startswith("subject") and s[7:].isdigit() else 999,
    )
    return ids


def _yale_a_list_paths_for_subject(root: Path, subject_stem: str) -> List[Path]:
    paths = [p for p in root.iterdir() if p.is_file() and p.name.startswith(subject_stem + ".")]
    return sorted(paths, key=lambda p: p.name.lower())


def list_yale_b_subject_names(cropped_root: Path) -> List[str]:
    dirs = [p for p in cropped_root.iterdir() if p.is_dir() and p.name.startswith("yaleB")]
    if dirs:
        return sorted([p.name for p in dirs], key=lambda n: n.lower())

    # 平铺命名：yaleB01_*.png / yaleB39_*.png
    names = {
        m.group(1)
        for p in cropped_root.iterdir()
        if p.is_file()
        for m in [re.match(r"^(yaleB\d+)_", p.name, flags=re.IGNORECASE)]
        if m is not None
    }
    return sorted(names, key=lambda n: n.lower())


def list_subject_labels(dataset: str) -> List[str]:
    if dataset == "ORL":
        from test_datasets.ORL_dataset.orl_data import list_subject_dirs

        return [p.name for p in list_subject_dirs(resolve_orl_root())]
    if dataset == "Yale":
        return _yale_a_subject_ids(resolve_yale_a_root())
    if dataset == "Yale B":
        return list_yale_b_subject_names(resolve_yale_b_cropped_root())
    if dataset == "AR":
        return [d.name for d in _ar_subject_dirs(resolve_ar_root())]
    raise ValueError(f"未知数据集: {dataset}")


def get_dataset_summary(dataset: str) -> Dict[str, int]:
    if dataset == "ORL":
        return _orl_get_dataset_summary(resolve_orl_root())
    if dataset == "Yale":
        root = resolve_yale_a_root()
        subs = _yale_a_subject_ids(root)
        n_img = 0
        for sid in subs:
            n_img += len(_yale_a_list_paths_for_subject(root, sid))
        return {"subjects": len(subs), "images": n_img}
    if dataset == "Yale B":
        cropped = resolve_yale_b_cropped_root()
        names = list_yale_b_subject_names(cropped)
        used = len(names) * min(YALE_B_MAX_IMAGES_PER_SUBJECT, 585)
        return {"subjects": len(names), "images": used}
    if dataset == "AR":
        root = resolve_ar_root()
        subs = _ar_subject_dirs(root)
        n_img = sum(len(_ar_list_paths_for_subject(d)) for d in subs)
        return {"subjects": len(subs), "images": n_img}
    raise ValueError(f"未知数据集: {dataset}")


def dataset_total_image_count(dataset: str) -> int:
    return int(get_dataset_summary(dataset)["images"])


def test_images_per_subject(dataset: str) -> int:
    """每人测试张数：全库总图数>阈值用 5，否则 3。"""
    return (
        TEST_IMAGES_WHEN_LARGE
        if dataset_total_image_count(dataset) > LARGE_DATASET_IMAGE_THRESHOLD
        else TEST_IMAGES_WHEN_SMALL
    )


def train_count_for_dataset(dataset: str) -> int:
    """固定划分下训练样本总数（每人总张数 − 测试张数），用于网页 k 上限。"""
    t = test_images_per_subject(dataset)
    if dataset == "ORL":
        from test_datasets.ORL_dataset.orl_data import list_subject_dirs, list_subject_image_paths

        root = resolve_orl_root()
        s = 0
        for d in list_subject_dirs(root):
            n = len(list_subject_image_paths(d))
            if n > t:
                s += n - t
        return s
    if dataset == "Yale":
        root = resolve_yale_a_root()
        s = 0
        for sid in _yale_a_subject_ids(root):
            n = len(_yale_a_list_paths_for_subject(root, sid))
            if n > t:
                s += n - t
        return s
    if dataset == "Yale B":
        cropped = resolve_yale_b_cropped_root()
        s = 0
        for name in list_yale_b_subject_names(cropped):
            n = len(_yale_b_sorted_paths_for_subject(cropped, name))
            if n > t:
                s += n - t
        return s
    if dataset == "AR":
        root = resolve_ar_root()
        s = 0
        for d in _ar_subject_dirs(root):
            n = len(_ar_list_paths_for_subject(d))
            if n > t:
                s += n - t
        return s
    raise ValueError(f"未知数据集: {dataset}")


def is_low_volume_dataset(dataset: str) -> bool:
    """全库总图数 ≤1000（每人最后 3 张测试）。"""
    return dataset_total_image_count(dataset) <= LARGE_DATASET_IMAGE_THRESHOLD


_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".pgm", ".ppm", ".gif", ".tif", ".tiff"}


def _yale_b_sorted_paths_for_subject(cropped_root: Path, subject_name: str) -> List[Path]:
    d = cropped_root / subject_name
    if d.is_dir():
        paths = [p for p in d.iterdir() if p.is_file() and p.suffix.lower() in _IMAGE_SUFFIXES]
        return sorted(paths, key=lambda p: p.name.lower())

    # 平铺命名：在根目录按 subject 前缀筛选
    prefix = subject_name.lower() + "_"
    paths = [
        p
        for p in cropped_root.iterdir()
        if p.is_file()
        and p.suffix.lower() in _IMAGE_SUFFIXES
        and p.name.lower().startswith(prefix)
    ]
    return sorted(paths, key=lambda p: p.name.lower())


def build_fixed_split(
    dataset: str,
) -> Tuple[List[np.ndarray], List[str], List[np.ndarray], List[str]]:
    """
    按全库总图数决定每人测试张数 t：>1000 则 t=5，否则 t=3。
    每人按排序取**最后 t 张**为测试，**前面全部为训练**（不再固定每人 8 张训练）。
    """
    t = test_images_per_subject(dataset)
    if dataset == "ORL":
        return _orl_build_fixed_split(resolve_orl_root(), test_per_subject=t)

    if dataset == "Yale":
        root = resolve_yale_a_root()
        x_train, y_train, x_test, y_test = [], [], [], []
        for sid in _yale_a_subject_ids(root):
            paths = _yale_a_list_paths_for_subject(root, sid)
            images: List[np.ndarray] = []
            for p in paths:
                img = imread_gray(p)
                if img is not None:
                    images.append(img)
            n = len(images)
            if n <= t:
                raise ValueError(f"{sid} 图像不足: need > {t} for test, got {n}")
            for i, im in enumerate(images):
                label = sid
                if i < n - t:
                    x_train.append(im)
                    y_train.append(label)
                else:
                    x_test.append(im)
                    y_test.append(label)
        return x_train, y_train, x_test, y_test

    if dataset == "Yale B":
        cropped = resolve_yale_b_cropped_root()
        x_train, y_train, x_test, y_test = [], [], [], []
        total_files = 0
        total_loaded = 0
        subject_names = list_yale_b_subject_names(cropped)
        for name in subject_names:
            paths = _yale_b_sorted_paths_for_subject(cropped, name)
            n = len(paths)
            total_files += n
            if n <= t:
                raise ValueError(f"{name} 图像不足: need > {t} for test, got {n}")
            train_paths = paths[: n - t]
            test_paths = paths[n - t :]
            for p in train_paths:
                img = imread_gray(p)
                if img is None:
                    continue
                x_train.append(img)
                y_train.append(name)
                total_loaded += 1
            for p in test_paths:
                img = imread_gray(p)
                if img is None:
                    continue
                x_test.append(img)
                y_test.append(name)
                total_loaded += 1
        print(
            f"[DEBUG Yale B] subjects={len(subject_names)}, "
            f"total_files={total_files}, loaded_images={total_loaded}, "
            f"train={len(x_train)}, test={len(x_test)}"
        )
        return x_train, y_train, x_test, y_test

    if dataset == "AR":
        root = resolve_ar_root()
        x_train, y_train, x_test, y_test = [], [], [], []
        for d in _ar_subject_dirs(root):
            label = d.name
            paths = _ar_list_paths_for_subject(d)
            images: List[np.ndarray] = []
            for p in paths:
                img = imread_gray(p)
                if img is not None:
                    images.append(img)
            n = len(images)
            if n <= t:
                raise ValueError(f"{label} 图像不足: need > {t} for test, got {n}")
            for i, im in enumerate(images):
                if i < n - t:
                    x_train.append(im)
                    y_train.append(label)
                else:
                    x_test.append(im)
                    y_test.append(label)
        return x_train, y_train, x_test, y_test

    raise ValueError(f"未知数据集: {dataset}")


def test_image_no_options(dataset: str, subject_name: str) -> List[int]:
    """
    image_no 为「该身份下按文件名排序后的第几张」（1 起）。
    测试集为排序后的**最后 t 张**（t 由全库总图数决定：≤1000 为 3，>1000 为 5）。
    """
    t = test_images_per_subject(dataset)
    if dataset == "ORL":
        root = resolve_orl_root()
        from test_datasets.ORL_dataset.orl_data import list_subject_dirs

        for d in list_subject_dirs(root):
            if d.name == subject_name:
                n = len(list_subject_image_paths(d))
                if n <= t:
                    return []
                return list(range(n - t + 1, n + 1))
        return []
    if dataset == "Yale":
        root = resolve_yale_a_root()
        paths = _yale_a_list_paths_for_subject(root, subject_name)
        n = len(paths)
        if n <= t:
            return []
        return list(range(n - t + 1, n + 1))
    if dataset == "Yale B":
        cropped = resolve_yale_b_cropped_root()
        paths = _yale_b_sorted_paths_for_subject(cropped, subject_name)
        n = len(paths)
        if n <= t:
            return []
        return list(range(n - t + 1, n + 1))
    if dataset == "AR":
        root = resolve_ar_root()
        try:
            d = _ar_subject_dir_from_label(root, subject_name)
        except (ValueError, FileNotFoundError):
            return []
        paths = _ar_list_paths_for_subject(d)
        n = len(paths)
        if n <= t:
            return []
        return list(range(n - t + 1, n + 1))
    raise ValueError(f"未知数据集: {dataset}")


def get_face_sample(dataset: str, subject_name: str, image_no: int) -> FaceSample:
    """
    与 ORL 相同语义：image_no 为该身份目录下按序第几张（1 起）。
    大库 Yale B：测试选每人排序后的最后 5 张之一（编号接近总人数）。
    """
    if dataset == "ORL":
        return _orl_get_face_sample(resolve_orl_root(), subject_name, image_no)

    if dataset == "Yale":
        root = resolve_yale_a_root()
        paths = _yale_a_list_paths_for_subject(root, subject_name)
        idx = image_no - 1
        if idx < 0 or idx >= len(paths):
            raise IndexError(f"{subject_name} image_no 越界: {image_no}, len={len(paths)}")
        p = paths[idx]
        img = imread_gray(p)
        if img is None:
            raise RuntimeError(f"无法读取 {p}")
        return FaceSample(
            image=img,
            subject_label=subject_name,
            image_no=image_no,
            file_name=p.name,
            file_path=p.resolve(),
        )

    if dataset == "Yale B":
        cropped = resolve_yale_b_cropped_root()
        paths = _yale_b_sorted_paths_for_subject(cropped, subject_name)
        idx = image_no - 1
        if idx < 0 or idx >= len(paths):
            raise IndexError(f"{subject_name} image_no 越界: {image_no}, len={len(paths)}")
        p = paths[idx]
        img = imread_gray(p)
        if img is None:
            raise RuntimeError(f"无法读取 {p}")
        return FaceSample(
            image=img,
            subject_label=subject_name,
            image_no=image_no,
            file_name=p.name,
            file_path=p.resolve(),
        )

    if dataset == "AR":
        root = resolve_ar_root()
        d = _ar_subject_dir_from_label(root, subject_name)
        paths = _ar_list_paths_for_subject(d)
        idx = image_no - 1
        if idx < 0 or idx >= len(paths):
            raise IndexError(f"{subject_name} image_no 越界: {image_no}, len={len(paths)}")
        p = paths[idx]
        img = imread_gray(p)
        if img is None:
            raise RuntimeError(f"无法读取 {p}")
        return FaceSample(
            image=img,
            subject_label=d.name,
            image_no=image_no,
            file_name=p.name,
            file_path=p.resolve(),
        )

    raise ValueError(f"未知数据集: {dataset}")
