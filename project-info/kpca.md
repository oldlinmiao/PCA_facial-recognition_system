# 模块：KPCA / KPCA2.0 / 扫参

## 职责
核 PCA 路线：与 sklearn `KernelPCA` 对齐的拟合与投影；`KPCA_v2` / `KPCA2.0` 为增强或替代实现（注意模块名与 `import` 路径）；`kpca_svm_k_sweep.py` 用于 ORL 上扫 `k` 与 SVM 准确率。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/KPCA.py` | `KpcaModel`、`extract_kpca_features_full`、`extract_kpca_features`、`kpca_select_components`、`project_kpca` |
| `system/KPCA_v2.py` | `KPCA2.0` 分支使用的投影等（与 `inference.dim_red == "KPCA2.0"` 对应） |
| `system/KPCA2.0.py` | 文件名含点号，勿用 `importlib` 随意加载；见 `inference._get_kpca_v2_module` 注释 |
| `system/kpca_svm_k_sweep.py` | 命令行扫参脚本（独立运行） |

## 依赖关系
- **被调用**：`inference.project_face`、`web_app.py` 降维选项。
- **依赖**：`sklearn.decomposition.KernelPCA`（实现路径以代码为准）。

## 修改指引
- 改 RBF `gamma`、核类型时：检查 `web_app` 中默认与缓存键；扫参结果仅对 ORL 固定划分作参考。
