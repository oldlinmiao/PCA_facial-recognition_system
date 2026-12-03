# 模块：CNN（PyTorch，详细步骤与计算过程）

## 1) 职责
`CNN` 模块提供两类能力：
- 监督训练：使用 `CrossEntropyLoss` 训练卷积分类器（`train_orl_cnn`、`train_mnist_demo`）。
- 特征识别：提取 `forward_embeddings` 深度特征，在特征空间做最近邻识别（`predict_orl_embedding_nn_label`）。

该路线与 PCA/KPCA 的共同点是：最终都在低维特征空间中做距离匹配；区别是 CNN 特征由端到端学习得到，而 PCA/KPCA 特征由线性/核映射构造。

---

## 2) 代码入口
| 文件 | 关键符号 | 作用 |
| --- | --- | --- |
| `system/CNN.py` | `NndlStyleCNN` | 定义两层卷积 + 两层全连接网络 |
| `system/CNN.py` | `OrlTensorDataset` | 将灰度图转成 `(1,H,W)` 张量并归一化 |
| `system/CNN.py` | `train_orl_cnn` | 在固定训练集上训练 CNN |
| `system/CNN.py` | `forward_embeddings` | 输出 1024 维嵌入特征 |
| `system/CNN.py` | `compute_train_embeddings` | 批量生成训练库嵌入 |
| `system/CNN.py` | `predict_orl_embedding_nn_label` | 嵌入空间欧氏最近邻识别 |

---

## 2.1) 训练与推理口径（避免歧义）
本项目 CNN 采用“**softmax 监督训练 + embedding 最近邻识别**”双阶段策略，二者是分工关系，不是冲突关系。

- 训练阶段（参数学习）：
  - `forward` 输出 `logits`，训练使用 `nn.CrossEntropyLoss`。
  - 目标是学习可分的深度特征空间，而非直接固定最终识别决策形式。
- 推理/评估阶段（主路径）：
  - 主流程先取 `forward_embeddings`，再与训练库特征做欧氏距离 Top-k（默认 Top-2 展示、Top-1 判别）。
  - 最终身份由最近邻结果给出，而不是 `argmax(logits)`。
- softmax 直分类路径定位：
  - `predict_orl_class_softmax` 仅用于调试/对照实验，不是当前系统默认识别链路。

设计原因：
- 训练稳定性与工程成熟度：使用 CE 训练更稳定、实现更通用。
- 评测口径一致性：与 PCA/KPCA 都采用“特征空间距离匹配”，便于横向对比与论文叙述统一。

---

## 3) 关键变量说明（含形状）
| 变量 | 含义 | 典型形状（ORL，`input_hw=64`） |
| --- | --- | --- |
| `x` | 输入灰度图 batch | `(N,1,64,64)` |
| `conv1(x)` | 第一卷积块输出 | `(N,32,32,32)`（卷积后池化） |
| `conv2(...)` | 第二卷积块输出 | `(N,64,16,16)`（卷积后池化） |
| `x_flat` | 展平向量 | `(N,16384)`，因为 `64*16*16=16384` |
| `h` | `fc1+ReLU` 特征 | `(N,1024)` |
| `logits` | 分类分数（未 softmax） | `(N,C)`，`C` 为类别数 |
| `y` | 标签 id | `(N,)` |
| `train_embeddings` | 训练库特征矩阵 | `(M,1024)` |
| `q` | 查询图特征 | `(1024,)` |

---

## 4) CNN 核心概念（Kernel / Padding / Stride / 深度 / 权重共享 / Pooling）

### 4.1 卷积核（Kernel）是什么
卷积核是可学习参数张量。对输入特征图做滑动加权求和，提取局部模式（边缘、纹理、局部结构）。

以 `conv1` 为例：
- 输入通道：`1`
- 输出通道（过滤器数）：`32`
- 核大小：`7x7`

权重张量形状：

$$
W^{(1)} \in \mathbb{R}^{32 \times 1 \times 7 \times 7}
$$

表示有 32 个过滤器，每个过滤器都在整张图上滑动。

### 4.2 填充（Padding）作用
Padding 用于控制边界信息保留和输出尺寸。  
本项目使用：
- `conv1`: `padding=3`（对应 `kernel=7`）
- `conv2`: `padding=2`（对应 `kernel=5`）

这两组参数都实现了“stride=1 时卷积前后空间尺寸不变”。

### 4.3 步幅（Stride）作用
Stride 决定卷积核每次移动几个像素。  
本项目两层卷积都使用 `stride=1`，保证特征图采样细致；空间降采样主要由池化层完成。

输出尺寸通用公式：

$$
H_{out}=\left\lfloor\frac{H+2P-K}{S}\right\rfloor+1,\quad
W_{out}=\left\lfloor\frac{W+2P-K}{S}\right\rfloor+1
$$

### 4.4 多过滤器与深度（Depth）
“多个过滤器”会生成多个输出通道，形成更深的特征表示：
- `conv1`: `1 -> 32`，输出 32 个通道
- `conv2`: `32 -> 64`，输出 64 个通道

直观理解：每个通道学习不同类型的模式响应，通道数越多，表达能力越强（但参数与计算也增加）。

### 4.5 权重共享（Weight Sharing）
同一个卷积核参数在所有空间位置复用，即“共享权重”。  
优点：
- 参数量远小于全连接逐像素连接。
- 具备平移等变特性：目标平移后仍可能被同一核响应到。

例如 `conv1` 若不共享、对 `64x64` 每个位置独立参数，参数量会极大；而共享后仅需 `1600` 个参数（含偏置）。

### 4.6 池化层（Pooling）作用
本项目每个卷积块后接 `MaxPool2d(2)`：
- 空间尺寸减半，降低计算量与过拟合风险。
- 保留局部最强响应，提高一定的平移鲁棒性。

ORL 输入 `64x64` 的空间变化链路：

$$
64 \xrightarrow{\text{pool}} 32 \xrightarrow{\text{pool}} 16
$$

所以在进入全连接前得到 `64x16x16` 的特征图。

### 4.7 一次完整前向的形状流（本项目）

$$
(N,1,64,64)
\xrightarrow{conv1/relu}
(N,32,64,64)
\xrightarrow{pool}
(N,32,32,32)
\xrightarrow{conv2/relu}
(N,64,32,32)
\xrightarrow{pool}
(N,64,16,16)
\xrightarrow{flatten}
(N,16384)
\xrightarrow{fc1}
(N,1024)
\xrightarrow{fc2}
(N,C)
$$

---

## 5) 完整实现流程（Step 1 ~ Step 8）

### Step 1. 固定划分并建立标签映射
在 `train_orl_cnn` 中调用 `build_fixed_split(dataset)` 获取训练集 `x_train, y_train_s`。  
然后用 `build_subject_label_maps_from_labels` 把字符串标签映射为整数：

$$
\text{stoi}: \text{subject\_name} \rightarrow \{0,\dots,C-1\}
$$

$$
y_i = \text{stoi}(y^{(str)}_i)
$$

输出：`num_classes = C`，用于分类层输出维度。

### Step 2. 图像预处理与张量化
`OrlTensorDataset.__getitem__` 对每张图执行：
1. 若尺寸不一致，`cv2.resize` 到 `(input_hw,input_hw)`。
2. 像素归一化：`x = img / 255.0`，范围变为 `[0,1]`。
3. 增加通道维：`(H,W) -> (1,H,W)`。

对 batch 后得到：

$$
X \in \mathbb{R}^{N \times 1 \times H \times H}
$$

### Step 3. 第一卷积块计算（Conv1 + ReLU + Pool）
参数：`Conv2d(1, 32, kernel=7, stride=1, padding=3)`。

卷积输出尺寸公式：

$$
H_{out}=\left\lfloor\frac{H+2P-K}{S}\right\rfloor+1
$$

代入 `H=64, K=7, P=3, S=1`：

$$
H_{out}=\left\lfloor\frac{64+6-7}{1}\right\rfloor+1=64
$$

经 `MaxPool2d(2)` 后：

$$
64 \rightarrow 32
$$

因此形状：

$$
(N,1,64,64)\rightarrow (N,32,64,64)\rightarrow (N,32,32,32)
$$

### Step 4. 第二卷积块计算（Conv2 + ReLU + Pool）
参数：`Conv2d(32, 64, kernel=5, stride=1, padding=2)`，保持卷积前后空间尺寸一致。  
卷积后仍为 `32x32`，池化后变 `16x16`：

$$
(N,32,32,32)\rightarrow (N,64,32,32)\rightarrow (N,64,16,16)
$$

### Step 5. 展平 + 全连接得到特征与分类分数
展平维度：

$$
D_{flat}=64\times 16\times 16=16384
$$

通过 `fc1(16384 \rightarrow 1024)`：

$$
h=\text{ReLU}(W_1x_{flat}+b_1), \quad h\in\mathbb{R}^{1024}
$$

训练时再做 dropout，然后通过 `fc2(1024 \rightarrow C)`：

$$
z=W_2h+b_2,\quad z\in\mathbb{R}^{C}
$$

`z` 即 `logits`（不在 `forward` 内做 softmax）。

### Step 6. 损失函数与反向传播
`loss_fn = nn.CrossEntropyLoss()`，其内部等价于 `log_softmax + NLLLoss`。  
单样本损失：

$$
\mathcal{L}=-\log\frac{e^{z_{y}}}{\sum_{c=1}^{C}e^{z_c}}
$$

批量平均后，用 Adam 更新参数：

$$
\theta \leftarrow \theta - \eta \cdot \nabla_\theta \mathcal{L}
$$

代码循环对应：`zero_grad -> forward -> loss -> backward -> step`。

训练阶段还支持进度回调 `progress_callback(frac, text)`：  
- 开始时上报 `0/epochs`；  
- 每个 epoch 结束上报 `done/epochs`（如 `CNN 训练中：3/20 epoch`）。  
该回调由网页评估流程接入进度条显示，避免大数据集训练时“只转圈无反馈”。

### Step 7. 提取训练库嵌入特征
`compute_train_embeddings` 对训练图逐批前向，仅取 `forward_embeddings`：

$$
E_{train}=
\begin{bmatrix}
h_1^T\\
h_2^T\\
\cdots\\
h_M^T
\end{bmatrix}
\in\mathbb{R}^{M\times 1024}
$$

这里 `M` 为训练样本数。

### Step 8. 查询图最近邻识别
`predict_orl_embedding_nn_label` 流程：
1. 查询图得到 `q \in \mathbb{R}^{1024}`。
2. 与全部训练特征计算欧氏距离：

$$
d_i=\|E_{train}^{(i)}-q\|_2
$$

3. 取最小距离索引：

$$
i^*=\arg\min_i d_i
$$

4. 返回 `train_labels[i^*]` 作为识别结果。

---

## 6) 关键计算过程补充（参数量与复杂度）

### 6.1 参数量（以 ORL 输入 `64x64` 为例）
- `conv1` 参数：$32\times(1\times 7\times 7)+32=1600$
- `conv2` 参数：$64\times(32\times 5\times 5)+64=51264$
- `fc1` 参数：$16384\times 1024+1024=16778240$
- `fc2` 参数：$1024\times C + C = 1025C$

总参数：

$$
P_{total}=1600+51264+16778240+1025C
$$

若 ORL 为 `C=40`，则：

$$
P_{total}=16872104
$$

### 6.2 最近邻阶段时间复杂度
查询一次需要计算 `M` 个 1024 维距离，复杂度近似：

$$
\mathcal{O}(M \cdot 1024)
$$

若后续扩库，可考虑类中心原型或 ANN（近似最近邻）加速。

---

## 7) 依赖关系
- **依赖库**：`torch`、`numpy`、`opencv-python`（`cv2`）、`torchvision`（MNIST demo）。
- **数据依赖**：`test_datasets/unified_face_data.py` 提供固定划分。
- **上层调用**：Streamlit 在侧栏将 **CNN** 作为 **降维方式**（`dim_red=="CNN"`）选项；分类固定为 **嵌入欧氏最近邻**（`classifier_mode` 在界面上锁定为该项）。`system/web_app.py` → `web_ui` 流水线调用本模块训练/推理。

---

## 8) 修改指引（避免常见错误）
- 改 `input_hw` 时，必须保证可被 4 整除，否则两次池化后维度不合法（代码已有检查）。
- 改卷积核/步长/填充时，必须同步重算 `fc1` 输入维度（`flat_dim`）。
- 若将识别策略从 1-NN 改为 softmax 分类，需在文档中明确“闭集分类”与“检索式识别”的差异。
- 若改损失函数（如 ArcFace/Triplet），需同步补充新公式与推理流程。

---

## 9) 实现记录要求
- 文档更新应至少覆盖：输入形状、每层输出形状、损失公式、识别决策规则。
- 代码改动后需同步更新本文件对应 Step 与公式，保持“文档-实现”一一可映射。
