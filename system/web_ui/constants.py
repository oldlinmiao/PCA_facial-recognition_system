from __future__ import annotations

from pathlib import Path

DIM_RED_OPTIONS: tuple[str, ...] = ("PCA", "KPCA", "CNN")
CLASSIFIER_OPTIONS: tuple[str, ...] = ("欧氏最近邻", "SVM")

CNN_INPUT_HW = 64
CNN_TRAIN_EPOCHS = 20

KPCA_K_DEFAULT = 50
PCA_K_DEFAULT = 40
PCA_VARIANCE_DEFAULT = 0.90

KPCA_KERNEL_LABELS: dict[str, str] = {
    "rbf": "高斯核 (RBF)",
    "poly": "多项式核 (poly)",
    "sigmoid": "Sigmoid 核",
}
KPCA_KERNEL_OPTIONS: tuple[str, ...] = ("rbf", "poly", "sigmoid")

_SYSTEM_DIR = Path(__file__).resolve().parents[1]
_REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORY_PATH = _SYSTEM_DIR / "history" / "recognition_history.json"
THESIS_FIGURES_DIR = _REPO_ROOT / "cache" / "thesis_figures"
COMPARE_GRID_CACHE_PATH = _SYSTEM_DIR / "history" / "compare_grid_cache.json"
COMPARE_LINE_PNG_DIR = _SYSTEM_DIR / "history" / "compare_line_pngs"
APPLICATION_STORE_PATH = _SYSTEM_DIR / "history" / "application_systems.json"
APPLICATION_UPLOADS_DIR = _SYSTEM_DIR / "history" / "application_uploads"

MAIN_TITLE = "欢迎使用"
SUBTITLE = "基于 PCA 的人脸识别方法研究及系统实现"
