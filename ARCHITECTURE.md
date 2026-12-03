# 架构说明（简）

> **更完整、面向非技术读者的说明**见 [project-info/technical-architecture.md](project-info/technical-architecture.md)。  
> **产品要做什么**见 [project-info/product-requirements.md](project-info/product-requirements.md)。

## 定位
基于 PCA/KPCA 降维 + 最近邻或**手搓线性 SVM**（`system/SVM.py`，SGD + 多类 hinge）/ CNN 的人脸识别研究与演示系统；主代码在 `system/`。

## 分层
| 层 | 职责 | 典型入口 |
| --- | --- | --- |
| 数据 | 多数据集统一划分与采样 | `system/test_datasets/` |
| 预处理 | 灰度、缩放、均衡、归一化 | `system/preprocess.py` |
| 表示学习 | PCA / 手搓 KPCA 拟合与投影（可选 `rbf`/`poly`/`sigmoid`） | `system/PCA.py`、`system/KPCA.py` |
| 分类/匹配 | 最近邻、手搓线性 SVM、CNN 特征 NN | `system/inference.py`、`system/SVM.py`、`system/CNN.py` |
| 应用 | CLI 基线、Streamlit 单页（人脸识别） | `system/main.py`、`start.py`、`web_app.py`、`system/web_ui/` |
| 配置 | `.env` 与 API 键自检 | `system/config.py`、`check_api_config.py` |

```mermaid
flowchart TB
  subgraph L1["数据层"]
    D1["test_datasets：划分与采样"]
  end
  subgraph L2["预处理"]
    D2["preprocess：灰度 / 缩放 / 均衡 / 归一化"]
  end
  subgraph L3["表示学习"]
    D3["PCA / KPCA（rbf · poly · sigmoid）"]
  end
  subgraph L4["分类 / 匹配"]
    D4["最近邻 · 手搓线性 SVM · CNN 特征 + NN"]
  end
  subgraph L5["应用"]
    D5["main / start / web_app / web_ui"]
  end
  subgraph L6["配置"]
    D6["config · check_api_config（.env）"]
  end
  L1 --> L2 --> L3 --> L4 --> L5
  L6 -.-> L5
```

## 数据流（概念）
原始图像 → 预处理向量 → 降维投影（或 CNN 嵌入）→ 与训练集比对 → 标签与距离/分数 → 可选写入 `system/history/`。

Yale B 数据源约束：固定读取 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）/`；该固定目录内兼容 `yaleB*` 子目录式与 `CroppedYalePNG` 平铺命名式两种布局。

```mermaid
flowchart LR
  A["原始图像"] --> B["预处理向量"]
  B --> C{"表示"}
  C -->|经典管线| D["PCA / KPCA 投影"]
  C -->|深度学习| E["CNN 嵌入"]
  D --> F["与训练集比对"]
  E --> F
  F --> G["标签 · 距离 / 分数"]
  G --> H[("system/history（可选）")]
```

## 仓库边界
- 可改：`system/`、根目录与 `project-info/` 文档、`project_workspace/`（需求整理与协作沉淀；`log.md` 仅追加）、`.cursor/rules/`（按边界）。
- 禁改：`data/`、`Lin_try/`（见 `project-info/change-boundary.md`）。
- 说明：非当前前端主链路的历史对照/离线脚本已归档到 `system/other/`。

```mermaid
flowchart TB
  subgraph OK["可改（按 change-boundary）"]
    O1["system/**"]
    O2["project-info/** · 根目录 ARCHITECTURE / INDEX / REQUIREMENTS"]
    O3["project_workspace/**（log.md 仅追加）"]
    O4[".cursor/rules/**（子目录约束见边界说明）"]
  end
  subgraph NO["禁改"]
    N1["data/**"]
    N2["Lin_try/**（只读参考）"]
  end
  subgraph NOTE["说明"]
    M1["历史对照 / 离线脚本 → system/other/"]
  end
```
