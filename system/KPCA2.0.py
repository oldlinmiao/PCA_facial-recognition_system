"""
兼容旧文件名 `KPCA2.0.py`：实现已迁至 `KPCA_v2.py`。

含「.」的文件名不能作为稳定的 Python 包名被 `import KPCA2.0` 导入，
网页与推理统一从 `KPCA_v2` 加载，本文件仅作重导出。
"""
from KPCA_v2 import KpcaModel, extract_kpca_features, project_kpca

__all__ = ["KpcaModel", "extract_kpca_features", "project_kpca"]
