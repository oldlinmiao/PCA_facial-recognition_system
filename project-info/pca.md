# 模块：PCA 降维

## 职责
在训练集上拟合特征脸（均值脸、特征向量），支持全量拟合后按 `k` 或方差阈值截取；输出 `PcaModel` 供投影与匹配。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/PCA.py` | `PcaModel`（dataclass）、`_pca_fit_eigh`、`extract_pca_features_full`、`extract_pca_features`、`pca_select_components` |

## 依赖关系
- **被调用**：`inference.py`（`project_image`）、`web_app.py`、`main.py`。
- **依赖**：`preprocess` 输出的浮点图向量。

## 修改指引
- 改变 `k` 语义或方差阈值时：同步 `web_app.py` 中滑块/默认值与 `INDEX` 相关文档。
