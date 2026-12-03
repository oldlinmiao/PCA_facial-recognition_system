# 模块：投影与匹配（详细版）

## 1) 职责
对单样本执行 PCA / **手搓 KPCA** 投影后，将样本交给分类器（欧氏距离 / SVM）得到预测结果；评估层独立统计准确率与其它指标。

---

## 2) 代码入口
| 文件 | 关键符号 |
| --- | --- |
| `system/inference.py` | `project_image`、`project_face`、`match_face_identity`、`best_train_index_for_label`、`top2_nearest_training_samples`、`evaluate_predictions` |
| `system/classifier_heads.py` | `topk_by_euclidean`、`topk_by_svm_scores`（分类器层） |
| `system/web_ui/top2.py` | 兼容转发入口（核心 Top-2 已收敛到 `inference.py`） |

---

## 3) 关键变量说明
| 变量 | 含义 | 典型形状 |
| --- | --- | --- |
| `q` | 查询样本投影向量 | `(k,1)` |
| `train_projections` | 训练样本投影矩阵 | `(k,n)` |
| `dists` | 到每个训练样本的距离 | `(n,)` |
| `idx` | 最近邻下标 | 标量 |

---

## 4) 完整实现流程（Step）

### Step 1. 选择降维分支并投影
按 `dim_red` 进入 PCA 或手搓 KPCA 投影函数，得到 `q`。  
**KPCA**：使用 `KPCA.project_kpca`；核类型与训练一致（由网页选择的 `kpca_kernel` 在拟合时已写入 `KpcaModel`）。

### Step 2. 分类器决策（欧氏 / SVM）
将投影向量交给分类器层：
- 欧氏距离分类器：按距离从小到大排序；
- SVM 分类器：按决策分数从大到小排序。

### Step 3. 决策标签（Top-1）
$$
\hat y=\text{Top-1}(q)
$$

### Step 4. 统计准确率（评估层）
$$
\text{accuracy}=\frac{\text{correct}}{\text{total}}
$$

在 Top-1 / Top-2 口径下，统一统计三项：

$$
\text{Top-1准确率}=\frac{\#(Top1=GT)}{N}
$$

$$
\text{Top-2准确率}=\frac{\#(Top2=GT)}{N}
$$

$$
\text{双正确率}=\frac{\#(Top1=GT\ \wedge\ Top2=GT)}{N}
$$

### Step 5. （演示页）Top-2 训练样本
与 Top-1 同源：通过分类器层的排序结果取前两项，展示 Top-1/Top-2 候选身份（见 PRD）。核心实现在 `inference.py`，`web_ui/top2.py` 仅保留兼容转发，**不是**「每类取代表再比」的简化。

---

## 5) 关键公式
- 最近邻距离：$d_i=\|q-z_i\|_2$
- 欧氏分类器 Top-1：$\hat y=\arg\min_i d_i$
- 准确率：$accuracy=correct/total$
- Top-1准确率：$\#(Top1=GT)/N$
- Top-2准确率：$\#(Top2=GT)/N$
- 双正确率：$\#(Top1=GT\land Top2=GT)/N$

---

## 6) 依赖关系
- **依赖**：`PCA.py`、`KPCA.py`
- **被调用**：`main.py`、`web_ui/cached_pipeline.py`、`web_ui/pages/test_page.py`、`web_ui/top2.py`、`SVM.py`

---

## 7) 修改指引
- 新增降维后端时，在 `project_face` / `match_face_identity` 增加分支并同步文档。
- 修改距离度量（欧氏→余弦等）时，同步公式与 UI 说明。

---

## 8) 实现记录要求
- 记录“投影→距离→决策→统计”的完整链路。
- 改公式时补变量释义与代码映射。
