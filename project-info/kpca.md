# 模块：KPCA（手搓）与历史对照说明（详细版）

## 1) 职责
本模块负责把“原始图像向量”映射到核空间，再在核空间做主成分降维，输出可用于匹配/分类的低维特征。

- `KPCA.py`：手工实现（核矩阵、中心化、特征分解、训练投影、单样本投影）。
- `system/other/kpca_svm_k_sweep.py`：历史扫参脚本（独立运行，默认不参与当前前端主链路）。

**Streamlit**：降维选「KPCA」时，侧栏提供核函数选择（`rbf` / `poly` / `sigmoid`）；全量拟合经 `system/web_ui/cached_pipeline.py` 中 `cached_kpca_full`（`@st.cache_resource`），缓存键随数据集与 `kpca_kernel` 等参数变化。

> 说明：`KPCA_v2.py` / `KPCA2.0.py`（原 sklearn 对照）已迁移到 `system/other/`；**当前产品界面与评测主路径仅使用**手搓 `KPCA.py`。

---

## 2) 代码入口
| 文件 | 关键符号 |
| --- | --- |
| `system/KPCA.py` | `KpcaModel`、`extract_kpca_features_full`、`extract_kpca_features`、`kpca_select_components`、`project_kpca` |
| `system/web_ui/cached_pipeline.py` | `cached_preprocessed_split`、`cached_kpca_full`、`prepare_pca_classifier_bundle`（内部对 KPCA 截取 `k`）、`evaluate_configuration`：Streamlit 缓存与评测主路径 |
| `system/web_ui/pages/test_page.py` | 侧栏 `dim_red`、`kpca_kernel`：仅 `dim_red=="KPCA"` 时暴露核类型选项 |
| `system/web_app.py` | 薄入口，转 `web_ui.app.main()`：不含 KPCA 拟合逻辑 |
| `system/other/kpca_svm_k_sweep.py` | 历史扫参脚本（独立运行） |

---

## 3) 变量说明（先看这个，再看公式）

| 变量 | 含义 | 典型形状 |
| --- | --- | --- |
| `X` | 训练样本矩阵（每行一个样本） | `(n, d)` |
| `x_i` | 第 i 个训练样本向量 | `(d,)` |
| `kpca_kernel` | 手搓 KPCA 的核类型（Streamlit 选「KPCA」时可选） | `rbf` / `poly` / `sigmoid` |
| `k(·,·)` | 核函数（RBF / 多项式 / Sigmoid，见 Step 2） | 标量 |
| `K` | 训练核矩阵，$K_{ij} = k(x_i, x_j)$ | `(n, n)` |
| `H` | 中心化矩阵，$H = I - \frac{1}{n}\mathbf{1}\mathbf{1}^T$ | `(n, n)` |
| $\tilde{K}$（代码中 `k_centered`） | 中心化后的核矩阵，$\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n$ | `(n, n)` |
| `λ_m` | 第 m 个特征值 | 标量 |
| `α_m` | 第 m 个特征向量（核空间系数） | `(n,)` |
| `A` | 归一化后的特征向量矩阵（列为主成分） | `(n, k)` |
| `train_projections` | 训练样本在 KPCA 空间的投影（列对齐 `train_labels`） | `(k, n)` |
| `k_x` | 新样本与训练样本的核向量 | `(n,)` |
| `k_x^c` | 新样本核向量经训练统计中心化后的结果 | `(n,)` |
| `z(x)` | 新样本投影特征 | `(k,)` |
| `k_row_mean` | 训练核矩阵 `K` 每行均值（训练阶段保存，供推理复用） | `(n,)` |
| `k_all_mean` | 训练核矩阵 `K` 全局均值（训练阶段保存，供推理复用） | 标量 |

---

## 4) 完整实现流程（逐步 + 公式 + 通俗解释）

### Step 1. 准备输入数据
- 输入：预处理后的训练样本 `X`（每行是一个人脸向量）。
- 输出：用于构造核矩阵的样本集合。
- 对应代码：`extract_kpca_features_full(...)`。

通俗解释：先把每张图“压平”为可计算的数字向量，后面才能做矩阵运算。

### Step 2. 选择核函数并构造核矩阵
三种核与 `system/KPCA.py` 中 `kernel` 参数一致（网页 Streamlit 在「降维方式=KPCA」时可选）：

（1）**RBF（高斯）核** — `kernel="rbf"`：

$$
k(x_i, x_j) = \exp(-\gamma \|x_i - x_j\|^2)
$$

通俗读法：先算两张脸向量的“欧氏距离平方” $\|x_i - x_j\|^2$，距离越近，核值越接近 1；距离越远，核值越接近 0。

（2）**多项式核** — `kernel="poly"`：

$$
k(x_i, x_j) = (\gamma\, x_i^\top x_j + c_0)^{p}
$$

代码中 $p$ 为 `degree`（默认 3），$c_0$ 为 `coef0`（默认 1.0）。

（3）**Sigmoid 核** — `kernel="sigmoid"`：

$$
k(x_i, x_j) = \tanh(\gamma\, x_i^\top x_j + c_0)
$$

Sigmoid 分支不使用 `degree`，仅使用 `gamma` 与 `coef0`。  
当前实现中，当 `gamma is None` 时不是固定 $1/d$，而是按训练数据自适应：

$$
\gamma=\frac{1}{d\cdot \mathrm{Var}_{avg}},\quad
\mathrm{Var}_{avg}=\text{mean}(\text{var}(X,\text{axis}=0))
$$

若 $\mathrm{Var}_{avg}\le 0$，则回退为：

$$
\gamma=\frac{1}{d}
$$

这样可以让 RBF 指数项 $\gamma\|x-y\|^2$ 的量级更稳定，减小不同数据尺度下手调 `gamma` 的负担。

核矩阵定义：

$$
K_{ij} = k(x_i, x_j)
$$

- 输入：`X`、`kernel`（`rbf`|`poly`|`sigmoid`）、`gamma`（可显式指定；为空时按数据自适应）、`degree`、`coef0`
- 输出：`K`
- 对应代码：`_kernel(...)`、`_build_kernel_matrix(...)`

通俗解释：用核函数把“线性不可分”问题映射到更高维关系空间，再做线性方法。

### Step 3. 对核矩阵做中心化（特征空间去均值 → 只通过核矩阵实现）

在特征空间里，我们希望用**中心化后的特征**做内积，而不是原始 $\phi(x_i)$。记特征空间均值为

$$
\bar{\phi} = \frac{1}{n}\sum_{i=1}^{n}\phi(x_i)
$$

中心化后的特征为

$$
\tilde{\phi}(x_i)=\phi(x_i)-\bar{\phi}
$$

我们无法显式算出 $\phi(x_i)$，但**可以**算未中心化的核值 $K_{ij}=\langle \phi(x_i),\phi(x_j)\rangle$。中心化后两点的内积应为

$$
\tilde{K}_{ij}=\langle \tilde{\phi}(x_i),\tilde{\phi}(x_j)\rangle  
$$
$$
=\langle \phi(x_i)-\bar{\phi},\,\phi(x_j)-\bar{\phi}\rangle  
$$
$$
\tilde{K}_{ij}
=\langle \phi(x_i),\phi(x_j)\rangle
-\langle \phi(x_i),\bar{\phi}\rangle
-\langle \bar{\phi},\phi(x_j)\rangle
+\langle \bar{\phi},\bar{\phi}\rangle  
$$

右边第一项即 $K_{ij}$；后三项只依赖「$K$ 的行平均 / 列平均 / 全局平均」，可验证（在 $\bar{\phi}=\frac{1}{n}\sum_i\phi(x_i)$ 下）它们对应矩阵形式中的 $(K\mathbf{1}_n)_{ij}$、$(\mathbf{1}_n K)_{ij}$、$(\mathbf{1}_n K\mathbf{1}_n)_{ij}$，其中 **$\mathbf{1}_n$ 表示 $n\times n$ 的矩阵，每个元素都是 $\frac{1}{n}$**（即 $\frac{1}{n}\mathbf{1}\mathbf{1}^\top$）。于是得到你熟悉的写法：

$$
\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n
$$

这与 $H K H$（其中 $H=I-\frac{1}{n}\mathbf{1}\mathbf{1}^\top$）**等价**；向量化实现时常写成：用 $K$ 的行均值、列均值与 $K$ 的全局均值做加减，与上式一致。

- 输入：`K`
- 输出：$\tilde{K}$（代码变量 `k_centered`）及供测试样本中心化所需的行均值、全局均值等统计量
- 对应代码：`_center_kernel_train(...)`

通俗解释：和 PCA 去均值一样，KPCA 在特征空间里也要“去中心”；我们算不出 $\phi$，所以用核矩阵的代数形式 $\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n$ 间接完成同一件事。

### Step 4. 特征分解（full 路径先取到 `n-1` 上限）

对 $\frac{1}{n}\tilde{K}$ 做特征分解（与 $\tilde{K}\,\alpha_m = n\lambda_m\alpha_m$ 等价）：

$$
\frac{1}{n}\tilde{K}\,u_m = \lambda_m u_m,\quad \lambda_1 \ge \lambda_2 \ge \cdots
$$

`extract_kpca_features_full(...)` 中会先设 `k_eff = n - 1`，并在 `_eigen_decompose_topk` 里过滤非正特征值后取前 `k_eff`。  
当前实现的阈值为**相对阈值 + 绝对下限**：

$$
\epsilon=\max(10^{-15},\lambda_{\max}\cdot 10^{-12})
$$

仅保留 $\lambda>\epsilon$ 的方向。代码中 `eigenvalues_` 存的是 $\lambda_m$（即 $\frac{1}{n}\tilde{K}$ 的特征值），而非 $\tilde{K}$ 自身特征值 $n\lambda_m$。

- 输入：`k_centered`（即 $\tilde{K}$）、样本数 `n`、`k_eff=n-1`
- 输出：`eigenvalues`、`eigenvectors`（仅保留正特征值对应方向）
- 对应代码：`_eigen_decompose_topk(k_centered / n, ...)`

通俗解释：这一步找出“最能解释数据变化”的 k 个方向。

### Step 5. 对特征向量做归一化
常见归一化形式（避免尺度不一致）；在 Step 4 已对 $\frac{1}{n}\tilde{K}$ 分解时，需再除以 $\sqrt{n}$，使后续 $A^\top\tilde{K}$ 与「直接对 $\tilde{K}$ 分解」的数值投影一致：

$$
\tilde{\alpha}_m = \frac{u_m}{\sqrt{\lambda_m + \epsilon}\cdot\sqrt{n}}
$$

- 输入：`eigenvalues`、`eigenvectors`、`n`
- 输出：归一化系数矩阵 `A`
- 对应代码：`_normalize_alphas(...)` 再整体除以 $\sqrt{n}$

通俗解释：不同主成分量纲不同，归一化后投影才可比。

### Step 6. 计算训练样本投影特征
训练投影可写为（与 `_project_train` 一致：先用中心化核矩阵左乘归一化系数）：

$$
Z_{train} = A^\top \tilde{K}
$$

代码中存为 `KpcaModel.train_projections`，形状 `(k, n)`（**每列**对应一个训练样本，与 `train_labels` 顺序一致）。

- 输入：`k_centered`（$\tilde{K}$）、`A`（列向量为各主成分系数）
- 输出：`train_projections`
- 对应代码：`_project_train(...)`

通俗解释：把训练样本都变成低维特征，后续匹配直接在低维空间做距离。

### Step 7. 按指定 k 截取主成分（对外训练接口）
`extract_kpca_features(...)` 会先调用 full 路径，再按用户给定 `k` 截取：

$$
k_{\text{cap}}=\min(k,\;n-1),\quad k_{\text{cap}}\ge 1
$$

当传入 `k > n-1` 时，代码会发出 `UserWarning`，并用 `k_cap` 截断，再通过 `kpca_select_components(...)` 返回截取后的模型。

- 输入：`KpcaModel(full)`、用户 `k`
- 输出：截取后的 `KpcaModel`
- 对应代码：`extract_kpca_features(...)`、`kpca_select_components(...)`

通俗解释：先把“可用主成分全集”算出来，再按你要的维数裁剪，避免每次重算核矩阵。

### Step 8. 新样本投影（推理时）
先构造新样本核向量：

$$
k_x = [k(x_1, x), k(x_2, x), \ldots, k(x_n, x)]^T
$$

用训练统计做中心化（与代码变量严格对应）：

$$
k_x^c = k_x - k_{\text{row\_mean}} - \operatorname{mean}(k_x) + k_{\text{all\_mean}}
$$

最后投影：

$$
z(x) = A^T k_x^c
$$

- 输入：新样本向量、训练模型 `KpcaModel`
- 输出：新样本低维特征 `z(x)`
- 对应代码：`project_kpca(...)`

通俗解释：新图不重新训练，只需要和训练集算核关系，再映射到已有主成分上。

### Step 9. 在特征空间做识别/分类（由 inference 侧完成）
最近邻距离（常用欧氏）：

$$
d(x, x_i) = \|z(x) - z_i\|_2
$$

$$
\hat{y} = \arg\min_i d(x, x_i)
$$

- 输入：`z(x)` 与 `Z_train`
- 输出：预测标签、距离
- 对应代码：`inference.py`（`project_face` / `match_face_identity`）

通俗解释：谁在特征空间离新样本最近，就预测成谁。

---

## 5) 与 sklearn 对照代码（归档路径）
- 论文与 Streamlit **默认仅使用** `KPCA.py` 手搓路线。
- `system/other/KPCA_v2.py`、`system/other/KPCA2.0.py` 仅作为历史对照参考，**不参与**当前 `inference.project_face` 与网页降维选项。

---

## 6) 修改指引
- 改 `gamma`、核类型、用户可选 `k` 或缓存口径时：同步 `system/web_ui/pages/test_page.py`（侧栏控件）、`system/web_ui/cached_pipeline.py`（`@st.cache_resource` 函数签名与调用链）；`web_app.py` 仅入口，一般无需改。
- 改投影公式或中心化流程时：必须同步本文件“Step 2~7”的公式与变量说明。
- 扫参结果仅对当前数据集与划分有效，不可直接外推为通用结论。

---

## 7) 实现记录要求（统一）
- 每次改 KPCA，都要更新：步骤、公式、变量、代码映射、通俗解释。
- 新增需求时优先在现有 KPCA 架构上扩展，避免破坏既有推理链路。
