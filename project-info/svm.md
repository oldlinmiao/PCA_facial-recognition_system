# 模块：线性 SVM（投影空间，完整流程版）

## 1) 职责
本模块在 PCA / KPCA（手搓）生成的低维投影特征上训练线性 SVM，用于多类人脸识别。  
在推理阶段输出每一类的决策分数（decision score），供网页端展示预测结果与置信信息。

---

## 2) 代码入口
| 文件 | 关键符号 | 作用 |
| --- | --- | --- |
| `system/SVM.py` | `LinearSVM`、`fit_linear_svm(model, train_labels)` | 训练线性 SVM |
| `system/SVM.py` | `decision_scores_one_sample(clf, q_proj)` | 对单样本输出各类 decision score |
| `system/web_ui/cached_pipeline.py` | `prepare_pca_classifier_bundle`、`evaluate_configuration`、`_evaluate_core` | 网页流水线：降维 bundle、选 SVM 时内部调用 `fit_linear_svm`；固定划分评测 |
| `system/classifier_heads.py` | `topk_by_svm_scores` | Top-k 展示：按 decision score 排序，内部调用 `decision_scores_one_sample` |
| `system/inference.py` | `project_face`、`match_face_identity`、`evaluate_predictions` | 投影与批预测统计（与分类器分支配合） |
| `system/web_app.py` | （薄入口） | 仅转 `web_ui.app.main()`；**不含** SVM 训练/推理逻辑 |

---

## 3) 关键变量说明（与代码形状对齐）
| 变量 | 含义 | 典型形状 |
| --- | --- | --- |
| `model.train_projections` | 降维后的训练投影（每列一个训练样本） | `(k, n)` |
| `X` | SVM 训练输入矩阵（每行一个训练样本） | `(n, k)` |
| `y` | 训练标签向量 | `(n,)` |
| `clf` | 训练后的分类器（`system/SVM.py` 内手写的 `LinearSVM`） | 对象 |
| `q_proj` | 单个查询样本投影（列向量） | `(k, 1)` |
| `z` | reshape 后的单样本行向量 | `(1, k)` |
| `scores` | 各类别决策分数 | `(n_classes,)` |
| `\hat{y}` | 预测类别 | 标量 |

---

## 4) 完整实现流程（Step 1-8）

### Step 1. 读取降维模块输出
SVM 不直接处理原始图像，而是读取 PCA/KPCA 模型中的投影特征：

$$
Z_{train} \in \mathbb{R}^{k \times n}
$$

其中第 $j$ 列是第 $j$ 个训练样本在降维空间中的特征。

对应代码：`fit_linear_svm` 中 `model.train_projections`。

### Step 2. 调整样本矩阵方向与标签编码
本实现约定**每行一个样本**（与常见矩阵习惯一致），因此先转置投影：

$$
X = Z_{train}^{\top} \in \mathbb{R}^{n \times k}
$$

标签经 `_encode_labels` 映射为类别索引 `y_idx ∈ {0,\dots,C-1}^n`，并保存 `classes_` 供预测时还原字符串标签。

对应代码：`X = model.train_projections.T`，`_encode_labels(train_labels)`。

### Step 3. 构造线性多类分类器（手写 `LinearSVM`）
**不使用** `scikit-learn`。`LinearSVM` 维护权重矩阵 $W \in \mathbb{R}^{C \times k}$ 与偏置 $b \in \mathbb{R}^{C}$，对样本 $x \in \mathbb{R}^k$（行向量）定义分数：

$$
s_c(x) = W_c^{\top} x + b_c,\quad s(x) \in \mathbb{R}^{C}
$$

其中 $W_c$ 为 $W$ 的第 $c$ 行（与代码 `scores = X @ W.T + b` 一致）。

### Step 4. 训练：SGD 最小化多类 hinge + L2 正则
优化目标与 `LinearSVM` 文档字符串一致：

$$
\mathcal{L} = \frac{1}{N}\sum_{i=1}^{N}\sum_{j\neq y_i}\max\bigl(0,\ s_j(x_i)-s_{y_i}(x_i)+\delta\bigr) + \frac{\lambda}{2}\|W\|_F^2
$$

其中 $\delta$ 为间隔 margin（代码参数 `delta`，默认 `1.0`），$\lambda$ 为 L2 系数（代码参数 `lambda_reg`），学习率 `lr`，按 mini-batch 随机梯度下降迭代 `epochs` 轮（`batch_size` 可配）。

**说明**：这是**显式多类 hinge** + **SGD**，不是 `sklearn.svm.SVC` 的对偶求解或 OvR 多个二分类器；文档后文「软间隔原始问题」等仍可作为背景理论，但与当前数值求解路径不同。

对应代码：`LinearSVM.fit(...)`。

实现细节（与当前代码一致）：
- 训练前先用训练集做标准化统计并缓存：`X_mean`、`X_std`；
- 训练与推理都使用同一标准化：

$$
X'=\frac{X-X_{mean}}{X_{std}+10^{-12}}
$$

- 学习率采用分段衰减（每 40 epoch 衰减为一半）：

$$
\eta_t=\eta_0\cdot 0.5^{\lfloor t/40 \rfloor}
$$

- `fit_linear_svm` 的当前默认训练超参为 `epochs=120`、`batch_size=32`、`lambda_reg=1e-2`、`lr=1e-2`。

### Step 5. 训练后得到判别函数
对每一类 $c$ 有线性分数 $s_c(x)=W_c^{\top}x+b_c$。多类预测为：

$$
\hat{y} = \arg\max_{c} s_c(x)
$$

对应代码：`LinearSVM.predict`（`argmax` 后在 `classes_` 上取标签）。

### Step 6. 推理前处理单样本特征
输入 `q_proj` 是列向量 `(k,1)`，需改为单行样本 `(1,k)`：

$$
z = \text{reshape}(q\_{proj}, (1,k))
$$

对应代码：`decision_scores_one_sample` 内 `z = q_proj.reshape(1, -1)`。

### Step 7. 计算各类别决策分数（分数越大越好）
调用 `LinearSVM.decision_function(z)` 得到每个类别的分数向量：

$$
s(x)=[f_1(x), f_2(x), \dots, f_C(x)]
$$

其中 $C$ 是类别数。分数越大，表示样本更偏向该类超平面的正侧（更“属于该类”）。
Top-$2$ 获取应直接按分数降序取前两类：

$$
\text{Top2}=\operatorname{argsort}(s(x))_{desc}[0:2]
$$

注意：**不需要取绝对值**。`decision_function` 的正值越大，表示该类置信越高；负值表示位于该类超平面负侧。

对应代码：`clf.decision_function(z)[0]`（`clf` 类型为 `LinearSVM`）。

### Step 8. 输出最终类别并返回展示信息
预测类别由最大分数决定：

$$
\hat{y}=\arg\max_{c\in\{1,\dots,C\}} f_c(x)
$$

网页端会展示预测标签，并可结合分数排序展示 Top-2 最可能类别（直接按分数从大到小）。

---

## 5) 核心数学公式汇总

### 5.1 线性判别函数
$$
f(x)=w^{\top}x+b
$$

### 5.2 几何间隔与最大间隔思想
点到超平面距离（有符号）：

$$
\text{dist}(x,\mathcal{H})=\frac{w^{\top}x+b}{\|w\|_2}
$$

最大间隔思想等价于最小化 $\frac{1}{2}\|w\|_2^2$。

### 5.3 软间隔原始问题
$$
\min_{w,b,\xi}\ \frac{1}{2}\|w\|_2^2 + C\sum_{i=1}^{n}\xi_i,\quad
y_i(w^{\top}x_i+b)\ge 1-\xi_i,\ \xi_i\ge 0
$$

### 5.4 hinge loss 视角（等价经验风险表达）
对单样本：

$$
\ell_{\text{hinge}}(x_i,y_i)=\max(0,1-y_i f(x_i))
$$

可写为正则化经验风险：

$$
\min_{w,b}\ \frac{1}{2}\|w\|_2^2 + C\sum_{i=1}^{n}\max(0,1-y_i(w^{\top}x_i+b))
$$

### 5.5 多类决策（本实现）
对分数向量 $s(x)=[s_1(x),\dots,s_C(x)]$：

$$
\hat{y}=\arg\max_c s_c(x)
$$

（与 OvR 多个二分类器在形式上同为「每类一分数再 argmax」，但本项目的 $s_c$ 来自**单一矩阵 $W,b$** 的前向计算 + **多类 hinge SGD** 训练，并非 `SVC` 的 OvR 子模型。）

---

## 6) 与本项目整体链路的关系
完整链路如下：

1. `preprocess`：图像预处理与向量化  
2. `PCA` / `KPCA`：得到低维投影特征  
3. `SVM`：在投影空间训练线性分类器（网页侧由 `cached_pipeline.prepare_pca_classifier_bundle` 在选 SVM 时触发 `fit_linear_svm`）  
4. `inference` + `classifier_heads`：查询样本投影后，欧氏或 SVM 分数分支得到 Top-1 / Top-k；评测由 `cached_pipeline.evaluate_configuration` / `_evaluate_core` 聚合

说明：SVM 的输入是“降维特征”，不是原图像素；因此 `k`（主成分数）会直接影响 SVM 分类效果。

---

## 7) 依赖与边界
- **依赖库**：`numpy`；**不依赖** `scikit-learn`（SVM 为仓库内手写实现）
- **上游依赖**：`PcaModel` / `KpcaModel` 的 `train_projections`
- **下游调用**：Streamlit 路径下 `web_ui/cached_pipeline.py`（训练 bundle + 评测）；展示用 Top-k 经 `classifier_heads.topk_by_svm_scores` → `decision_scores_one_sample`
- **边界说明**：本模块只负责“训练与打分”，不负责图像预处理与降维拟合

---

## 8) 参数与调优建议（工程侧）
- `lambda_reg`：L2 强度，增大则权重更小、更平滑，过小可能过拟合。
- `lr`、`epochs`、`batch_size`：SGD 收敛与稳定性；学习率过大易震荡，过小则欠拟合或训练慢。
- `delta`：多类 hinge 的间隔项，与经典 hinge 中 margin 含义类似。
- `k`（来自 PCA/KPCA）：过小会损失判别信息，过大可能引入噪声。
- 类别不平衡时当前实现未内置 class weight；若需加权需改 `LinearSVM.fit` 的损失并同步文档。

---

## 9) 修改指引
- 若修改损失（如改为 OvR 二分类、核 SVM）或优化器，必须同步本文件公式与流程描述。
- 若修改输入特征来源或形状，必须同步 Step 1-2 的矩阵形状说明。
- 若调整网页侧何时训练 SVM、缓存键或 Top-k 口径，同步 `web_ui/cached_pipeline.py`、`classifier_heads.py` 与 [application.md](application.md)。
- 若新增概率输出（如对分数做 softmax / Platt），需补充校准与解释边界。

---

## 10) 实现记录要求
- 记录“特征来源 -> 训练参数 -> 推理输出”的完整链路。
- 记录每次实验的 `k`、`lambda_reg`/`lr`/`epochs`、数据集划分与准确率，避免结果不可复现。
- 任何影响分类逻辑的改动都要同步更新本文件的公式与步骤。
