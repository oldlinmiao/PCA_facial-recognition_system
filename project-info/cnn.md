# 模块：CNN（PyTorch）

## 职责
提供与课程 nndl chap5 风格一致的卷积网络；在 ORL 等数据上训练后，用**深度特征嵌入**做最近邻（与 PCA 空间最近邻叙事对齐）；可选 MNIST 演示。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/CNN.py` | `NndlStyleCNN`、`train_orl_cnn`、嵌入预测相关函数（如 `forward_embeddings`、`predict_orl_embedding_nn_label` 等，以代码为准） |

## 依赖关系
- **依赖**：`torch`、`torchvision`（见根目录 `requirements.txt`）。
- **被调用**：`web_app.py` 当分类器选「CNN」时。

## 修改指引
- 未安装 PyTorch 时页面会提示安装；改网络结构时同步训练 epoch、输入尺寸与 `web_app` 中常量。
