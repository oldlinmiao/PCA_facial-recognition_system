# 模块：数据与数据集

## 职责
统一多数据集的根路径解析、按人划分、固定 train/test 切分，以及 ORL 专用访问；对外暴露 `build_fixed_split`、`get_dataset_summary` 等供 `main.py` / `web_app.py` 使用。

## 代码入口（只读定位，不贴实现）
| 文件 | 说明 |
| --- | --- |
| `system/test_datasets/unified_face_data.py` | 多数据集入口：`DATASET_OPTIONS`、`build_fixed_split`、`get_dataset_summary`、`get_face_sample`、`train_count_for_dataset` 等 |
| `system/test_datasets/ORL_dataset/orl_data.py` | ORL 根路径、按人建表、固定划分、单张取样 |
| `system/data_io.py` | 兼容层：从 `orl_data` 再导出，旧调用名可保留 |
| `system/data_preview.py` | 调试/预览用打印（非主流程必须） |

## 依赖关系
- **被调用**：`system/main.py`、`system/web_app.py`、部分脚本直接 import `test_datasets`。
- **依赖**：磁盘上 `data/` 下各数据集目录结构（只读，勿改 `data/`）。

## 修改指引
- 新增数据集：在 `unified_face_data.py` 增加解析与划分逻辑，并在 `INDEX.md` 与本文件补充一行入口说明。
- 划分策略变更：同步更新 `application.md` 中 Streamlit 缓存与说明文案。
