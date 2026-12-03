# 技术架构设计文档（通俗版）

> 本文用**尽量少术语**的方式说明：系统怎么搭、用什么技术、文件怎么分、数据怎么流、要注意什么安全。  
> 更短的鸟瞰仍可见根目录 [ARCHITECTURE.md](../ARCHITECTURE.md)。

---

## 1. 整体架构形态：一体式（不是前后端分离）

- **一体式**：网页界面（Streamlit）和算法代码（Python）跑在**同一类进程**里，没有单独的「前端工程 + 后端 API 服务器」拆分。  
- **为什么适合本项目**：开发与答辩演示简单，一条命令起页面；论文重点在算法与流程，不在分布式架构。

若未来要改成「前后端分离」，再单独立项；当前文档描述以现仓库为准。

---

## 2. 技术栈（按类别标记）

> 你提到的分类方式很好。这里按「前端 / 后端 / 移动端 / 云 / 数据库 / UI / 基础设施 / DevOps」标注当前项目状态。  
> 说明：本项目是 Python 一体式原型，不是完整互联网产品，所以有些类别为“当前不使用”。

| 类别 | 当前技术/状态 | 通俗解释 |
| --- | --- | --- |
| 前端（Web） | Streamlit | 页面和 Python 在同一套代码中，浏览器可交互演示 |
| 后端（服务逻辑） | Python 3 + 脚本流程 | 训练、推理、评估逻辑都在 Python 里执行 |
| 移动端 | 当前不使用 | 没有 Android/iOS App |
| 云计算/部署 | 当前不要求 | 主要本地运行，论文演示优先 |
| 数据库 | 当前不使用传统 DB | 结果以 JSON 文件做演示记录 |
| UI | Streamlit 组件 | 侧边栏参数、指标展示、预测结果展示 |
| 基础算法与计算 | NumPy、OpenCV、scikit-learn | 数值运算、图像处理、传统 ML 工具 |
| 可选深度学习 | PyTorch（CNN 路径） | 仅在走 CNN 路径时启用 |
| 依赖管理 | `requirements.txt` | 用于安装项目依赖 |
| DevOps / 版本管理 | **Git** | 代码版本记录、回溯与协作（当前主存档方式） |

### 2.2 按系统层次分层（第二张表）

> 这一张是“从上到下”的视角：界面层 → 应用层 → 算法层 → 数据层 → 工程层。  
> 你可以把它理解为：用户先看到界面层，结果依次由下层支撑。

| 层次 | 当前实现 | 说明 |
| --- | --- | --- |
| 界面层（Presentation） | Streamlit 页面 | 参数选择、结果展示、演示交互 |
| 应用编排层（Application） | `system/start.py`、`system/main.py`、`system/web_app.py`、`system/web_ui/` | 串联流程：读数据、调用算法、输出结果；当前网页仅保留测试页逻辑 |
| 算法与业务层（Domain） | `PCA.py`、`KPCA.py`、`inference.py`、`SVM.py`、`CNN.py` | 核心识别逻辑与模型方法（历史对照脚本已归档） |
| 数据处理层（Data Processing） | `test_datasets/`、`preprocess.py`、`system/history/*.json` | 数据划分、预处理、结果记录（Yale B 固定读取 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）/`） |
| 工程与交付层（Engineering/Delivery） | `requirements.txt`、Git、`.cursor/rules/`、`project_workspace/log.md` | 依赖安装、版本管理、规则与变更追溯 |

---

## 3. 目录结构（代码与文档放哪）

| 路径 | 作用（一句话） |
| --- | --- |
| `system/` | **所有要运行的程序**（训练、推理、网页、脚本）；Streamlit 实现分层在 `system/web_ui/`（`pages/` 按页，`cached_pipeline.py` 评估与缓存） |
| `system/other/` | 已归档的历史对照代码与离线脚本（默认不参与当前前端主链路） |
| `project-info/` | **给人看的正式文档**（需求总述、本架构、各模块说明） |
| `project_workspace/` | **协作草稿、会话产出**：当你**不需要**把内容整理进 `project-info` 时，可把 AI 生成的资料放这里 |
| `INDEX.md`（根目录） | **文档导航**：从索引跳到各 `project-info` 文件 |
| `data/` | 数据集（默认不直接改，见边界） |
| `project_workspace/log.md` | 变更记录（只追加） |

**模块文档入口**：根目录 [INDEX.md](../INDEX.md)。

---

## 4. 数据库设计

- **没有**传统意义上的 MySQL/PostgreSQL 数据库。  
- **演示向存储**：识别历史可为 JSON 文件（见 `system/history/` 与 [application.md](application.md)）。  
- 论文实验以**固定划分 + 可复现脚本**为主，不依赖数据库。

---

## 5. “接口”说明（不是网站 API）

- 本项目**不以 REST API** 为主对外提供服务。  
- 代码里的“接口”主要指 **Python 函数/类**之间的调用关系（例如预处理 → 降维 → 匹配）。  
- 各模块推荐的入口符号写在对应 `project-info/*.md` 的「代码入口」表里。

---

## 6. 数据流（从图片到结果）

用一句话串起来：

**原始人脸图 → 预处理成向量 → PCA/KPCA（或 CNN）得到特征 → 与训练集比对 → 输出身份与距离/分数 → 可选写入历史 JSON。**

Streamlit 中选 **KPCA** 时，手搓 `KPCA.py` 支持三种核（`rbf`/`poly`/`sigmoid`），并参与全量拟合缓存键，详见 [kpca.md](kpca.md)。

---

## 7. 安全性与配置

- **API 密钥**（如 Kimi/智谱）：放在本机 `.env`，**不要提交 Git**；键名模板见根目录 `.env.example`（复制为 `.env` 后填写，参见 [config.md](config.md)）。  
- **日志与历史**：不写敏感个人信息明文。  
- **边界**：`data/`、`Lin_try/` 禁止直接修改；详见 [change-boundary.md](change-boundary.md)。

---

## 8. 与产品需求文档的关系

- [product-requirements.md](product-requirements.md) 回答 **做什么**。  
- 本文回答 **怎么组织与技术上怎么实现（通俗版）**。  
- 具体函数名与改码指引见各模块 md。

---

## 9. 可扩展性要求（架构设计）

- 架构应支持“在当前结构上新增需求”，而不是推倒重来。  
- 新需求优先通过新增模块、扩展分支或追加文档条目实现，避免破坏既有流程与历史需求。  
- 每次新增需求都需补充：受影响层次、受影响模块、兼容性说明、回归验证点。  
- 对外文档（需求/功能）保持向后兼容：旧流程仍可按原说明运行，新流程通过新增章节体现。
