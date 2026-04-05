---
name: eigenface-face-recognition-framework
overview: 搭建一个基于特征脸的人脸识别系统框架，将现有实验脚本重构为清晰的训练与推理模块，并区分数据库图像处理与实时捕获图像处理。
todos:
  - id: design-core-eigenface-model
    content: 整理并抽象出特征脸核心模型接口（均值、特征脸、投影、保存/加载）
    status: completed
  - id: separate-db-and-capture-modules
    content: 规划数据库图像处理模块与捕获图像处理模块的职责边界与调用关系
    status: completed
  - id: map-existing-111py-logic
    content: 将當前 111.py 中的 PCA、预测与评估逻辑映射到新的模型与模块接口上
    status: cancelled
  - id: define-train-and-infer-entrance
    content: 设计面向用户的训练脚本與推理脚本入口（main_train.py 和 main_infer.py）
    status: completed
isProject: false
---

### 按流程图搭建：两模块 + 分类器 → 最终决定

完全依照你提供的框架图，系统由**两个虚线框模块**加**中央分类与决策**组成：

- **模块一（底部虚线框）— 数据库图像 / 训练阶段**：处理训练集，得到特征脸模型与已知人脸在特征空间中的表示，供分类器使用。
- **模块二（顶部虚线框）— 测试/拍摄图像 / 推理阶段**：处理单张测试图像或相机拍摄图像，得到其特征表示，送入分类器。
- **中央路径**：分类器比较未知脸与已知脸的特征向量，输出**最终决定**（身份或“未知”）。

技术栈沿用现有 [111.py](d:\VSCode\PCA_facial recognition_system\111.py)：Python + `numpy` + `PIL`/`cv2`，可选 `matplotlib` 做可视化。

**与流程图一一对应的数据流**（图中术语 → 代码职责）：

```mermaid
flowchart TD
  subgraph trainModule [模块一：数据库图像处理]
    A1[训练集] --> A2[1. 预处理]
    A2 --> A3[2. 创建图像矩阵]
    A3 --> A4[3. 计算平均图像]
    A4 --> A5[4. 减去平均值]
    A5 --> A6[5. 计算特征向量和特征值]
    A6 --> A7[6. 处理输入图像]
  end

  subgraph inferModule [模块二：测试/拍摄图像处理]
    B1[测试图像 / 图像拍摄] --> B2[1. 预处理]
    B2 --> B3[2. 处理输入图像]
  end

  A7 --> C[分类器]
  B3 --> C
  C --> D[最终决定]
```



### 流程图各步骤与代码映射

**模块一（训练）— 图中 6 步 + “处理输入图像”**

- **训练集**：输入为 Gallery 目录下按人分文件夹的图片。代码：从 `Gallery` 读取，得到 `images`、`labels`、`image_shape`（与 111.py 一致）。
- **1. 预处理**：灰度、统一尺寸、对齐。封装为 `preprocess_for_training(images)`，灰度、resize 到统一高×宽。
- **2. 创建图像矩阵**：每张图拉成向量，堆成矩阵 X。代码：`X = np.resize(images, (n, h*w))`，即 111.py 中现有做法。
- **3. 计算平均图像**：训练集均值脸。代码：`mean = np.mean(X, axis=0)`。
- **4. 减去平均值**：中心化，为 PCA 准备。代码：`X_std = X - mean`。
- **5. 计算特征向量和特征值**：PCA 得到特征脸。代码：`cov = X_std @ X_std.T`，特征分解，得到 `eigenfaces`、`eigenvalues`（复用 111.py 逻辑）。
- **6. 处理输入图像**：训练集投影到特征脸空间，得到已知人脸特征库。代码：`trainE[i] = eigenfaces[:k].dot(X_std[i])`，并将 `mean`、`eigenfaces`、`labels`、`trainE`、`image_shape` 保存为模型。

**模块二（推理）— 图中 2 步**

- **测试图像 / 图像拍摄**：输入为单张测试图或相机帧。测试图：读文件；拍摄：`cv2.VideoCapture` 取帧，可选人脸检测裁剪。
- **1. 预处理**：与训练一致（灰度、尺寸、对齐）。同一套 `preprocess_face(img, image_shape)`，保证与训练尺寸一致。
- **2. 处理输入图像**：减均值并投影到特征脸空间。加载模型中的 `mean`、`eigenfaces`；`E = eigenfaces[:k].dot(face_vector - mean)`，得到待识别特征向量。

**中央：分类器 → 最终决定**

- **分类器**：将“2. 处理输入图像”得到的特征向量，与训练阶段保存的 `trainE`（已知人脸特征）比较。实现方式与 111.py 中 `predictSingle` 一致：欧式距离找最近邻，可选 k-NN 或阈值判断“未知”。
- **最终决定**：输出识别结果（身份 ID 或“未知”），可供 GUI/命令行/摄像头画面显示。

### 建议文件与包结构（按图拆分）

- `**eigenface_model.py`**（核心：图中“创建图像矩阵”～“计算特征向量和特征值”+“处理输入图像”）
  - 创建图像矩阵、均值、中心化、协方差、特征分解、归一化特征脸 → `compute_eigenfaces(images) -> (mean, eigenfaces, eigenvalues)`
  - 单张/多张投影 → `project_images(..., mean, eigenfaces, k)`
  - 模型持久化 → `save_model` / `load_model`（含 mean、eigenfaces、labels、train_projections、image_shape）
- `**db_processor.py`**（模块一整体：训练集 → 预处理 → … → 处理输入图像 → 写入模型）
  - 训练集读取、图中步骤 1～6 的串联、保存模型；对外接口如 `train_and_save(gallery_dir, model_path, k)`。
- `**capture_processor.py`**（模块二整体：测试/拍摄 → 预处理 → 处理输入图像）
  - 输入：测试图像路径或相机；图中两步预处理 + 投影；调用分类器需能访问已保存的 `trainE`、`labels`（通过 `load_model`）。
- `**classifier.py**`（图中“分类器”+“最终决定”）
  - 输入：一条特征向量 + 已知特征库 `trainE`、`labels`；输出：`(predicted_id, distance)` 或 `(None, distance)` 表示未知。与 111.py 的 `predictSingle` 逻辑一致。
- `**main_train.py**`：仅跑模块一，调用 `db_processor.train_and_save`。
- `**main_infer.py**`：仅跑模块二 + 分类器；支持“测试图像”或“图像拍摄”，输出最终决定。

### 针对你当前代码的对照与重用

- 你当前的 `111.py` 已经实现了：
  - 从 `Gallery`/`Probe` 读取图像和标签
  - PCA/特征脸计算与可视化
  - `predictSingle`、`predict` 以及准确率曲线
- 在重构时，重点是：
  - **把全局变量 (`images`, `labels`, `eigenfaces`, `trainE`, `testE`, `mean`) 收拢到一个 `EigenfaceModel` 类或模型字典中**。
  - 把测试集 `Probe` 上的预测逻辑改成一个通用的“给你一张新脸，就返回最相近的标签”的推理接口，这样捕获图像模块可以直接复用。

### 简要的类设计建议（可选）

- `**class EigenfaceRecognizer`** in `eigenface_model.py`
  - `fit(gallery_dir, k)`
  - `save(model_path)` / `load(model_path)`
  - `predict(face_image, k=None)`：输入单张预处理好的图像（或 `numpy` 数组），返回预测标签和距离。
- 这样 `db_processor` 只负责 `fit + save`，`capture_processor` 负责 `capture + preprocess + recognizer.predict`，结构简单清晰。

