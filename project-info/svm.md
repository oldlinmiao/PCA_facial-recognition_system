# 模块：线性 SVM（投影空间）

## 职责
在已算好的训练投影矩阵上拟合多类线性 `SVC`，并对单样本输出决策分数或用于界面展示。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/SVM.py` | `fit_linear_svm`、`decision_scores_one_sample`（及文件内与 PCA/KPCA 投影配合的辅助逻辑） |

## 依赖关系
- **依赖**：`sklearn.svm.SVC`（线性核、OvR 等与代码一致）；输入特征来自 `inference.project_face` 或等价投影。
- **被调用**：`web_app.py` 当分类器选「SVM」时。

## 修改指引
- 改核或多类策略时：与 `web_app` 中准确率计算、单张预测分支保持一致，并注明是否仍符合「线性 SVM」课题表述。
