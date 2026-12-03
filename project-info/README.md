# project-info 说明

本目录存放**正式、可长期维护**的项目文档（给人与 AI 协作用）。

## 总文档（先看）

| 文档 | 内容 |
| --- | --- |
| [product-requirements.md](product-requirements.md) | 产品需求文档（背景、用户、功能、界面概要） |
| [technical-architecture.md](technical-architecture.md) | 技术架构设计（通俗版：一体式、技术栈、目录、数据流、安全） |
| [change-boundary.md](change-boundary.md) | 哪些路径可改/禁改 |

## 模块文档（改代码时对照）

见仓库根目录 [INDEX.md](../INDEX.md) 中的表格（数据集、预处理、PCA、KPCA、推理、SVM、CNN、应用、配置等）。

## 与 project_workspace 的分工

- **`project-info/`**：需要作为「项目真相来源」的需求与架构、模块设计与验收说明。  
- **`project_workspace/`**：**不需要**纳入 `project-info` 结构化总结的草稿、一次性整理、会话产出等（由你指定让 AI 生成到该目录）。
- **`system/other/`**：已归档的历史对照代码与离线脚本，默认不参与当前前端主链路。

## 文档写作标准（统一）

- 需求/功能相关文档应包含：实现步骤、关键公式、关键变量、代码映射、通俗解释。
- 算法模块（如 PCA/KPCA）必须可让非技术读者按步骤复盘“输入→计算→输出”全过程。
