# 模块：预处理

## 职责
将单张或批量人脸图像转为灰度、固定尺寸、可选直方图均衡、归一化到 [0,1]，供 PCA/KPCA/CNN 输入。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/preprocess.py` | `normalize_face_image()`、`preprocess_batch()`、`to_column_matrix()` |

## 依赖关系
- **被调用**：`main.py`、`web_app.py`、训练/评估流水线中凡需统一图像格式处。
- **依赖**：OpenCV、`numpy`。

## 修改指引
- 改默认尺寸（如 64×64）时：全局搜索 `64, 64` 与 CNN 输入常量，避免与 `CNN.py` / `web_app.py` 不一致。
