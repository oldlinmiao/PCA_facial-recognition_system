# 模块：CLI 与 Streamlit 应用

## 职责
- **CLI**：ORL 固定划分下的全量 PCA 基线日志与指标（`main.py`）；`start.py` 提供 `hint` / `cli` / `frontend`。
- **Web**：Streamlit 多数据集、降维方式、分类器、准确率、单张预测、历史 JSON。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/main.py` | `run_v1_pipeline()` |
| `system/start.py` | `main()`、`run_frontend()`、`run_cli_pipeline()` |
| `system/web_app.py` | 页面缓存函数（`_cached_*`）、侧边栏选项、历史 `_load_history` / `_save_history`；常量如 `DIM_RED_OPTIONS`、`CLASSIFIER_OPTIONS` |
| `system/history/recognition_history.json` | 运行期写入的识别历史（数据文件） |

## 依赖关系
- 聚合 `preprocess`、`PCA`/`KPCA`、`inference`、`SVM`、`CNN`、`test_datasets`。

## 修改指引
- 改 CLI 默认行为：只动 `start.py` / `main.py`，并在 `system/README` 保持一行命令同步。
- 改 UI 选项：更新 `web_app` 顶部常量与缓存键，避免 Streamlit `cache` 旧结果误导。
