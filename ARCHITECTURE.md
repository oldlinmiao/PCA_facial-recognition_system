# 架构说明（简）

## 定位
基于 PCA/KPCA 降维 + 最近邻或 SVM/CNN 的人脸识别研究与演示系统；主代码在 `system/`。

## 分层
| 层 | 职责 | 典型入口 |
| --- | --- | --- |
| 数据 | 多数据集统一划分与采样 | `system/test_datasets/` |
| 预处理 | 灰度、缩放、均衡、归一化 | `system/preprocess.py` |
| 表示学习 | PCA / KPCA 拟合与投影 | `system/PCA.py`、`system/KPCA*.py` |
| 分类/匹配 | 最近邻、线性 SVM、CNN 特征 NN | `system/inference.py`、`SVM.py`、`CNN.py` |
| 应用 | CLI 基线、Streamlit 交互 | `system/main.py`、`start.py`、`web_app.py` |
| 配置 | `.env` 与 API 键自检 | `system/config.py`、`check_api_config.py` |

## 数据流（概念）
原始图像 → 预处理向量 → 降维投影（或 CNN 嵌入）→ 与训练集比对 → 标签与距离/分数 → 可选写入 `system/history/`。

## 仓库边界
- 可改：`system/`、根目录与 `project-info/` 文档、`project_workspace/log.md`、`.cursor/rules/`（按边界）。
- 禁改：`data/`、`Lin_try/`（见 `project-info/change-boundary.md`）。
