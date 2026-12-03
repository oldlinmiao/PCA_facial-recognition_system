# PCA 与 KPCA：过程对照、核函数与核矩阵中心化（合并稿）

> **用途**：给你自己看、也可裁剪进毕业论文「算法原理」的**合并稿**。  
> **内容结构**：先**细写 PCA 全流程**，再**对齐写 KPCA 全流程**；随后展开 **RBF / 多项式 / Sigmoid** 三核的公式与特点；最后给出 **$\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n$ 从内积四项展开到矩阵形式**的完整推导。  
> **与代码**：PCA 对齐 `system/PCA.py`；KPCA 对齐 `system/KPCA.py`；网页可选核与 `system/web_app.py` 一致。  
> **与正式模块文档**：验收与代码映射仍以 `project-info/pca.md`、`project-info/kpca.md` 为准；本文偏原理与讲稿。  
> **与毕业论文**：上篇 PCA 的「定义—步骤—公式」优先对齐 `Lin_try/毕业论文.docx` 中 **§2.3**，再单独写本仓库 `(n,d)` 行样本实现与 $n\times n$ 技巧，避免答辩时「论文一套、代码一套」对不上。  
> **记号习惯**：若你用**小写** $x$ 表示样本 $x_1,\ldots,x_n$，**中心化之后**用大写 $X$ 表示去均值矩阵（即本文的 $X_{\mathrm{c}}$），且样本按**行**排成 $n\times d$，则协方差写 $C=\frac{1}{n-1}X^{\top}X$ 完全正确；本文多写出下标 $X_{\mathrm{c}}$ 只为强调「已减均值」。下文中的 $L=X_{\mathrm{c}}X_{\mathrm{c}}^{\top}$ **不是** $C$，见 **§第 4 步**说明。

---

## 目录

1. [上篇：线性 PCA（在 $\mathbb{R}^d$ 里）](#上篇线性-pca在-mathbbrd-里一步一步)
2. [下篇：核 PCA（在隐式特征空间里）](#下篇核-pca在隐式特征空间里一步一步)
3. [收尾：答辩合成一句](#收尾两条线怎么在答辩里合成一句)
4. [第三篇：三种核函数的解析形式、参数与特点](#第三篇三种核函数的解析形式与本项目中的用法)
5. [第四篇：核矩阵中心化——从内积展开到矩阵公式](#第四篇核矩阵中心化从内积展开到矩阵公式的完整流程)
6. [第五篇：与后续 KPCA 步骤的衔接及参考文献提示](#第五篇与后续-kpca-步骤的衔接简述)

---

# 上篇：线性 PCA（在 $\mathbb{R}^d$ 里，一步一步）

下面假设有 $n$ 张已经预处理好的人脸图，每张拉直后是 $d$ 维向量（例如 $64\times 64$ 则 $d=4096$）。

---

## A 部分：与毕业论文 §2.3 对齐的定义与步骤（列样本 $d\times n$）

**定义（可与论文引言共用）**  
主成分分析（Principal Component Analysis，PCA）由 Pearson（1901）提出、Hotelling（1933）进一步完善，是一种**无监督线性降维**方法：通过线性变换把高维数据映到低维子空间，在**方差最大**的方向上投影，使降维后仍尽可能保留原始数据的差异性（信息量）。PCA 属于特征投影类算法中的**线性投影**代表。

**记号（与论文 §2.3.1 一致：列为样本）**  
给定特征向量 $x_1,\ldots,x_n$，其中 $x_t\in\mathbb{R}^d$。构造

$$
\tilde{X}=[x_1,\ldots,x_n]\in\mathbb{R}^{d\times n},
$$

第 $i$ **列**为样本 $x_i$（列向量）。以下中心化后的矩阵仍记为 $\tilde{X}$，避免与下文代码矩阵混淆时用下标 $\tilde{X}_{\mathrm{c}}$。

**(1) 均值**

$$
\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i \quad\in\mathbb{R}^d .
$$

**(2) 中心化**  
将每个样本减去 $\bar{x}$，得到列中心化的数据矩阵 $\tilde{X}_{\mathrm{c}}$（列仍为样本）。

**(3) 样本协方差矩阵（$d\times d$）**  
与论文中「用协方差刻画散布」一致，取（分母用 $n-1$ 为无偏估计，与论文写法一致；若只关心特征方向，常数因子可吸收进特征值）

$$
C=\frac{1}{n-1}\,\tilde{X}_{\mathrm{c}}\tilde{X}_{\mathrm{c}}^{\top}.
$$

**说明**：若某处排版写成 $C\propto \tilde{X}^{\top}\tilde{X}$，对应的是把样本排成 **$n\times d$（行样本）** 时的写法；在**列样本**约定下，$d\times d$ 协方差应对应为 $\tilde{X}_{\mathrm{c}}\tilde{X}_{\mathrm{c}}^{\top}$（差在同一常数因子），答辩时以「样本矩阵形状」为准自检一次即可。

**(4) 特征值分解**

$$
C v_j=\lambda_j v_j,\quad j=1,\ldots,d,
$$

并按 $\lambda_1\ge\lambda_2\ge\cdots\ge\lambda_d\ge 0$ 排序；通常取 $v_j$ 为单位向量且两两正交。

**(5) 选取主成分**  
取前 $k$ 个特征向量构成

$$
W_k=[v_1,\ldots,v_k]\in\mathbb{R}^{d\times k},\quad k<d .
$$

$k$ 常由**累计方差贡献率**（如达到 95%）确定，与论文表述一致。

**(6) 低维表示（投影）**  
对单个样本：$z_i=W_k^{\top}(x_i-\bar{x})$；全体样本可写为

$$
Z=W_k^{\top}\tilde{X}_{\mathrm{c}}\in\mathbb{R}^{k\times n},
$$

即每一**列**是一张人脸的 $k$ 维系数（与「列为样本」一致）。

---

## B 部分：记号对照——论文 $\tilde{X}$（$d\times n$）与本仓库 $X$（$n\times d$）

本仓库 `PCA.py` 将 $n$ 个样本**按行**堆成矩阵：

$$
X\in\mathbb{R}^{n\times d},\qquad X=\tilde{X}^{\top}.
$$

于是行中心化矩阵 $X_{\mathrm{c}}=X-\mathbf{1}\bar{x}^{\top}$ 与 $\tilde{X}_{\mathrm{c}}$ 互为转置，且

$$
C=\frac{1}{n-1}\,\tilde{X}_{\mathrm{c}}\tilde{X}_{\mathrm{c}}^{\top}
=\frac{1}{n-1}\,X_{\mathrm{c}}^{\top}X_{\mathrm{c}},
$$

与论文中的 $d\times d$ 协方差**同一矩阵**。投影在代码侧写成 $Z_{\mathrm{train}}=U^{\top}X_{\mathrm{c}}^{\top}$（$k\times n$），与 $Z=W_k^{\top}\tilde{X}_{\mathrm{c}}$ 等价（$U$ 与 $W_k$ 同为列向主成分）。

---

## 第 1 步：把样本排成矩阵（实现：先固定「行还是列」）

对每张图 $i$，得到向量 $x_i\in\mathbb{R}^d$。本仓库把 $n$ 个样本**按行**堆成：

$$
X \in \mathbb{R}^{n\times d},
$$

第 $i$ **行**为 $x_i^{\top}$（`x` 形状 `(n, d)`）。

**为什么要先固定这件事？**  
所有矩阵乘法（$XX^{\top}$ 还是 $X^{\top}X$）都依赖该约定；上表已给出与论文 **$d\times n$** 的转置关系。

---

## 第 2 步：算平均脸（均值向量）

$$
\mu = \frac{1}{n}\sum_{i=1}^{n} x_i \quad\in\mathbb{R}^d
$$

（与论文 $\bar{x}$ 同一向量。）代码：`mean = np.mean(x, axis=0)`。

**直观**：$\mu$ 即「平均脸」。

---

## 第 3 步：中心化（去均值）

$$
X_{\mathrm{c}} = X - \mathbf{1}\mu^\top
$$

第 $i$ 行为 $(x_i-\mu)^{\top}$；`x_std = x - mean`。

**为什么要中心化？**  
PCA 在**相对数据中心**的散布上找方差最大的方向；不减均值则主方向易被整体亮度等偏移误导。

---

## 第 4 步：协方差 $C=\frac{1}{n-1}X^{\top}X$ 与代码里的 $L=XX^{\top}$（不是同一个矩阵）

下面统一：**小写** $x_1,\ldots,x_n$ 为样本；**去均值之后**若你愿意像论文里那样把中心化矩阵直接记成大写 $X$（不再每次写下标），则本文的 $X_{\mathrm{c}}$ 与你的 $X$ **是同一个对象**。且样本按**行**排成 $n\times d$ 时，协方差就是你在论文里写的形式。

### 4.1 协方差矩阵（与你论文一致）

设中心化后的数据矩阵为 $X_{\mathrm{c}}\in\mathbb{R}^{n\times d}$（第 $i$ 行为 $(x_i-\bar{x})^{\top}$）。样本协方差矩阵（$d\times d$）为

$$
C=\frac{1}{n-1}\,X_{\mathrm{c}}^{\top}X_{\mathrm{c}}.
$$

若你**省略下标**、直接记「中心化后的矩阵为 $X$」，则正是

$$
\boxed{C=\frac{1}{n-1}\,X^{\top}X}\quad\text{（此时 }X\text{ 已表示 }X_{\mathrm{c}}\text{，形状 }n\times d\text{）}.
$$

这才是「用协方差做 PCA」时**要分解**的那个 $d\times d$ 矩阵。本文前面写的 $C=\frac{1}{n-1}\tilde{X}_{\mathrm{c}}\tilde{X}_{\mathrm{c}}^{\top}$ 是**列样本** $d\times n$ 时的同一公式转置形式，与上式不矛盾。

### 4.2 本仓库里的 $L$：$n\times n$，不是 $C$

代码里另外构造的是

$$
L = X_{\mathrm{c}} X_{\mathrm{c}}^{\top}\in\mathbb{R}^{n\times n}
$$

（若你用大写 $X$ 表示 $X_{\mathrm{c}}$，则 $L=XX^{\top}$）。这是**样本之间的 Gram 矩阵**（$n\times n$），**不是**协方差矩阵 $C$。

**二者关系（记清楚就不会混）**：设 $M=X_{\mathrm{c}}$（$n\times d$）。则

- $M^{\top}M=X_{\mathrm{c}}^{\top}X_{\mathrm{c}}$ 是 $d\times d$，与 $C$ 同阶；
- $MM^{\top}=X_{\mathrm{c}}X_{\mathrm{c}}^{\top}=L$ 是 $n\times n$，与 $C$ **不同阶**。

矩阵论中有结论：$M^{\top}M$ 与 $MM^{\top}$ 的**非零特征值相同**。因此 PCA 所需的主成分信息，既可以通过对 $C\propto M^{\top}M$ 做特征分解得到，也可以先对更小的 $n\times n$ 矩阵 $L=MM^{\top}$ 做分解，再把方向映回 $\mathbb{R}^d$——这就是本仓库在 $n\ll d$ 时采用 $L$ 的原因：**省掉显式形成 $d\times d$ 的 $C$**。

### 4.3 小结一句

- **论文里写** $C=\frac{1}{n-1}X^{\top}X$（$X$ 为去均值后的 $n\times d$）→ **完全正确**，对应本文的 $C=\frac{1}{n-1}X_{\mathrm{c}}^{\top}X_{\mathrm{c}}$。  
- **代码里多写一个** $L=X_{\mathrm{c}}X_{\mathrm{c}}^{\top}$ → 不是把 $C$ 写错了，而是**另一条等价计算路径**用的 $n\times n$ 矩阵。

---

## 第 5 步：特征分解（求主方向）

对 $L$ 做特征分解（`eigh`），得特征值 $\lambda_1\ge\cdots\ge\lambda_n$ 与特征向量 $v_1,\ldots$（每个 $v\in\mathbb{R}^n$）。

**注意**：这些 $v$ 在「样本权重空间」$\mathbb{R}^n$ 中，还不是 $d$ 维特征脸。

---

## 第 6 步：从 $\mathbb{R}^n$ 权重还原 $\mathbb{R}^d$「特征脸」基

$$
\text{eigenfaces} = X_{\mathrm{c}}^{\top} V,
$$

$V$ 的列为 $L$ 的前若干个特征向量；再按列归一化（`eigfaces / norms`）得到单位主方向矩阵 $U\in\mathbb{R}^{d\times k}$，与论文中 $W_k$ 对应。

---

## 第 7 步：训练样本的投影（得到低维特征）

$$
Z_{\mathrm{train}} = U^{\top} X_{\mathrm{c}}^{\top}\in\mathbb{R}^{k\times n},
$$

`train_projections = eigfaces.T @ x_std.T`，每**列**一张图的系数，与 **A 部分** $Z=W_k^{\top}\tilde{X}_{\mathrm{c}}$ 一致。

---

## 第 8 步：新样本推理

$$
z = U^{\top}(x-\mu),
$$

与论文单样本公式 $z_i=W_k^{\top}(x_i-\bar{x})$ 一致。

---

**上篇小结（PCA）**  
**论文叙事**：均值 → 中心化 → 协方差 $C=\frac{1}{n-1}X^{\top}X$（$X$ 为去均值矩阵、行样本 $n\times d$）→ 对 $C$ 特征分解 → 取 $W_k$ → 投影。  
**本仓库**：同一 $C$ 若显式构造代价高，则改用与 $X^{\top}X$ 共享非零特征值的 $L=XX^{\top}$（$n\times n$）做分解，再还原特征脸；**$L$ 不是 $C$**，只是等价算法技巧。

---

# 下篇：核 PCA（在隐式特征空间里，一步一步）

KPCA 的**目标**可以一句话说：**在特征空间 $\mathcal{H}$ 里对 $\phi(x_i)$ 做线性 PCA**。  
但 $\phi$ 通常**不写出来**，维度可能**极高或无穷**，所以不能照搬上篇「显式矩阵 $X_{\mathrm{c}}\in\mathbb{R}^{n\times d}$」。

下面按与上篇**尽量对齐的顺序**写 KPCA；每当遇到「上篇在这里算一个 $d\times d$ 或 $d$ 维向量」，下篇就解释「这里换成核矩阵上的一步」。

---

## K-第 1 步：输入仍然只在原空间（与上篇第 1 步对齐）

样本仍是 $x_1,\ldots,x_n\in\mathbb{R}^d$，本仓库同样堆成：

$$
X\in\mathbb{R}^{n\times d}
$$

**差别**：PCA 后面直接操作 $X_{\mathrm{c}}$；KPCA 后面主要操作的是**核矩阵** $K$，不需要显式构造 $\phi(X)$。

---

## K-第 2 步：「隐式」地进入特征空间——核函数

我们假定存在某个映射 $\phi:\mathbb{R}^d\to\mathcal{H}$，使得在 $\mathcal{H}$ 里内积可用核表示：

$$
k(x_i,x_j)=\langle \phi(x_i),\phi(x_j)\rangle
$$

**为什么要核？**  
因为我们要在 $\mathcal{H}$ 里做线性 PCA，但**不想、也往往不能**显式算出 $\phi(x_i)$ 的坐标向量（维数太大）。核函数让我们只依赖「两两内积」，就能推进后面的线性代数。

**注意**：Mercer 核保证存在这样的 $\phi$；实际选 RBF、多项式、Sigmoid 等即对应不同 $\mathcal{H}$ 与不同几何（第三篇展开公式与特点）。

---

## K-第 3 步：构造未中心化的核矩阵 $K$

定义：

$$
K_{ij} = k(x_i,x_j),\quad K\in\mathbb{R}^{n\times n}
$$

这就是「所有训练样本在特征空间里两两内积」排成的矩阵。  
代码里 `_build_kernel_matrix` 逐对填充 $K$（对称矩阵）。

**与上篇对照**：PCA 里 $L=X_{\mathrm{c}}X_{\mathrm{c}}^\top$ 也是 $n\times n$，但那是**原空间**中心化后的 Gram；这里是**特征空间**未中心化的 Gram。

---

## K-第 4 步：在特征空间里「去均值」——得到 $\tilde{K}$

在特征空间里，均值是 $\bar{\phi}=\frac{1}{n}\sum_i\phi(x_i)$，中心化特征为 $\tilde{\phi}(x_i)=\phi(x_i)-\bar{\phi}$。  
我们**不能**显式算 $\tilde{\phi}(x_i)$，但中心化后的内积 $\langle\tilde{\phi}(x_i),\tilde{\phi}(x_j)\rangle$ 可仅用 $K$ 表示——**第四篇**给出从内积四项展开到

$$
\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n
$$

的完整推导；代码 `_center_kernel_train` 与上式等价。

**与上篇对照**：PCA 在 $\mathbb{R}^d$ 里减 $\mu$ 得 $X_{\mathrm{c}}$；KPCA 在 $\mathcal{H}$ 里减 $\bar{\phi}$，只维护 $\tilde{K}$。

---

## K-第 5 步：在中心化后的核矩阵上做谱分解

对 $\tilde{K}$ 做特征分解，取最大的若干个特征值 $\lambda_m$ 与特征向量 $\alpha^{(m)}\in\mathbb{R}^n$（`_eigen_decompose_topk`）。

**与上篇对照**：PCA 对 $L$ 分解后映回 $d$ 维特征脸；KPCA 直接对 $\tilde{K}$ 分解，主成分在**对偶空间**（系数 $\alpha$）。

**归一化 $\alpha$**：与 PCA 中列归一化类似（`_normalize_alphas`）。

---

## K-第 6 步：训练样本在核主成分上的坐标

$$
Z_{\mathrm{train}} = A^\top \tilde{K}
$$

形状 `(k, n)`。**与上篇对照**：PCA 为 $U^\top X_{\mathrm{c}}^\top$；KPCA 无显式 $U\in\mathbb{R}^{d\times k}$。

---

## K-第 7 步：新样本投影（推理）

$$
k_x = [k(x,x_1),\ldots,k(x,x_n)]^\top,\quad
z(x)=A^\top \tilde{k}_x
$$

$\tilde{k}_x$ 用与训练相同的中心化规则。**与上篇对照**：PCA 只需 $x-\mu$；KPCA 需与全部训练点通过核连接（对偶表示）。

---

**下篇小结（KPCA）**：叙事仍是「数据 → 核 → $K$ → $\tilde{K}$ → 分解 → 训练坐标 → 测试核向量」；**换招处**是显式 $X_{\mathrm{c}}$ 换成 $K,\tilde{K}$。

---

# 收尾：两条线怎么在答辩里合成一句

PCA：在像素空间完成「去均值—找协方差主方向—投影」。  
KPCA：想在特征空间里做**同一套**，但 $\phi$ 不显式存在，于是用 $k(\cdot,\cdot)$ 只算内积，用 $\tilde{K}$ 代替「去均值后的 Gram 结构」，再谱分解与投影；**步骤对齐，工具换成核**。

---

# 第三篇：三种核函数的解析形式与本项目中的用法

核函数的基本要求是：存在 $\phi$ 使得 $k(x,y)=\langle\phi(x),\phi(y)\rangle$（正定核 / Mercer 条件在实际选用时需满足）。下面三种均为 Streamlit 选择「降维方式 = KPCA」时可选项，且在 `KPCA.py` 的 `_kernel` 中**逐项实现**。

---

## 3.1 高斯核（RBF 核，Radial Basis Function）

### 解析式

$$
k_{\mathrm{RBF}}(x,y)=\exp\bigl(-\gamma\|x-y\|^2\bigr),\qquad x,y\in\mathbb{R}^d,\ \gamma>0
$$

其中 $\|x-y\|^2=\sum_{t=1}^{d}(x_t-y_t)^2$。本仓库 `kernel="rbf"` 即上式。

### 超参数 $\gamma$

控制**局部性**：$\gamma$ 越大，距离稍增则核值衰减越快；越小则相似性范围越宽。`gamma=None` 时取 $\gamma=1/d$。

### 特点

- **几何直觉**：常对应无穷维特征映射；局部性强时强调近邻结构。  
- **优点**：非线性友好，调参相对简单。  
- **缺点**：对 $\gamma$ 与输入尺度敏感，宜配合预处理归一化。  
- **适用**：通用基线，人脸实验中最常见。

---

## 3.2 多项式核（Polynomial kernel）

### 解析式

$$
k_{\mathrm{poly}}(x,y)=\bigl(\gamma\, x^\top y + c_0\bigr)^{p}
$$

$p$ 为 `degree`（默认 3），$c_0$ 为 `coef0`（默认 1.0）。$\gamma$ 作用在**内积**上，与 RBF 中含义不同。

### 特点

- **几何直觉**：隐式多项式特征；阶数高则组合爆炸，故用核不显式展开。  
- **优点**：只需内积与幂次，无范数距离。  
- **缺点**：$p$ 大易数值不稳；对人脸未必优于 RBF。  
- **适用**：对照实验、课程要求。

---

## 3.3 Sigmoid 核（双曲正切核）

### 解析式

$$
k_{\mathrm{sigm}}(x,y)=\tanh\bigl(\gamma\, x^\top y + c_0\bigr)
$$

**说明**：Sigmoid 分支**不使用** `degree`；仅 $\gamma$ 与 $c_0$。

### 特点

- **几何直觉**：内积经 $\tanh$ 饱和压缩。  
- **优点**：形式简单。  
- **缺点**：未必恒满足 Mercer 正定；可能出现负特征值（实现中会过滤过小特征值）。  
- **适用**：对比实验；作主核时宜交叉验证。

---

## 3.4 三种核的对比小结（可放入论文表格）

| 核类型 | 依赖的主要量 | 典型非线性来源 | 主要风险 |
| --- | --- | --- | --- |
| RBF | $\|x-y\|^2$ | 距离衰减，局部相似 | $\gamma$、输入尺度 |
| 多项式 | $\langle x,y\rangle$ | 内积的幂次展开 | $p$ 过大、系数尺度 |
| Sigmoid | $\langle x,y\rangle$ | 饱和非线性 | 未必恒正定 |

---

# 第四篇：核矩阵中心化——从内积展开到矩阵公式的完整流程

本节回答：**为什么不能直接算 $\tilde{\phi}(x_i)$，却可以得到 $\tilde{K}$？**  
下面给出**从定义到四項矩阵式**的逐步推导。

---

## 4.1 特征空间均值与中心化映射

$$
\bar{\phi}=\frac{1}{n}\sum_{j=1}^{n}\phi(x_j),\qquad
\tilde{\phi}(x_i)=\phi(x_i)-\bar{\phi}
$$

与 PCA 中 $\tilde{x}_i=x_i-\bar{x}$ **平行**。

---

## 4.2 中心化核矩阵的定义与内积展开

$$
\tilde{K}_{ij}=\bigl\langle \tilde{\phi}(x_i),\,\tilde{\phi}(x_j)\bigr\rangle
$$

代入并展开：

$$
\begin{aligned}
\tilde{K}_{ij}
&=\bigl\langle \phi(x_i)-\bar{\phi},\,\phi(x_j)-\bar{\phi}\bigr\rangle \\
&=\underbrace{\langle \phi(x_i),\phi(x_j)\rangle}_{\text{①}}
-\underbrace{\langle \phi(x_i),\bar{\phi}\rangle}_{\text{②}}
-\underbrace{\langle \bar{\phi},\phi(x_j)\rangle}_{\text{③}}
+\underbrace{\langle \bar{\phi},\bar{\phi}\rangle}_{\text{④}}
\end{aligned}
$$

---

## 4.3 四项化为仅含 $K_{ab}=\langle\phi(x_a),\phi(x_b)\rangle$

记 $K_{ij}=\langle \phi(x_i),\phi(x_j)\rangle$。

**①** $\text{①}=K_{ij}$。

**②** $\langle \phi(x_i),\bar{\phi}\rangle=\frac{1}{n}\sum_{\ell}K_{i\ell}$（第 $i$ 行均值）。

**③** $\langle \bar{\phi},\phi(x_j)\rangle=\frac{1}{n}\sum_{\ell}K_{\ell j}$（第 $j$ 列均值）。

**④** $\langle \bar{\phi},\bar{\phi}\rangle=\frac{1}{n^2}\sum_{a,b}K_{ab}$（全局均值）。

---

## 4.4 矩阵形式

设 $\mathbf{1}_n=\frac{1}{n}\mathbf{1}\mathbf{1}^\top$（$n\times n$，元素均为 $\frac{1}{n}$），则：

$$
\boxed{\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_n K+\mathbf{1}_n K\mathbf{1}_n}
$$

**含义**：公式由 $\langle\tilde{\phi}(x_i),\tilde{\phi}(x_j)\rangle$ 四项展开得到，不是凭空定义。

---

## 4.5 与 $H K H$ 的等价性

$H=I-\frac{1}{n}\mathbf{1}\mathbf{1}^\top$ 时 $\tilde{K}=HKH$；与 `KPCA.py` 中 `_center_kernel_train` 向量化实现**数学等价**。

---

# 第五篇：与后续 KPCA 步骤的衔接（简述）

1. 对 $\tilde{K}$ 特征分解，取前 $k$ 个主成分，归一化 $\alpha$；  
2. 训练坐标 $A^\top\tilde{K}$；  
3. 测试：$k(x,\cdot)$ → 同规则中心化 → $A^\top\tilde{k}_x$。

核类型只影响 $K_{ij}=k(x_i,x_j)$ 的计算；**$\tilde{K}$ 的公式与具体核解析式无关**，只依赖「存在 $\phi$ 使 $k$ 为内积」。

---

## 参考文献写法提示（可按学校格式微调）

- Schölkopf, Smola, Müller: *Kernel principal component analysis*（ICANN 1997）。  
- 教材：正定核、Mercer 表示与 RKHS。  
- scikit-learn：`KernelPCA` 文档（网页「KPCA2.0」分支；「KPCA」分支为 `KPCA.py` 手搓）。

---

*合并说明：本文档由原 `PCA与KPCA对照说明.md` 与 `KPCA核函数与核矩阵中心化完整推导.md` 合并而成，避免两处维护；若需缩写版可单另导出。*
