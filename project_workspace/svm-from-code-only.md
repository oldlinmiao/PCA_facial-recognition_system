# system/SVM.py 源码级详解文档

> **说明**：本文档仅基于 `system/SVM.py` 单文件内容推导撰写，不依赖项目其他文件。

---

## 一、文件概述

`system/SVM.py` 实现了一个**纯 NumPy 手写多分类线性 SVM**，用于在降维后的特征空间上进行人脸识别分类。文件提供三个对外接口：

| 接口 | 类型 | 作用 |
|------|------|------|
| `LinearSVM` | 类 | 核心分类器，支持训练、决策分数计算、预测 |
| `fit_linear_svm()` | 函数 | 系统训练入口，连接上游降维模型 |
| `decision_scores_one_sample()` | 函数 | 单样本推理入口，返回各类别决策分数 |

**依赖**：仅依赖 `numpy`，以及同目录下的 `PCA.PcaModel`、`KPCA.KpcaModel`（类型约束用）和 `debug_log`（日志记录用）。

---

## 二、核心类：`LinearSVM`

### 2.1 设计定位

`LinearSVM` 是一个**多分类线性支持向量机**，采用**显式多类 Hinge Loss + L2 正则**，通过**随机梯度下降（SGD）**优化。它不使用 scikit-learn，也不采用 OvR/OvO 多类策略，而是维护一个统一的权重矩阵 $W$ 对所有类别同时打分。

### 2.2 类初始化（`__init__`）

```python
LinearSVM(
    n_classes: int,      # 类别数 C
    n_features: int,     # 特征维度 k
    lambda_reg=1e-2,     # L2 正则化系数 λ
    lr=1e-2,             # 初始学习率 η
    delta=1.0,           # Hinge Loss 间隔 δ
    random_state=42,     # 随机种子
)
```

**内部状态**：

| 成员 | 形状 | 说明 |
|------|------|------|
| `self.W` | $(C, k)$ | 权重矩阵，每行对应一个类别的权重向量，使用小值高斯随机初始化（$10^{-3} \cdot \mathcal{N}(0,1)$） |
| `self.b` | $(C,)$ | 偏置向量，初始化为零向量 |
| `self.lambda_reg` | 标量 | L2 正则化强度 |
| `self.lr` | 标量 | 初始学习率 |
| `self.delta` | 标量 | Hinge Loss 间隔参数 |
| `self.classes_` | $(C,)$ | 类别标签数组（训练时由外部填入） |
| `self.X_mean` | $(k,)$ | 训练集均值（训练时计算，推理时复用） |
| `self.X_std` | $(k,)$ | 训练集标准差（训练时计算，推理时复用） |

### 2.3 标准化（`_scale`）

训练前和推理前都要对输入做标准化：

$$
X' = \frac{X - X_{mean}}{X_{std} + 10^{-12}}
$$

其中 $10^{-12}$ 是为了避免除以零。注意：`X_mean` 和 `X_std` 是在训练阶段基于训练集计算的，推理阶段直接使用训练集的统计量，**而不是重新计算**。

### 2.4 训练（`fit`）

#### 目标函数

代码注释中明确给出的优化目标：

$$
\mathcal{L} = \frac{1}{N}\sum_{i=1}^{N}\sum_{j \neq y_i}\max\bigl(0, s_j(x_i) - s_{y_i}(x_i) + \delta\bigr) + \frac{\lambda}{2}\|W\|_F^2
$$

其中：
- $s(x) = W x^\top + b$ 是分数向量（代码中为 `scores = X_batch @ self.W.T + self.b`）
- $s_j(x_i)$ 是第 $i$ 个样本在第 $j$ 类的分数
- $s_{y_i}(x_i)$ 是真实类别的分数
- $\delta$ 是间隔（默认 1.0）
- $\lambda$ 是 L2 正则系数（默认 $10^{-2}$）

#### 训练流程

**Step 1 — 计算标准化统计量**
```python
self.X_mean = np.mean(X_train, axis=0)
self.X_std = np.std(X_train, axis=0)
```

**Step 2 — Epoch 循环**

外层循环 `for epoch in range(epochs)`，默认 200 轮（但系统入口 `fit_linear_svm` 中传入的是 120）。

**Step 3 — 学习率衰减**

每 40 个 epoch 学习率减半：

$$
\eta_t = \eta_0 \cdot 0.5^{\lfloor t / 40 \rfloor}
$$

对应代码：
```python
current_lr = self.lr * (0.5 ** (epoch // 40))
```

**Step 4 — Mini-batch 循环**

每个 epoch 先随机打乱样本索引（`shuffle=True` 时），然后按 `batch_size`（默认 32）切分批次：

```python
for start in range(0, n_samples, batch_size):
    batch_idx = indices[start : start + batch_size]
    X_batch = self._scale(X_train[batch_idx])  # 标准化后的 batch
    y_batch = y_train_idx[batch_idx]            # 对应的标签索引
```

**Step 5 — 前向传播：计算分数**

```python
scores = X_batch @ self.W.T + self.b
```

形状：$(n_{batch}, C)$，每行是一个样本在所有类别上的分数。

**Step 6 — 取出真实类别分数**

```python
correct_scores = scores[np.arange(n_batch), y_batch].reshape(-1, 1)
```

形状：$(n_{batch}, 1)$。

**Step 7 — 计算 Margin**

```python
margins = np.maximum(0.0, scores - correct_scores + self.delta)
margins[np.arange(n_batch), y_batch] = 0.0
```

对真实类别手动置零，因为它不参与损失计算。`margins` 形状 $(n_{batch}, C)$，表示每个样本在每个非真实类别上的"违规程度"。

**Step 8 — 构造梯度掩码**

```python
binary = (margins > 0.0).astype(np.float64)
row_sum = np.sum(binary, axis=1)
binary[np.arange(n_batch), y_batch] = -row_sum
```

这一步是核心：
- 如果某类别的 margin > 0（产生了损失），该位置记为 1
- 真实类别位置记为 **负的该行正数之和**，这是为了梯度平衡

**Step 9 — 计算梯度**

```python
dW = (binary.T @ X_batch) / n_batch + self.lambda_reg * self.W
db = np.sum(binary, axis=0) / n_batch
```

$\partial \mathcal{L} / \partial W$ 的第一项来自 Hinge Loss，第二项来自 L2 正则；$\partial \mathcal{L} / \partial b$ 仅来自 Hinge Loss。

**Step 10 — 参数更新**

```python
self.W -= current_lr * dW
self.b -= current_lr * db
```

#### 训练返回值

`fit` 方法返回 `self`，支持链式调用，例如：
```python
clf = LinearSVM(...).fit(X, y)
```

### 2.5 决策函数（`decision_function`）

对新样本 $X$ 计算各类别的决策分数：

```python
X2d = np.asarray(X, dtype=np.float64)
X2d = self._scale(X2d)          # 使用训练阶段缓存的 mean/std
return X2d @ self.W.T + self.b  # 形状 (n_samples, C)
```

注意：**推理时必须使用训练集的统计量进行标准化**，不能用测试集自己的均值标准差，否则会造成信息泄露。

### 2.6 预测（`predict`）

```python
scores = self.decision_function(X)
pred_idx = np.argmax(scores, axis=1)
return self.classes_[pred_idx]
```

取分数最高的类别索引，然后通过 `self.classes_` 映射回原始标签（字符串或整数）。

---

## 三、辅助函数与系统接口

### 3.1 `_encode_labels`

```python
def _encode_labels(train_labels: Sequence[Union[str, int]]) -> tuple[np.ndarray, np.ndarray]
```

将字符串/整数标签编码为整数索引：

```python
y = np.asarray(train_labels, dtype=object)
classes, y_idx = np.unique(y, return_inverse=True)
```

- `classes`：按字母序排列的唯一标签数组，如 `["person_01", "person_02", ...]`
- `y_idx`：每个样本对应的 0-based 类别索引

**为什么用 `np.unique`？** 它自动排序并建立稳定的映射，保证每次运行类别到索引的对应关系一致。

### 3.2 `fit_linear_svm`

这是系统的**训练入口函数**，连接降维模块和 SVM 分类器。

```python
def fit_linear_svm(
    model: Union[PcaModel, KpcaModel],
    train_labels: list[str],
) -> LinearSVM
```

**内部执行流程**：

1. **提取训练特征**：`X = np.asarray(model.train_projections.T, dtype=np.float64)`
   - 输入 `model.train_projections` 的形状是 $(k, n)$（每列一个样本）
   - 转置后变为 $(n, k)$（每行一个样本），符合 `LinearSVM.fit` 的输入约定

2. **编码标签**：`classes, y_idx = _encode_labels(train_labels)`

3. **初始化分类器**：
   ```python
   clf = LinearSVM(
       n_classes=len(classes),
       n_features=X.shape[1],
       lambda_reg=1e-2,
       lr=1e-2,
   )
   clf.classes_ = classes
   ```

4. **执行训练**：`clf.fit(X, y_idx, epochs=120, batch_size=32)`

5. **训练准确率统计**（可选，用于日志）：
   ```python
   train_pred = clf.predict(X)
   train_acc = np.mean(train_pred == train_labels)
   ```
   训练完成后调用 `debug_log` 记录：样本数、特征数、类别数、超参数、训练准确率。

6. **返回分类器**：`return clf`

**默认超参**（硬编码在函数中）：

| 参数 | 值 |
|------|-----|
| `epochs` | 120 |
| `batch_size` | 32 |
| `lambda_reg` | $10^{-2}$ |
| `lr` | $10^{-2}$ |

### 3.3 `decision_scores_one_sample`

这是系统的**单样本推理入口**。

```python
def decision_scores_one_sample(clf: LinearSVM, q_proj: np.ndarray) -> np.ndarray
```

**参数**：
- `clf`：训练好的 `LinearSVM` 实例
- `q_proj`：单个样本的投影特征，形状 $(k, 1)$（列向量）

**内部处理**：

1. 类型转换：`np.asarray(q_proj, dtype=np.float64)`
2. reshape 为行向量：`reshape(1, -1)`，形状变为 $(1, k)$
3. 调用决策函数：`clf.decision_function(z)[0]`
4. 返回形状为 $(C,)$ 的分数向量

**为什么需要 `reshape`？**

因为 `decision_function` 设计上接受二维输入 $(n_{samples}, k)$，即使是单样本也要包装成 $(1, k)$，输出 $(1, C)$，然后取 `[0]` 得到 $(C,)$。

---

## 四、数据形状全览

仅基于 `SVM.py` 内部推导的矩阵形状：

| 变量/对象 | 来源 | 形状 | 说明 |
|-----------|------|------|------|
| `model.train_projections` | 外部传入 | $(k, n)$ | 每列一个训练样本的投影 |
| `X` | `model.train_projections.T` | $(n, k)$ | SVM 训练输入，每行一个样本 |
| `y_idx` | `_encode_labels` | $(n,)$ | 整数类别索引 |
| `clf.W` | `__init__` | $(C, k)$ | 权重矩阵 |
| `clf.b` | `__init__` | $(C,)$ | 偏置向量 |
| `X_batch` | `fit` 内切片 | $(n_{batch}, k)$ | Mini-batch 样本 |
| `scores` | 前向传播 | $(n_{batch}, C)$ | 所有类别的分数 |
| `correct_scores` | 索引提取 | $(n_{batch}, 1)$ | 真实类别的分数 |
| `margins` | 计算 | $(n_{batch}, C)$ | Hinge Loss 中间量 |
| `binary` | 掩码 | $(n_{batch}, C)$ | 梯度计算掩码 |
| `q_proj` | 外部传入 | $(k, 1)$ | 单样本投影（列向量） |
| `z` | reshape 后 | $(1, k)$ | 单样本行向量 |
| 返回值 | `decision_scores_one_sample` | $(C,)$ | 各类别决策分数 |

---

## 五、数学公式速查（全部来自代码注释与实现）

### 5.1 线性判别函数

$$
s(x) = W x^\top + b \quad \text{或等价地} \quad s(x) = x W^\top + b
$$

（代码中使用 `X @ W.T + b`，即第二种形式）

### 5.2 多类 Hinge Loss

对单个样本：

$$
\ell(x_i, y_i) = \sum_{j \neq y_i} \max\bigl(0, s_j(x_i) - s_{y_i}(x_i) + \delta\bigr)
$$

对全部训练集 + L2 正则：

$$
\mathcal{L} = \frac{1}{N}\sum_{i=1}^{N}\ell(x_i, y_i) + \frac{\lambda}{2}\|W\|_F^2
$$

### 5.3 标准化

$$
X'_{i,j} = \frac{X_{i,j} - \mu_j}{\sigma_j + 10^{-12}}
$$

其中 $\mu_j$ 是第 $j$ 维特征的均值，$\sigma_j$ 是标准差。

### 5.4 学习率衰减

$$
\eta^{(t)} = \eta_0 \cdot 0.5^{\lfloor t / 40 \rfloor}
$$

$t$ 为当前 epoch 序号（从 0 开始）。

### 5.5 预测规则

$$
\hat{y} = \arg\max_{c \in \{0, 1, \dots, C-1\}} s_c(x)
$$

---

## 六、使用示例（基于代码反推）

### 6.1 训练一个 SVM 分类器

```python
import numpy as np
from SVM import fit_linear_svm

# 假设 model 是已训练好的 PCA/KPCA 模型
# model.train_projections 形状为 (k, n)
# train_labels 是长度为 n 的字符串列表

clf = fit_linear_svm(model, train_labels)
# 返回的 clf 是 LinearSVM 实例，可直接用于预测
```

### 6.2 获取单样本的决策分数

```python
from SVM import decision_scores_one_sample

# q_proj 是降维后的单个样本投影，形状 (k, 1)
scores = decision_scores_one_sample(clf, q_proj)
# scores 形状 (C,)，scores[i] 越大表示越可能属于第 i 类
```

### 6.3 手动使用 LinearSVM 类

```python
from SVM import LinearSVM
import numpy as np

# 构造随机数据：100 个样本，50 维特征，10 个类别
n, k, C = 100, 50, 10
X = np.random.randn(n, k)
y = np.random.randint(0, C, size=n)

# 训练
clf = LinearSVM(n_classes=C, n_features=k, lambda_reg=1e-2, lr=1e-2)
clf.classes_ = np.array([f"class_{i}" for i in range(C)])
clf.fit(X, y, epochs=120, batch_size=32)

# 预测
scores = clf.decision_function(X[:5])  # (5, C)
preds = clf.predict(X[:5])             # (5,)，字符串标签
```

---

## 七、参数调优边界（基于代码硬编码）

从 `fit_linear_svm` 和 `LinearSVM.__init__` 中提取的可调参数：

| 参数 | 位置 | 默认值 | 影响 |
|------|------|--------|------|
| `lambda_reg` | `__init__` | $10^{-2}$ | L2 正则化强度。越大模型越简单（权重更小），抗过拟合能力越强 |
| `lr` | `__init__` | $10^{-2}$ | 初始学习率。过大可能震荡不收敛，过小收敛慢 |
| `delta` | `__init__` | 1.0 | Hinge Loss 间隔。越大对分类间隔要求越严格 |
| `epochs` | `fit` / `fit_linear_svm` | 120 | SGD 迭代轮数。数据集大/复杂时需增加 |
| `batch_size` | `fit` / `fit_linear_svm` | 32 | Mini-batch 大小。影响梯度噪声和内存占用 |
| `random_state` | `__init__` | 42 | 权重初始化随机种子。固定以保证结果可复现 |

**注意**：若要从系统入口 `fit_linear_svm` 修改这些参数，需要直接修改函数内部硬编码的值，或改用 `LinearSVM` 类手动训练。

---

## 八、实现特点总结

1. **纯 NumPy 实现**：无 scikit-learn 依赖，轻量可控
2. **显式多类 Hinge Loss**：单模型直接优化多类目标，非 OvR/OvO
3. **SGD 优化器**：支持 Mini-batch、随机打乱、学习率衰减
4. **内置标准化**：训练时缓存统计量，推理时自动应用
5. **类型安全**：使用 Python 3 类型注解（`from __future__ import annotations`）
6. **调试日志**：`fit_linear_svm` 完成后自动记录训练状态到 `debug_log`
