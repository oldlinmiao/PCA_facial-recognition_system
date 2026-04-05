# 模块：投影与匹配

## 职责
在 PCA / KPCA / KPCA2.0 模型上将单张图投影到列向量；训练集最近邻匹配；标签与距离返回；批量评估准确率；为 SVM/CNN 分支提供辅助下标查找。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/inference.py` | `project_image`、`project_face`、`match_face_identity`、`best_train_index_for_label`、`evaluate_predictions`、`_get_kpca_v2_module` |

## 依赖关系
- **依赖**：`PCA.py`、`KPCA.py`、`KPCA_v2`（按 `dim_red` 分支）。
- **被调用**：`main.py`、`web_app.py`、`SVM.py`（与投影配合时）。

## 修改指引
- 新增降维后端时：在 `project_face` / `match_face_identity` 增加分支，并更新 `pca.md` / `kpca.md` 交叉引用。
