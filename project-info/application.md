[application.md](https://github.com/user-attachments/files/35802235/application.md)
# 模块：CLI 与 Streamlit 应用（详细版）

## 1) 职责
- **CLI**：执行固定流程实验，输出日志与准确率。
- **Web**：单页 **人脸识别**（`test_page`）；参数侧栏、流水线指标、可视化与演示数据落盘。

---

## 2) 代码入口
| 文件 | 关键符号 |
| --- | --- |
| `system/main.py` | `run_v1_pipeline()` |
| `system/start.py` | `main()`、`run_frontend()`、`run_cli_pipeline()` |
| `system/web_app.py` | 薄入口，转发至 `web_ui.app.main()` |
| `system/web_ui/app.py` | `main()`：页眉文案、页面路由 |
| `system/web_ui/pages/test_page.py` | `render()`：人脸识别主流程、固定划分摘要指标、单张 Top-2（**不展示**每类 P/R/F1 表与混淆矩阵） |
| `system/other/precompute_thesis_figures.py` | 归档：离线遍历四数据集与指定模型/k，写出 12 张 PNG + 清单（评测走 `cached_pipeline._evaluate_core`）；**不由网页展示** |
| `system/other/web_ui/thesis_figures_spec.py` | 归档：12 图文件名、数据集 slug、k 网格与 9 模型列表（论文口径） |
| `system/other/web_ui/thesis_figures_build.py` | 归档：Matplotlib 绘图函数（柱状/折线/雷达/混淆矩阵/对数时间） |
| `system/other/web_ui/compare_grid_cache.py` | 归档：`build_compare_grid_rows` 等（固定 k 网格） |
| `system/other/web_ui/compare_presets.py` | 归档：通用对比预设列表（网格脚本等） |
| `system/other/build_compare_grid_cache.py` | 归档：生成 `compare_grid_cache.json` / 折线 PNG |
| `system/history/compare_grid_cache.json` | 可选网格缓存（对比页不依赖） |
| `cache/thesis_figures/` | 论文对比图输出目录（运行预计算脚本后生成；仅离线使用） |
| `system/web_ui/cached_pipeline.py` | `cached_preprocessed_split`、`prepare_pca_classifier_bundle`、`evaluate_configuration`、`cached_baseline_accuracy` |
| `system/web_ui/dataset_k.py` | 复杂度 α、冻结基准 **k**、`suggested_k()` |
| `system/web_ui/metrics_eval.py` | 每类 P/R/F1 + macro、混淆矩阵、提升幅度辅助 |
| `system/web_ui/top2.py` | 全体训练样本欧氏距离 Top-2（与 PRD 一致） |
| `system/history/recognition_history.json` | 单张识别历史 |

---

## 3) 关键变量说明
| 变量 | 含义 | 示例 |
| --- | --- | --- |
| `dataset` | 当前数据集选项 | ORL / Yale / Yale B / AR |
| `dim_red` | 降维/特征路线 | PCA / KPCA（手搓）/ **CNN**（CNN 为端到端深度特征，不经 PCA/KPCA） |
| `kpca_kernel` | 手搓 KPCA 核类型（仅 `dim_red==KPCA`） | `rbf` / `poly` / `sigmoid` |
| `classifier_mode` | 分类方法 | 欧氏最近邻 / SVM（**CNN 路线固定为嵌入空间欧氏最近邻**，网页侧栏对该项禁用） |
| `accuracy` | 当前实验准确率 | 0~1 |
| `baseline_accuracy` | **PCA + 欧氏最近邻**，**k** 取 `dataset_k.K_BASELINE_FROZEN` | 0~1 |
| `improvement_percent` | $(\mathrm{Acc}-\mathrm{Acc}_{base})/\mathrm{Acc}_{base}\times 100\%$ | 百分比或空（基线为 0 时） |
| `train_time_sec` / `infer_time_sec` | 评估阶段训练与推理总耗时（内部秒） | 页面展示统一换算为 **ms** |

---

## 4) 完整实现流程（Step）

### Step 1. 用户选择参数
在 CLI 或网页侧栏选择数据集、降维、分类器与超参（**k**、PCA 方差阈值、KPCA 核等）。**β∈[0.8,1.2]** 用于公式推荐 **k** 提示；冻结基线 **k** 见 `dataset_k.K_BASELINE_FROZEN`。

### Step 2. 缓存与训练
`cached_preprocessed_split` 缓存划分与预处理图；`cached_pca_full` / `cached_kpca_full` 缓存完整降维拟合；`prepare_pca_classifier_bundle` 按 **k** 截取并重训 SVM（若选）；CNN 由 `prepare_cnn_bundle` 缓存训练与嵌入。评测字典含 **第一结果 / 第二结果准确率**（投影或嵌入空间中第 1、第 2 近训练样本身份与真值一致的比例）。  
Yale B 数据来源固定为 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）/`，并兼容 `yaleB*` 子目录布局与 `CroppedYalePNG` 平铺命名布局。

### Step 3. 评估
`evaluate_configuration` 在固定测试集上推理，统计准确率、每类 P/R/F1 与 macro、混淆矩阵、训练/推理耗时、PCA 累积方差贡献率、KPCA 核空间能量累积比（相对完整谱归一化）、相对基线的提升幅度（**测试页仅展示摘要指标**，不渲染 P/R/F1 表与混淆矩阵；耗时展示为 **ms**）。

说明：第一结果准确率与第二结果准确率分别对应第 1 / 第 2 近训练样本身份命中率；在某些参数下两者可能相等，属正常统计结果。

### Step 4. 单张预测
`top2_nearest_training_samples`：在统一向量空间对 **全体训练样本** 算欧氏距离，取最小的两个训练点及其身份。

### Step 5. 可选历史
单张结果追加 `recognition_history.json`。

（原「对比报告」「应用」网页已移除；对应脚本已归档到 `system/other/`。论文 12 图仍可由 `other/precompute_thesis_figures.py` 写入 `cache/thesis_figures/`，供文档或离线查看。）

---

## 5) 关键公式

$$
\text{accuracy}=\frac{\text{correct}}{\text{total}}
$$

$$
\text{提升幅度}=\frac{\mathrm{Acc}-\mathrm{Acc}_{\mathrm{base}}}{\mathrm{Acc}_{\mathrm{base}}}\times 100\%
$$

主特征维数推荐（与 PRD 一致）：

$$
k=\min\!\left(\operatorname{round}\!\left(\frac{N_{\mathrm{train}}}{P}\cdot\alpha\cdot\beta\right),\,200\right)
$$

---

## 6) 依赖关系
- 聚合 `datasets`、`preprocess`、`PCA`/`KPCA`、`inference`、`SVM`、`CNN`
- 当前测试页界面依赖 `streamlit`
- 归档脚本（`system/other/**`）依赖 `pandas`、`matplotlib`

---

## 7) 修改指引
- 改 CLI：同步 `system/README` 启动说明。
- 改 UI 选项：同步 `cached_pipeline` 缓存键；离线网格/预计算脚本在 `system/other/`。
- 新增页面：在 `web_ui/pages/` 增加模块并在 `web_ui/app.py` 注册。

---

## 8) 实现记录要求
- 记录「用户操作→模块调用→结果展示/落盘」全过程。
- 指标口径变更时补公式、变量与代码位置（尤其 **Top-2**、**基线 k**、**核空间能量比**）。
