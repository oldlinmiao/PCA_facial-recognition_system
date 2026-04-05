---
name: PCA人脸识别V1讨论
overview: 先完成毕业论文项目V1方案确认：以 cv2+numpy 为主，先打通 ORL 数据集上的 PCA 识别主流程（固定8/2划分），暂不引入复杂对齐；随后再规划迭代升级。
todos:
  - id: confirm-v1-pipeline
    content: 确认V1四阶段流程与cv2+numpy实现边界
    status: completed
  - id: confirm-file-structure
    content: 确认system目录下模块拆分与main.py串联方式
    status: completed
  - id: confirm-pca-details
    content: 确认PCA训练关键细节（k值起点、距离度量、输出格式）
    status: completed
  - id: define-v1-success-criteria
    content: 确定V1可交付标准与后续升级触发条件
    status: completed
isProject: false
---

# PCA 人脸识别 V1 方案（讨论确认版）

## 已确认决策

- 目标阶段：V1 先打通完整流程，可运行优先，暂不追求最优准确率。
- 技术偏好：以 `cv2 + numpy` 为主（符合你的熟悉度）。
- 数据集：`data/ORL dataset/ORL Faces Database`。
- 划分策略：先用固定 A 方案（每人 8 张训练、2 张测试），效果稳定后再考虑 B/C。
- 目录边界：仅在 `PCA_facial recognition_system` 内工作；`Lin_try/` 和 `data/` 禁改（读取/复制遵守既定规则）。

## V1 推荐技术路线

1. **输入层**：读取 ORL 数据集，支持按身份和图片序号访问（如 s1 全部图片、s2 第3张）。
2. **预处理层（V1）**：灰度化 + 统一尺寸 + 像素归一化 + 可选直方图均衡。
3. **训练层（PCA）**：
  - 图像展平为向量并堆叠为矩阵 `X`
  - 计算平均脸 `mean_face`
  - 去均值 `A = X - mean_face`
  - 计算协方差等价形式并求特征值/特征向量
  - 选取前 `k` 个主成分得到特征脸空间
  - 投影训练样本得到训练特征系数
4. **推理层**：
  - 测试图像同样预处理并投影到特征脸空间
  - 与训练系数做距离比较（欧氏距离）
  - 输出预测身份与距离
5. **主程序**：`main.py` 串联“加载 -> 训练 -> 推理 -> 输出结果”。

## 建议文件组织（与你想法一致）

- [D:\VSCode\hello world\PCA_facial recognition_system\system\data_io.py](D:\VSCode\hello world\PCA_facial recognition_system\system\data_io.py)：数据读取与索引（按 s1/s2、按第N张访问）
- [D:\VSCode\hello world\PCA_facial recognition_system\system\preprocess.py](D:\VSCode\hello world\PCA_facial recognition_system\system\preprocess.py)：灰度/尺寸/归一化/均衡
- [D:\VSCode\hello world\PCA_facial recognition_system\system\train_pca.py](D:\VSCode\hello world\PCA_facial recognition_system\system\train_pca.py)：训练阶段
- [D:\VSCode\hello world\PCA_facial recognition_system\system\inference.py](D:\VSCode\hello world\PCA_facial recognition_system\system\inference.py)：推理与最近邻识别
- [D:\VSCode\hello world\PCA_facial recognition_system\system\main.py](D:\VSCode\hello world\PCA_facial recognition_system\system\main.py)：流程入口

## 讨论优先级（下一轮）

- 先确定 `k` 的初始值（例如 20/40/60 中选一个起点）。
- 明确“识别输出格式”（只输出身份，还是身份+距离+是否通过阈值）。
- 定义 V1 成功标准（例如在 ORL 上先达到可复现运行与基础正确率）。

## 验收口径（V1）

- 能读取 ORL 并按身份/序号访问图片。
- 能完成训练并对测试集逐张推理。
- 能输出每张测试图像预测身份。
- 有基础结果统计（总数、正确数、准确率）。

