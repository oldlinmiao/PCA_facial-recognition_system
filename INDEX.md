# 文档索引

> **用途**：只说明「模块/主题 → 详细设计文档路径」。改代码前先打开对应 `project-info` 文档，再定位入口文件。
>
> **文档深度要求**：需求/功能文档需记录实现步骤、关键公式、变量说明与代码映射，确保非技术读者可逐步复盘。

## 总文档（需求与架构）

| 文档 | 路径 |
| --- | --- |
| 产品需求文档（PRD） | [project-info/product-requirements.md](project-info/product-requirements.md) |
| 技术架构设计（通俗版） | [project-info/technical-architecture.md](project-info/technical-architecture.md) |
| `project-info` 目录说明 | [project-info/README.md](project-info/README.md) |

## 模块文档

| 模块/主题 | 详细设计文档 |
| --- | --- |
| 数据与数据集（ORL / Yale / Yale B / AR；含 Yale B 固定路径约束） | [project-info/datasets.md](project-info/datasets.md) |
| 图像预处理 | [project-info/preprocess.md](project-info/preprocess.md) |
| PCA 降维 | [project-info/pca.md](project-info/pca.md) |
| KPCA（手搓）与历史对照代码说明 | [project-info/kpca.md](project-info/kpca.md) |
| 投影与最近邻匹配 | [project-info/inference.md](project-info/inference.md) |
| 线性 SVM（投影空间） | [project-info/svm.md](project-info/svm.md) |
| CNN（PyTorch） | [project-info/cnn.md](project-info/cnn.md) |
| CLI 与 Streamlit 应用 | [project-info/application.md](project-info/application.md) |
| 配置与 API 键 | [project-info/config.md](project-info/config.md) |
| 修改边界与目录约束 | [project-info/change-boundary.md](project-info/change-boundary.md) |

## 根目录其它文档
- [ARCHITECTURE.md](ARCHITECTURE.md) — 架构总览（简）
- [REQUIREMENTS.md](REQUIREMENTS.md) — 核心功能列表（简）
- 归档脚本目录：`system/other/`（非当前前端主链路）
- 协作与需求沉淀目录说明：[project_workspace/README.md](project_workspace/README.md)
- 变更记录：`project_workspace/log.md`
