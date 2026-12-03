# 支持向量机（SVM）在本系统中的实现详解

## 一、本系统使用的 SVM 类型

本系统采用的是**线性支持向量机（Linear SVM）**，具体特征如下：

| 特性 | 本系统实现 |
|------|-----------|
| **类型** | 线性 SVM（非核 SVM） |
| **实现方式** | 纯 NumPy 手写实现，**不依赖 scikit-learn** |
| **优化算法** | 随机梯度下降（SGD, Stochastic Gradient Descent） |
| **损失函数** | 多类 Hinge Loss（Multi-class Hinge Loss） |
| **多类策略** | 单模型多类输出（One-vs-Rest 的分数形式，但非独立二分类器） |
| **输入特征** | PCA 或 KPCA 降维后的低维投影特征 |
| **输出形式** | 每个类别的决策分数（Decision Score），分数越高表示越可能属于该类 |

### 为什么是线性 SVM？

原始人脸图像通常是 $64 \times 64 = 4096$ 维甚至更高。直接在高维像素空间训练 SVM：
- 维度灾难：计算开销大，容易过拟合
- 噪声敏感：像素级冗余信息多

因此，本系统先将图像通过 **PCA（主成分分析）** 或 **KPCA（核主成分分析）** 投影到低维空间（通常 $k = 25 \sim 500$ 维），再在该低维特征空间上训练**线性 SVM**。这样既保留了关键判别信息，又大幅降低了分类器的复杂度。

---

## 二、SVM 核心原理

### 2.1 基本思想：最大间隔分类

SVM 的核心思想是找到一个**超平面**，将不同类别的样本分开，并且使得这个超平面到最近样本的距离（间隔 Margin）尽可能大。

对于二分类问题，设超平面为：

$$
f(x) = w^\top x + b = 0
$$

其中：
- $w$ 是超平面的法向量（权重向量）
- $b$ 是偏置项
- $x$ 是样本特征向量

对于线性可分的情况，我们希望找到 $w$ 和 $b$，使得：

$$
y_i(w^\top x_i + b) \geq 1, \quad \forall i
$$

其中 $y_i \in \{-1, +1\}$ 是类别标签。

**几何间隔**（样本到超平面的有符号距离）为：

$$
\text{dist}(x, \mathcal{H}) = \frac{w^\top x + b}{\|w\|_2}
$$

最大化间隔等价于最小化 $\frac{1}{2}\|w\|_2^2$，因此得到**硬间隔 SVM 的优化问题**：

$$
\min_{w, b} \frac{1}{2}\|w\|_2^2 \quad \text{s.t.} \quad y_i(w^\top x_i + b) \geq 1
$$

### 2.2 软间隔与 Hinge Loss

实际数据往往不是完全线性可分的。为此引入**松弛变量** $\xi_i \geq 0$，允许部分样本违反间隔约束：

$$
\min_{w, b, \xi} \frac{1}{2}\|w\|_2^2 + C\sum_{i=1}^{n}\xi_i
$$
$$
\text{s.t.} \quad y_i(w^\top x_i + b) \geq 1 - \xi_i, \quad \xi_i \geq 0
$$

这等价于以下**无约束优化问题**（Hinge Loss 形式）：

$$
\min_{w, b} \frac{1}{2}\|w\|_2^2 + C\sum_{i=1}^{n}\max\bigl(0, 1 - y_i(w^\top x_i + b)\bigr)
$$

其中：
- $\max(0, 1 - y_i f(x_i))$ 称为 **Hinge Loss**（合页损失）
- $C$ 是惩罚系数，控制对误分类的容忍程度
- $\frac{1}{2}\|w\|_2^2$ 是 L2 正则化项，防止过拟合

**Hinge Loss 的直观理解**：
- 当 $y_i f(x_i) \geq 1$（分类正确且间隔足够），损失为 0
- 当 $y_i f(x_i) < 1$（分类错误或间隔不足），损失为 $1 - y_i f(x_i)$

### 2.3 从二分类到多分类

人脸 recognition 是一个多类问题（例如 40 个人就是 40 个类）。本系统采用的是**显式多类 Hinge Loss**，而非多个独立的二分类器。

对于 $C$ 个类别，我们维护一个权重矩阵 $W \in \mathbb{R}^{C \times k}$ 和偏置向量 $b \in \mathbb{R}^C$，对样本 $x \in \mathbb{R}^k$ 计算每个类别的分数：

$$
s_c(x) = W_c^\top x + b_c, \quad c = 1, 2, \dots, C
$$

即：

$$
s(x) = W x + b \in \mathbb{R}^C
$$

**多类 Hinge Loss** 定义为：

$$
\mathcal{L} = \frac{1}{N}\sum_{i=1}^{N}\sum_{j \neq y_i}\max\bigl(0, s_j(x_i) - s_{y_i}(x_i) + \delta\bigr) + \frac{\lambda}{2}\|W\|_F^2
$$

其中：
- $y_i$ 是样本 $x_i$ 的真实类别
- $s_{y_i}(x_i)$ 是真实类别的分数
- $s_j(x_i)$ 是其他类别的分数
- $\delta$ 是间隔参数（本系统默认 $\delta = 1.0$）
- $\lambda$ 是 L2 正则化系数（本系统默认 $\lambda = 10^{-2}$）
- $\|W\|_F^2 = \sum_{c,k} W_{c,k}^2$ 是 Frobenius 范数

**直观理解**：对于每个样本，我们希望真实类别的分数比其他类别至少高出一个间隔 $\delta$。如果某个错误类别的分数与真实类别分数之差小于 $\delta$，就会产生损失。

---

## 三、本系统的公式推导与实现步骤

### 3.1 数据准备：从降维模块获取投影特征

SVM 不直接处理原始图像，而是使用 PCA/KPCA 降维后的特征。

```
原始图像 (64x64=4096维)  →  PCA/KPCA  →  投影特征 (k维)
```

在代码中，`model.train_projections` 的形状为 $(k, n)$，其中：
- $k$：主成分数（降维后的维度）
- $n$：训练样本数

为了符合"每行一个样本"的惯例，需要转置：

$$
X = Z_{train}^\top \in \mathbb{R}^{n \times k}
$$

对应代码（[system/SVM.py:109](system/SVM.py#L109)）：
```python
X = np.asarray(model.train_projections.T, dtype=np.float64)  # 形状 (n, k)
```

### 3.2 标签编码

训练标签是字符串（如 `"person_01"`），需要编码为整数索引：

```python
classes, y_idx = _encode_labels(train_labels)
# classes: 唯一类别名数组，如 ["person_01", "person_02", ...]
# y_idx: 每个样本对应的类别索引，如 [0, 1, 0, 2, ...]
```

### 3.3 模型初始化

初始化权重矩阵 $W$ 和偏置 $b$：

```python
self.W = 1e-3 * rng.standard_normal((n_classes, n_features))  # 小随机数初始化
self.b = np.zeros(n_classes, dtype=np.float64)                # 偏置初始化为0
```

- $W \in \mathbb{R}^{C \times k}$：每行对应一个类别的权重向量
- $b \in \mathbb{R}^C$：每个类别的偏置

### 3.4 训练：SGD 优化多类 Hinge Loss

#### 3.4.1 数据标准化

训练前，先计算训练集的均值和标准差，对输入进行标准化：

$$
X' = \frac{X - X_{mean}}{X_{std} + 10^{-12}}
$$

对应代码（[system/SVM.py:59-60](system/SVM.py#L59-L60)）：
```python
self.X_mean = np.mean(X_train, axis=0)
self.X_std = np.std(X_train, axis=0)
```

**为什么需要标准化？** 不同主成分的量纲可能差异很大，标准化可以加速 SGD 收敛，防止某些特征主导梯度。

#### 3.4.2 学习率衰减策略

采用分段指数衰减，每 40 个 epoch 学习率减半：

$$
\eta_t = \eta_0 \cdot 0.5^{\lfloor t / 40 \rfloor}
$$

对应代码（[system/SVM.py:63](system/SVM.py#L63)）：
```python
current_lr = self.lr * (0.5 ** (epoch // 40))
```

#### 3.4.3 Mini-batch SGD 更新

每个 epoch 随机打乱样本，按 batch 依次更新：

**前向传播**：计算当前 batch 的分数

$$
S = X_{batch} \cdot W^\top + b \in \mathbb{R}^{n_{batch} \times C}
$$

对应代码（[system/SVM.py:71](system/SVM.py#L71)）：
```python
scores = X_batch @ self.W.T + self.b
```

**计算 Margin**：

对于每个样本，取出其真实类别的分数：

```python
correct_scores = scores[np.arange(n_batch), y_batch].reshape(-1, 1)
```

计算所有类别与真实类别的分数差 + 间隔：

```python
margins = np.maximum(0.0, scores - correct_scores + self.delta)
margins[np.arange(n_batch), y_batch] = 0.0  # 真实类别不参与损失
```

**反向传播**：

将 margin 转换为二值掩码（大于0的记为1）：

```python
binary = (margins > 0.0).astype(np.float64)
row_sum = np.sum(binary, axis=1)
binary[np.arange(n_batch), y_batch] = -row_sum
```

计算梯度：

$$
\frac{\partial \mathcal{L}}{\partial W} = \frac{1}{n_{batch}} \cdot \text{binary}^\top \cdot X_{batch} + \lambda \cdot W
$$

$$
\frac{\partial \mathcal{L}}{\partial b} = \frac{1}{n_{batch}} \cdot \sum_{i} \text{binary}_i
$$

对应代码（[system/SVM.py:80-81](system/SVM.py#L80-L81)）：
```python
dW = (binary.T @ X_batch) / n_batch + self.lambda_reg * self.W
db = np.sum(binary, axis=0) / n_batch
```

**参数更新**：

$$
W \leftarrow W - \eta \cdot \frac{\partial \mathcal{L}}{\partial W}
$$

$$
b \leftarrow b - \eta \cdot \frac{\partial \mathcal{L}}{\partial b}
$$

对应代码（[system/SVM.py:83-84](system/SVM.py#L83-L84)）：
```python
self.W -= current_lr * dW
self.b -= current_lr * db
```

### 3.5 推理：计算决策分数

训练完成后，对于新样本 $x$，首先进行相同的标准化，然后计算决策分数：

$$
s(x) = W \cdot x_{scaled} + b \in \mathbb{R}^C
$$

对应代码（[system/SVM.py:87-90](system/SVM.py#L87-L90)）：
```python
def decision_function(self, X: np.ndarray) -> np.ndarray:
    X2d = np.asarray(X, dtype=np.float64)
    X2d = self._scale(X2d)  # 使用训练时缓存的均值和标准差
    return X2d @ self.W.T + self.b
```

### 3.6 预测类别

预测类别为分数最高的类别：

$$
\hat{y} = \arg\max_c s_c(x)
$$

对应代码（[system/SVM.py:92-95](system/SVM.py#L92-L95)）：
```python
def predict(self, X: np.ndarray) -> np.ndarray:
    scores = self.decision_function(X)
    pred_idx = np.argmax(scores, axis=1)
    return self.classes_[pred_idx]
```

---

## 四、系统内的完整数据流

### 4.1 训练阶段

```
┌─────────────────┐
│   原始人脸图像     │
└────────┬────────┘
         │ 64x64 灰度图
         ▼
┌─────────────────┐
│   preprocess    │  normalize_face_image (归一化、直方图均衡)
└────────┬────────┘
         │ 4096维向量
         ▼
┌─────────────────┐     ┌─────────────────┐
│      PCA        │ 或  │     KPCA        │  降维到 k 维
│  (线性投影)      │     │  (核方法投影)    │
└────────┬────────┘     └────────┬────────┘
         │ (k, n) 投影矩阵 train_projections
         ▼
┌─────────────────────────────────────────┐
│           fit_linear_svm                │
│  1. 转置为 (n, k)                       │
│  2. 标签编码为整数索引                    │
│  3. 初始化 LinearSVM(W, b)               │
│  4. SGD 训练 120 epochs                  │
│  5. 返回训练好的 clf                     │
└─────────────────────────────────────────┘
```

### 4.2 推理阶段（单张图片）

```
┌─────────────────┐
│   查询人脸图像    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   preprocess    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  project_face   │  PCA/KPCA 投影 → q_proj (k, 1)
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│      decision_scores_one_sample         │
│  1. reshape q_proj 为 (1, k)            │
│  2. clf.decision_function(z)            │
│  3. 返回 scores (n_classes,)            │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│      topk_by_svm_scores                 │
│  1. argsort 分数降序取 Top-k              │
│  2. 对每个候选类找最近训练样本索引          │
│  3. 返回 [{label, index, score}, ...]   │
└─────────────────────────────────────────┘
```

### 4.3 关键文件与函数对照

| 文件 | 函数/类 | 作用 |
|------|---------|------|
| [system/SVM.py](system/SVM.py) | `LinearSVM` | 手写线性 SVM 类（SGD + 多类 Hinge） |
| [system/SVM.py](system/SVM.py) | `fit_linear_svm()` | 系统入口：用降维模型训练 SVM |
| [system/SVM.py](system/SVM.py) | `decision_scores_one_sample()` | 单样本推理：返回各类决策分数 |
| [system/classifier_heads.py](system/classifier_heads.py) | `topk_by_svm_scores()` | 按分数排序取 Top-k 候选 |
| [system/inference.py](system/inference.py) | `project_face()` | 将预处理后的图像投影到降维空间 |
| [system/inference.py](system/inference.py) | `top2_nearest_training_samples()` | 统一入口：根据 classifier_mode 分支到 SVM 或欧氏距离 |
| [system/web_ui/cached_pipeline.py](system/web_ui/cached_pipeline.py) | `prepare_pca_classifier_bundle()` | 网页流水线：触发 SVM 训练并缓存 |

---

## 五、关键参数与调优建议

| 参数 | 默认值 | 含义 | 调优建议 |
|------|--------|------|---------|
| `epochs` | 120 | SGD 迭代轮数 | 数据集大时适当增加；观察训练准确率是否收敛 |
| `batch_size` | 32 | Mini-batch 大小 | 越大梯度越稳定但内存占用高；常用 16~128 |
| `lr` | $10^{-2}$ | 初始学习率 | 过大导致震荡，过小收敛慢；可配合衰减策略调整 |
| `lambda_reg` | $10^{-2}$ | L2 正则化强度 | 增大减轻过拟合（权重更小），过小可能过拟合 |
| `delta` | 1.0 | Hinge Loss 间隔 | 通常保持 1.0；增大则要求更严格的分类间隔 |
| `k` (来自 PCA/KPCA) | 视配置 | 降维后的维度 | 过小丢失信息，过大引入噪声；需交叉验证选取 |

---

## 六、与 scikit-learn SVM 的区别

| 对比项 | 本系统 `LinearSVM` | `sklearn.svm.SVC(kernel='linear')` |
|--------|-------------------|-----------------------------------|
| **求解方式** | 原始问题 + SGD | 对偶问题 + 二次规划（SMO） |
| **多类策略** | 单模型多类 Hinge Loss | One-vs-One（默认）或 One-vs-Rest |
| **核函数** | 不支持（仅线性） | 支持线性、RBF、多项式等 |
| **依赖** | 仅 NumPy | scikit-learn |
| **概率输出** | 不支持（仅分数） | 支持 Platt 缩放概率 |
| **优势** | 轻量、可自定义、无额外依赖 | 成熟、稳定、多种核可选 |

本系统选择手写实现的原因：
1. **可控性强**：易于修改损失函数、优化策略
2. **无额外依赖**：仅依赖 NumPy，部署轻量
3. **教学/研究价值**：代码直接对应公式，便于理解和调试

---

## 七、数学符号速查表

| 符号 | 含义 | 本系统中的典型形状 |
|------|------|------------------|
| $n$ | 训练样本数 | 120 ~ 16240 |
| $k$ | 降维后特征维度 | 4 ~ 984 |
| $C$ | 类别数（人数） | 15 ~ 100 |
| $X$ | 训练样本矩阵 | $(n, k)$ |
| $y$ | 训练标签向量 | $(n,)$ |
| $W$ | 权重矩阵 | $(C, k)$ |
| $b$ | 偏置向量 | $(C,)$ |
| $s(x)$ | 决策分数向量 | $(C,)$ |
| $\eta$ | 学习率 | 标量，随 epoch 衰减 |
| $\lambda$ | L2 正则化系数 | 标量，默认 $10^{-2}$ |
| $\delta$ | Hinge Loss 间隔 | 标量，默认 1.0 |
