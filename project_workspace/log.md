[Uploading log.md…]()
# 变更日志

## 2026-05-07 04:35:03
- 作者: AI
- 文件: `.env.example`、`project-info/config.md`、`project-info/svm.md`、`project-info/kpca.md`、`project-info/technical-architecture.md`、`project_workspace/log.md`
- 原因: 与实现一致：恢复脱敏环境变量模板；修正 SVM/KPCA 模块文档中仍指向 `web_app.py` 旧私有符号的问题。
- 改动: 新增根目录 `.env.example`（`KIMI_API_KEY` / `ZHIPU_API_KEY`）；`config.md` 明确 `ENV_FILE`、自检脚本与主流程关系；`svm.md` / `kpca.md` 改为以 `web_ui/cached_pipeline.py`、`classifier_heads.py`、`test_page.py` 为主；架构文档中 `.env` 说明与 `config.md` 对齐。
- 影响: 文档与当前 Streamlit 分层一致；协作者可按模板配置可选 API 键。
- 验证: 人工对照 `config.py`、`cached_pipeline.py`、`classifier_heads.py`、`SVM.py`；未跑集成测试。
- 边界: 遵守 `change-boundary.md`（根目录与 `project-info/**`、`.env.example`、`project_workspace/log.md`）。

## 2026-05-07 04:28:37
- 作者: AI
- 文件: `.cursor/rules/use-rules/workflow-prompts.mdc`、`.cursor/rules/project-rules/project-basics.mdc`、`project_workspace/log.md`
- 原因: 用户要求将「每次更新须同步相关文件、避免前后矛盾」写入 Cursor 规则并落实。
- 改动: 在协作流程中增加「一致性同步」强制条款与收尾自检；在执行硬规则中明确实现与文档须同步更新。
- 影响: 后续改动需同时维护代码与对应 `project-info`/索引文档，或在收尾中声明未同步项与计划。
- 验证: 人工审阅两处 `.mdc` 与日志条目；未跑测试（仅规则与日志）。
- 边界: 遵守 `change-boundary.md`（`.cursor/rules/**`、`project_workspace/log.md`）。

## 2026-05-06 16:48:34
- 作者: AI
- 文件: `project_workspace/log.md`
- 原因: 用户按调试流程复现；分析 `debug-193771.log`（会话 `193771`）。
- 证据: `H13` `using Yale B KPCA balanced subset`，`subset_train_count`=336、`max_per_subject`=12；`H12` `enter KPCA branch`；`H11` `linear/KPCA model bundle ready`（约 1s 内）；随后 `H9` `_evaluate_core` 为 Yale B + PCA + 欧氏最近邻，对应 `evaluate_configuration` 末尾 baseline，属预期。
- 结论: **Yale B + KPCA + SVM** 网页路径已跑通（子集训练）；本轮日志未含 `H10/H14`，**Yale B + CNN** 需另跑一次核对。
- 边界: 遵守 `change-boundary.md`（仅 `project_workspace/log.md`）。

## 2026-05-06 16:18:33
- 作者: AI
- 文件: `system/web_ui/cached_pipeline.py`、`project_workspace/log.md`
- 原因: 复现日志显示 `Yale B + KPCA` 已进入 `cached_kpca_full` 前阶段后长时间无返回（非崩溃，属全量精确 KPCA 计算量爆炸）；用户反馈 `Yale B` 下 KPCA/CNN “跑不了”。
- 改动: 在网页评估路径新增保护：`Yale B + KPCA` 与 `Yale B + CNN` 直接快速失败并给出明确提示（改用 PCA 或先做子集/离线跑），同时记录 H13/H14 调试日志。
- 影响: 避免前端长时间“像卡死”；对上述组合改为可解释的即时错误提示。
- 验证: `python -m py_compile system/web_ui/cached_pipeline.py` 通过；`ReadLints` 无新增问题。
- 边界: 遵守 `change-boundary.md`（仅 `system/**`、`project_workspace/log.md`）。

## 2026-05-06 18:30:00
- 作者: AI
- 文件: `system/start.py`、`project_workspace/log.md`
- 原因: 用户要求撤销 `--mode` 别名/容错（`fronten`→`frontend` 等），恢复严格三选一。
- 改动: 删除 `_parse_mode`，`--mode` 恢复为 `choices=["hint", "cli", "frontend"]` 及原 help 文案。
- 影响: 须完整输入 `frontend`；`fronten` 等拼写会再次触发 argparse 报错。
- 验证: `python -m py_compile system/start.py` 通过。
- 边界: 遵守 `change-boundary.md`。

## 2026-05-06 18:00:00
- 作者: AI
- 文件: `system/start.py`、`project_workspace/log.md`
- 原因: 终端报错 `invalid choice: 'fronten'`：用户将 `frontend` 少打末尾字母；属输入误差但易重复。
- 改动: `--mode` 改为 `type=_parse_mode`，接受别名 `web`、`streamlit`，并将 `fronten` 映射为 `frontend`。
- 影响: 启动命令更宽容；非法值仍报错并提示可用取值。
- 验证: `python -m py_compile system/start.py` 通过。
- 边界: 遵守 `change-boundary.md`（`system/**`、`project_workspace/log.md`）。

## 2026-05-06 17:05:00
- 作者: AI
- 文件: `system/web_ui/image_io.py`、`system/web_ui/app.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 运行证据（`system/debug-193771.log` 第19–20、52–53 行）表明手动评估流程已成功；终端出现 `MediaFileStorageError: Missing file ...`（长时间重跑后 `st.image` 关联的媒体 ID 失效）。
- 改动:  
  1) `image_io.gray_to_png_bytes`：灰度图编码为 PNG 字节再交给 `st.image`；  
  2) `test_page.py` 所有预览/匹配图改用该路径；  
  3) 删除调试模块 `agent_debug.py` 及 `app.py`/`test_page.py` 埋点；删除会话日志文件。
- 影响: 预览与识别结果图在重跑后重新注册媒体，减轻 Missing media 报错；无 NDJSON 调试输出。
- 验证: `python -m py_compile` 涉及文件通过；`ReadLints` 无新增问题。
- 边界: 遵守 `change-boundary.md`（仅 `system/**`、`project_workspace/log.md`）。

## 2026-05-06 16:20:00
- 作者: AI
- 文件: `system/web_ui/agent_debug.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 复现时未生成预期 NDJSON（`agent_debug` 曾指向根目录且 `OSError` 被吞）；首屏在 `evaluate_configuration` 返回前整页阻塞，大库组合易被误认为「运行不出来」。
- 改动:  
  1) `agent_debug.py`：日志改为 `system/debug-193771.log`，写入失败时打印 `stderr`；  
  2) `test_page.py`：整测试集评估改为点击 **计算测试集指标** 后执行，配置变更时先提示并 `st.stop()`，再评估完成后 `st.rerun()` 刷新指标区。
- 影响: 页面可立即显示；指标需手动触发（侧边栏变更后需再点）。调试埋点保留至验证通过或用户要求移除。
- 验证: `ReadLints` 通过；浏览器应先看到说明与按钮，评估后 `system/debug-193771.log` 应有记录。
- 边界: 遵守 `change-boundary.md`（仅 `system/**`、`project_workspace/log.md`）。

## 2026-05-06 15:00:00
- 作者: AI
- 文件: `ARCHITECTURE.md`、`project_workspace/log.md`
- 原因: 用户要求架构简文与实现一致，标明 SVM 为仓库内手写而非 Scikit-learn。
- 改动: 定位段、分层表与 Mermaid「分类/匹配」节点统一为「手搓线性 SVM（SGD + 多类 hinge）」表述。
- 影响: 仅文档。
- 验证: 通读 `ARCHITECTURE.md` 与 `system/SVM.py` 表述一致。
- 边界: 遵守 `change-boundary.md`（根目录 `ARCHITECTURE.md`、`project_workspace/log.md`）。

## 2026-05-06 14:30:00
- 作者: AI
- 文件: `project-info/svm.md`、`project_workspace/log.md`
- 原因: 用户质疑文档中 SVM 写成 Scikit-learn，与当前 `system/SVM.py` 手写 `LinearSVM`（SGD + 多类 hinge）不一致。
- 改动: 将 Step 1–8、依赖、参数与修改指引改为与代码一致；保留软间隔等背景公式并注明与 SGD 实现路径的区别。
- 影响: 仅文档；消除对 `sklearn.svm.SVC` 的误导描述。
- 验证: 通读 `project-info/svm.md` 与 `system/SVM.py` 对照无矛盾。
- 边界: 遵守 `change-boundary.md`（`project-info/**`、`project_workspace/log.md`）。

## 2026-05-06 12:00:00
- 作者: AI
- 文件: `ARCHITECTURE.md`、`project_workspace/log.md`
- 原因: 用户希望在架构简文中补充可视化图表，便于快速理解分层、数据流与仓库边界。
- 改动: 在「分层」「数据流」「仓库边界」三节各增加一处 Mermaid 图（流程图 / 子图），保留原有表格与条目说明。
- 影响: 仅文档；预览需支持 Mermaid 的 Markdown 渲染（如 VS Code 插件、GitHub）。
- 验证: 本地打开 `ARCHITECTURE.md` 预览 Mermaid 是否正常渲染。
- 边界: 遵守 `change-boundary.md`（根目录 `ARCHITECTURE.md`、`project_workspace/log.md`）。

## 2026-05-06 04:50:23
- 作者: AI
- 文件: `system/web_ui/agent_debug.py`、`system/web_ui/app.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户反馈「运行不出来」；需在无猜测前提下用 NDJSON 区分导入/预处理阻塞、整页评估耗时、或评估异常。
- 改动: 新增 `agent_debug.py`（写入仓库根目录 `debug-193771.log`）；在 `app.py` 的 `main()` 与 `test_page.render()` 关键路径打点（含 `evaluate_configuration` 前后与异常类型）。
- 影响: 仅调试输出；不改变识别逻辑。旧版 `system/debug-193771.log` 已删除以免与新版路径混淆。
- 验证: `ReadLints` 通过；待用户复现后根据根目录 `debug-193771.log` 行级证据再定修复。
- 边界: 遵守 `change-boundary.md`（仅 `system/**`、`project_workspace/log.md`）。

## 2026-05-05 18:47:04
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户反馈 1) 网站未明显看到“双正确率”；2) 需明确该指标适用于 SVM/CNN 而非仅欧氏；3) 右侧标题“Top-2 训练样本”不准确，应表达为识别结果。
- 改动:  
  1) 指标布局由 7 列改为两行：第一行保留 Top-1/Top-2/双正确率/基线提升，第二行单独展示时间指标，提升可见性；  
  2) “双正确率”help 文案补充“适用于欧氏/SVM/CNN 当前配置”；  
  3) 右侧标题改为“右侧：识别结果（Top-1 / Top-2）”。
- 影响: 页面信息层级更清晰，用户更容易观察到双正确率；指标口径说明与模型组合实际行为一致。
- 验证: `python -m py_compile system/web_ui/pages/test_page.py` 通过；`ReadLints` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05 18:43:21
- 作者: AI
- 文件: `system/web_ui/metrics_eval.py`、`system/web_ui/pages/test_page.py`、`project-info/inference.md`、`project_workspace/log.md`
- 原因: 用户明确了 Top-1/Top-2 口径与“9个模型各自独立评估”要求，并新增第三项指标“双正确率”（Top-1 与 Top-2 同时命中真值）。
- 改动:  
  1) `metrics_eval.py`：`neighbor_rank_accuracy_stats` 新增 `accuracy_neighbor_both` 与 `correct_neighbor_both` 统计；  
  2) `test_page.py`：主指标区新增“**双正确率**”，计数区新增“**双正确数**”；  
  3) `inference.md`：补充 Top-1准确率 / Top-2准确率 / 双正确率三项公式与定义。
- 影响: 页面与评估输出正式支持你定义的三指标口径；Top-1/Top-2 仍按模型独立策略生成（1NN/CNN 按距离，SVM 按分数）。
- 验证: `python -m py_compile system/web_ui/metrics_eval.py system/web_ui/pages/test_page.py` 通过；`ReadLints` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**`、`project-info/**`、`project_workspace/log.md`）。

## 2026-05-05 18:18:27
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户指出“第一/第二结果准确率”帮助文案写死为欧氏距离口径，与“按当前所选模型组合评估”不一致。
- 改动: 将两项指标的 help 文案改为模型无关表述：按“当前模型配置得到的第 1 / 第 2 候选身份”计算与真值一致比例。
- 影响: 页面解释与实际评估逻辑（欧氏/SVM/CNN 由当前配置决定）一致，避免误解为固定欧氏规则。
- 验证: `python -m py_compile system/web_ui/pages/test_page.py` 通过；`ReadLints` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05 18:09:50
- 作者: AI
- 文件: `system/classifier_heads.py`、`system/inference.py`、`system/web_ui/cached_pipeline.py`、`project-info/inference.md`、`project_workspace/log.md`
- 原因: 用户要求流程严格按「数据→降维算法→分类器→评估」分层，并强调欧氏距离应与 SVM 一样作为纯分类器处理。
- 改动:  
  1) 新增 `classifier_heads.py`，抽出并列分类器层：`topk_by_euclidean` 与 `topk_by_svm_scores`；  
  2) `inference.py` 改为复用分类器层实现 Top-2（Top-1/Top-2 同源）；  
  3) `cached_pipeline.py` 的测试集循环改为“降维投影后调用分类器层”，欧氏与 SVM 走统一分层；  
  4) `inference.md` 同步更新为“分类器层 + 评估层分离”口径。
- 影响: 代码结构更贴合论文流程表达；欧氏距离不再散落在评估循环中，SVM/欧氏在接口层并列；页面行为与指标口径保持一致。
- 验证: `python -m py_compile system/classifier_heads.py system/inference.py system/web_ui/cached_pipeline.py system/web_ui/pages/test_page.py` 通过；`ReadLints` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**`、`project-info/**`、`project_workspace/log.md`）。

## 2026-05-05 17:54:41
- 作者: AI
- 文件: `system/inference.py`、`system/web_ui/top2.py`、`system/web_ui/pages/test_page.py`、`project-info/inference.md`、`project_workspace/log.md`
- 原因: 用户指出 `inference.py` 仅有 Top-1，建议 Top-2 与 Top-1 统一在同一文件维护，避免前端侧散落实现。
- 改动:  
  1) 在 `inference.py` 新增统一入口 `top2_nearest_training_samples(...)`，覆盖 CNN / PCA(KPCA)+欧氏 / PCA(KPCA)+SVM 三种分支；  
  2) `web_ui/top2.py` 改为兼容转发层（调用 `inference` 新入口）；  
  3) `web_ui/pages/test_page.py` 改为直接从 `inference` 导入 Top-2 入口；  
  4) `project-info/inference.md` 同步 Top-2 入口归属与调用链更新。
- 影响: Top-1 / Top-2 核心推理逻辑统一在 `inference.py`，减少维护分散；前端显示行为保持不变。
- 验证: `python -m py_compile system/inference.py system/web_ui/top2.py system/web_ui/pages/test_page.py` 通过；`ReadLints` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**`、`project-info/**`、`project_workspace/log.md`）。

## 2026-05-05 17:52:42
- 作者: AI
- 文件: `INDEX.md`、`ARCHITECTURE.md`、`REQUIREMENTS.md`、`project-info/README.md`、`project-info/application.md`、`project-info/kpca.md`、`project-info/technical-architecture.md`、`project-info/product-requirements.md`、`project_workspace/log.md`
- 原因: 用户要求“索引以及其他文档全部完善”；此前 `system/other/` 归档后，文档中仍有部分旧路径与历史页面表述。
- 改动:  
  1) 根文档：`INDEX.md` 增加 `system/other/` 归档说明；`ARCHITECTURE.md` 修正模块路径并补充归档说明；`REQUIREMENTS.md` 将离线论文图脚本路径改为 `system/other/precompute_thesis_figures.py`。  
  2) `project-info`：`application.md` 全量更新离线脚本路径到 `system/other/**`，移除已迁移的 `application_store` 入口描述并补充“归档脚本依赖”；`kpca.md` 同步 `KPCA_v2.py`/`KPCA2.0.py` 与扫参脚本的新路径；`technical-architecture.md` 增加 `system/other/` 职责与当前单页现状；`product-requirements.md` 清理残留“对比实验者”场景并补充离线脚本位置；`README.md` 增补目录分工说明。  
- 影响: 文档导航、路径与当前代码结构保持一致；“当前主链路 vs 归档脚本”边界更清晰，减少后续维护歧义。
- 验证: `rg` 检索 `project-info/*.md` 与根文档，旧脚本旧路径引用已清理；`ReadLints` 未报新增问题。
- 边界: 遵守 `change-boundary.md`（仅修改根文档、`project-info/**`、`project_workspace/log.md`）。

## 2026-05-05 17:49:45
- 作者: AI
- 文件: `system/KPCA_v2.py`、`system/KPCA2.0.py`、`system/build_compare_grid_cache.py`、`system/precompute_thesis_figures.py`、`system/kpca_svm_k_sweep.py`、`system/data_preview.py`、`system/web_ui/application_store.py`、`system/web_ui/compare_grid_cache.py`、`system/web_ui/compare_line_chart.py`、`system/web_ui/compare_line_png.py`、`system/web_ui/compare_presets.py`、`system/web_ui/thesis_figures_build.py`、`system/web_ui/thesis_figures_spec.py`、`system/other/**`、`project_workspace/log.md`
- 原因: 用户要求仅保留当前主链路（手搓 `KPCA.py` + 前端测试页）并将 `system` 中未使用程序移入 `other` 文件夹。
- 改动: 新建 `system/other/` 与 `system/other/web_ui/`，将 KPCA 旧版本、对比页/应用页相关脚本、离线对比/论文图脚本及辅助脚本统一迁移；`system/web_ui/pages/test_page.py` 与当前前端依赖链路未改动。
- 影响: `start.py --mode frontend` 仅依赖的测试页功能保持不变；被迁移脚本不再位于原路径，若后续需要离线画图/扫参/旧 KPCA 对照，请从 `system/other/` 下运行或迁回。
- 验证: 1) `python -m py_compile start.py web_app.py web_ui/app.py web_ui/pages/test_page.py web_ui/cached_pipeline.py` 通过；2) `python -c "from web_ui.app import main; print('web_ui import ok')"` 通过。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05 17:41:18
- 作者: AI
- 文件: `system/PCA.py`、`project-info/pca.md`、`project_workspace/log.md`
- 原因: 用户提出 PCA 中同时使用两个矩阵（`C=1/n AA^T`、`L=1/n A^T A`），希望变量命名口径统一。
- 改动:  
  1) `PCA.py`：统一中心化矩阵变量为 `a_centered`，显式引入 `c_small`（对应 `C`）与 `_l_large`（对应 `L`）并补充注释；保持工程实现继续分解 `c_small`；  
  2) `pca.md`：变量表改为同时定义 `C` 与 `L`，Step 3 与关键公式同步说明“实现分解 `C`、与 `L` 共享非零特征值”。
- 影响: 数学符号与代码变量关系更清晰，便于论文叙述与代码阅读；算法行为与输出不变。
- 验证: `python -m py_compile system/PCA.py`（于仓库根目录）通过；`ReadLints` 对 `system/PCA.py`、`project-info/pca.md` 无新增错误。
- 边界: 遵守 `change-boundary.md`（仅修改允许路径 `system/**`、`project-info/**`、`project_workspace/log.md`）。

## 2026-05-05 17:35:46
- 作者: AI
- 文件: `REQUIREMENTS.md`、`project-info/product-requirements.md`、`project-info/application.md`、`project_workspace/log.md`
- 原因: 用户要求“根据当前文件完善相关文档”；近期实现已收敛为单页测试流程，且耗时展示改为 ms，需要同步 PRD/需求简表与应用模块文档，避免与旧版对比页/应用页规划口径混淆。
- 改动:  
  1) `REQUIREMENTS.md`：将核心能力更新为“测试页主流程 + 历史配置 + 离线论文图”，删除已下线网页对比/应用页表述；  
  2) `product-requirements.md`：第 5 节改为单页测试现状，补充第一/第二结果准确率定义与“二者可能相等”的说明，时间指标口径改为 ms；第 9 节标题由“评估与对比报告约定”收敛为“评估约定”，并移除与当前页面不一致的对比报告长段；  
  3) `application.md`：补充耗时内部秒、页面 ms 显示口径及第一/第二结果准确率可能相等的解释。
- 影响: 文档与当前 `system/web_ui/pages/test_page.py`、`system/web_ui/cached_pipeline.py` 的实际行为一致，减少答辩与开发沟通歧义。
- 验证: `python -m py_compile system/web_ui/pages/test_page.py`（语法通过）；`ReadLints`（`REQUIREMENTS.md`、`project-info/product-requirements.md`、`project-info/application.md`）无新增问题。
- 边界: 遵守 `change-boundary.md`（仅修改允许路径 `project-info/**`、根文档、`project_workspace/log.md`）。

## 2026-05-05 17:26:04
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户希望耗时单位改为毫秒，便于直观理解缓存命中下的微小耗时差异。
- 改动: 将展示函数改为 `_format_milliseconds_display(sec)`，统一把秒转换为毫秒显示；指标名称由「训练耗时(s)」「推理总耗时(s)」改为「训练耗时(ms)」「推理总耗时(ms)」。
- 影响: 耗时展示口径更直观（例如 `8.65e-05s` 将显示约 `0.087ms`）；仅改 UI 展示，不改计算逻辑。
- 验证: `python -m py_compile web_ui/pages/test_page.py`（于 `system` 目录）通过。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05 17:25:11
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户要求训练耗时必须显示为普通数字，不接受科学计数法。
- 改动: 调整 `_format_seconds_display(sec)`：当耗时 `<0.001s` 时改为十进制小数显示（最多 9 位小数并去除多余尾零），例如 `0.0000865`；其余仍保留三位小数。
- 影响: 极小耗时不再显示为 `8.650e-05`，而是 `0.0000865` 这类直观数字；仅影响展示，不影响计时计算。
- 验证: `python -m py_compile web_ui/pages/test_page.py`（于 `system` 目录）通过。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05 17:23:38
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户反馈 `PCA+欧式距离` 在缓存命中时训练耗时显示为 `0s`，需要避免小数取整误导。
- 改动: 新增 `_format_seconds_display(sec)`；当耗时 `<0.001s` 时使用科学计数法（如 `8.650e-05`），否则保持三位小数；训练耗时与推理总耗时统一接入该显示逻辑。
- 影响: 页面会正确展示极小但非零的耗时，不再出现“看起来是 0s”的误解；计算逻辑不变，仅显示层变化。
- 验证: `python -m py_compile web_ui/pages/test_page.py`（于 `system` 目录）通过。
- 边界: 遵守 `change-boundary.md`（仅修改 `system/**` 与 `project_workspace/log.md`）。

## 2026-05-05（移除 KPCA2.0 + 评测第一/第二结果准确率）
- 作者: AI
- 文件: `system/inference.py`、`system/web_ui/cached_pipeline.py`、`metrics_eval.py`、`constants.py`、`compare_presets.py`、`compare_grid_cache.py`、`pages/test_page.py`、`ui_text.py`、`precompute_thesis_figures.py`、`build_compare_grid_cache.py`；`project-info/application.md`、`kpca.md`、`inference.md`、`ARCHITECTURE.md`、`INDEX.md`、`REQUIREMENTS.md`、`product-requirements.md`、`svm.md`、`technical-architecture.md`、`project_workspace/log.md`
- 原因: 用户只要手搓 KPCA；测试集展示「第一结果」「第二结果」两种准确率（第 1 / 第 2 近训练样本身份与真值一致的比例）；基线提升相对第一结果准确率。
- 影响: `evaluate_configuration` / `_evaluate_core` 去掉 `kpca_v2_whiten` 参数；`KPCA_v2.py` 仍保留于仓库但不再被 `inference` 引用；旧 `compare_grid_cache` 中含 KPCA2.0 的行需重新生成脚本才会消失。
- 验证: `python -m compileall . -q`（于 `system` 目录）。
- 边界: 遵守 `change-boundary.md`。

## 2026-05-05（测试页：去掉每类 P/R/F1 与混淆矩阵展示）
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project-info/application.md`、`project_workspace/log.md`
- 原因: 用户要求删除页面上「精确率/召回率/F1」与「混淆矩阵」区块。
- 影响: `evaluate_configuration` 仍计算相关字段；仅 Streamlit 不再展示。移除 `matplotlib`/`pandas`/`figure_confusion_matrix` 在该页的依赖。
- 验证: `python -m compileall web_ui/pages/test_page.py -q`（于 `system` 目录）。
- 边界: 遵守 `change-boundary.md`。

## 2026-05-05（UI：CNN 归入降维方式 + 分类器锁定欧氏 NN）
- 作者: AI
- 文件: `system/web_ui/constants.py`、`cached_pipeline.py`、`top2.py`、`pages/test_page.py`、`compare_presets.py`、`compare_grid_cache.py`、`thesis_figures_spec.py`、`precompute_thesis_figures.py`、`project-info/application.md`、`project-info/cnn.md`、`project_workspace/log.md`
- 原因: 用户要求 CNN 作为降维方式；CNN 仅使用嵌入欧氏最近邻，不选 SVM；侧栏在 CNN 时分类器单选项并禁用。
- 影响: `_evaluate_core` 以 `dim_red=="CNN"` 触发 CNN 分支，返回的 `classifier_mode` 统一为「欧氏最近邻」；`prepare_pca_classifier_bundle` 对 CNN 显式拒绝；离线预计算/网格预设与论文图规格同步新口径。
- 验证: `python -m compileall web_ui precompute_thesis_figures.py -q`（于 `system` 目录）。
- 边界: 遵守 `change-boundary.md`。

## 2026-05-05（Web：仅保留人脸识别单页）
- 作者: AI
- 文件: `system/web_ui/app.py`、`system/web_ui/constants.py`、`system/web_ui/pages/test_page.py`、删除 `system/web_ui/pages/compare_page.py` 与 `system/web_ui/pages/application_page.py`、`project-info/application.md`、`ARCHITECTURE.md`、`project_workspace/log.md`
- 原因: 用户要求页面只保留人脸识别，去掉对比报告（评估）与应用页。
- 影响: Streamlit 不再提供顶栏三页切换；`precompute_thesis_figures.py` / `build_compare_grid_cache.py` 等离线脚本仍保留；`application_store` 与 history JSON 未删，仅无 UI 入口。
- 验证: `python -m compileall web_ui -q`（于 `system` 目录）。
- 边界: 遵守 `change-boundary.md`（未改 `data/`、`Lin_try/`）。

## 2026-05-05（PCA/KPCA：全文科 1/n 对齐 + 文档）
- 作者: AI
- 文件: `system/PCA.py`、`system/KPCA.py`、`project-info/pca.md`、`project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户要求凡教材中应有的 \(1/n\) 均在实现与模块文档中显式对齐，不仅限于 PCA 的 Gram 一处。
- 改动: `PCA.py` 均值写为 `sum/n`；`KPCA.py` 对 \(\frac{1}{n}\tilde{K}\) 做 `eigh`，`alphas` 多除以 \(\sqrt{n}\) 以保持 `alphas^T @ \tilde{K}` 投影与改前一致；`eigenvalues_` 为 \(\frac{1}{n}\tilde{K}\) 的特征值（能量累积比仍为比值，不变）。
- 验证: `python -m py_compile PCA.py KPCA.py`（于 `system` 目录）。
- 边界: 遵守 `change-boundary.md`（`system/**`、`project-info/**`、`log.md`）。

## 2026-05-03（论文图：说明缺失原因 + 图12 五组 + 预计算容错）
- 作者: AI
- 文件: `system/web_ui/pages/compare_page.py`、`system/web_ui/thesis_figures_build.py`、`system/precompute_thesis_figures.py`、`system/web_ui/thesis_figures_spec.py`、`project_workspace/log.md`
- 原因: 用户反馈对比页 12 张均「缺少」——实为未成功生成 `cache/thesis_figures/*.png`；按需求将图12 改为 PCA+ED / PCA+SVM / KPCA-RBF+SVM / CNN训练 / CNN推理 五组双柱；对比页改为展示绝对路径与 PowerShell 可复制命令；预计算脚本增加失败 traceback 与输出目录打印。
- 验证: `python -m py_compile precompute_thesis_figures.py`、`python -m compileall web_ui/pages/compare_page.py`。

## 2026-05-03（毕业论文 12 张对比图：预计算 + 对比页零延迟）
- 作者: AI
- 文件: `system/web_ui/constants.py`、`system/web_ui/thesis_figures_spec.py`、`system/web_ui/thesis_figures_build.py`、`system/precompute_thesis_figures.py`、`system/web_ui/pages/compare_page.py`、`project_workspace/log.md`
- 原因: 用户要求对比报告固定 12 张论文图表规格，输出至 `cache/thesis_figures/`，由 `precompute_thesis_figures.py` 预计算；网页仅读 PNG/`thesis_manifest.json`，不做评测。
- 影响: 对比页不再使用 `compare_grid_cache.json` 与折线 PNG；遵守边界（未改 `data/`）。
- 验证: `python -m compileall web_ui`、`python -m py_compile precompute_thesis_figures.py`（于 `system` 目录）；完整预计算需在本地数据就绪后执行 `python precompute_thesis_figures.py`。

## 2026-05-03（对比页：全部子集 PNG 批量预生成入口）
- 作者: AI
- 文件: `system/web_ui/pages/compare_page.py`、`project_workspace/log.md`
- 原因: 用户希望在选定模型组合、纵轴指标、数据集时快速展示已保存的对比图；需覆盖 11 模型全部非空子集 ×7 指标 × 缓存内数据集。
- 改动: 侧栏新增 expander「静态图批量预生成」，调用既有 `precompute_all_label_subsets`（与 `build_compare_grid_cache.py --precompute-all-pngs` 等价）；展示图前提示是否命中预生成 PNG；更新页内说明与生成缓存成功文案。
- 影响: 遵守 `change-boundary.md`（仅改 `system/**` 与 `project_workspace/log.md`）。
- 验证: `python -m compileall web_ui/pages/compare_page.py`（于 `system` 目录）。

## 2026-05-03（对比预设补全 KPCA 三核与 CNN）
- 作者: AI
- 文件: `web_ui/compare_presets.py`、`build_compare_grid_cache.py`、`pages/compare_page.py`、`project-info/application.md`、`history/compare_grid_cache.json`、`project_workspace/log.md`
- 原因: 用户指出对比模型漏了 KPCA 的 poly/sigmoid 两核及 CNN；快速模式此前排除 CNN。
- 改动: 手搓 KPCA 六种（三核×NN/SVM）；补充 `KPCA2.0+SVM`；CNN 条目改名为 `CNN(PyTorch)+嵌入欧氏最近邻`；`--quick` 与页内快速生成改为含 CNN；已重跑 `--quick` 写入 121 条。
- 验证: `python build_compare_grid_cache.py --quick` 成功。

## 2026-05-03（对比缓存说明与快速模式）
- 作者: AI
- 文件: `build_compare_grid_cache.py`、`compare_grid_cache.py`、`pages/compare_page.py`、`project-info/application.md`、`history/compare_grid_cache.json`、`project_workspace/log.md`
- 原因: 说明对比页为何提示缺少 JSON；提供 `--quick` / 页内「快速生成」；避免终端中文进度乱码。
- 改动: `build_compare_grid_rows(..., include_cnn=)`；脚本 `--quick` 与 stdout UTF-8；对比页改为 info + 快速/完整双按钮；本机已生成快速缓存 60 条（仅 ORL）。
- 验证: `python build_compare_grid_cache.py --quick` 成功写出 JSON。

## 2026-05-03（对比缓存与测试页性能）
- 作者: AI
- 文件: `web_ui/compare_presets.py`、`compare_grid_cache.py`、`pages/compare_page.py`、`pages/test_page.py`、`cached_pipeline.py`、`constants.py`、`build_compare_grid_cache.py`、`project-info/application.md`、`project_workspace/log.md`
- 原因: 对比报告固定 k 网格并改用预计算 JSON；测试页选图不应触发整测试集重跑。
- 改动: 对比页侧栏仅「模型多选 + 纵轴指标」，主区四数据集 Tab；缓存缺失时可一键生成或运行 `python build_compare_grid_cache.py`；`evaluate_configuration` 返回 `x_train_raw`；测试页用 `session_state` 按配置键缓存整集评估结果。
- 验证: `python -m compileall web_ui`。

## 2026-05-03（界面）
- 作者: AI
- 文件: `system/web_ui/ui_style.py`、`app.py`、`pages/test_page.py`、`pages/compare_page.py`、`pages/application_page.py`、`project_workspace/log.md`
- 原因: 用户反馈字号与图表偏大，热力图/表格占地过多；Matplotlib 中文标签乱码。
- 改动: 新增紧凑主题 CSS；启动时配置中文字体（微软雅黑/黑体等）与负号；混淆矩阵与对比曲线缩小 figsize、tight_layout；dataframe 限高；人脸预览宽 200px；全量日志文本区高度降低。
- 验证: `python -m compileall web_ui`。

## 2026-05-03
- 作者: AI
- 文件: `system/web_ui/**`、`system/web_app.py`、`requirements.txt`、`ARCHITECTURE.md`、`REQUIREMENTS.md`、`project-info/application.md`、`project-info/inference.md`、`project-info/technical-architecture.md`、`project_workspace/log.md`
- 原因: 用户要求模块化实现 Streamlit 三页（测试/对比报告/应用）、补齐评估与文档，避免单文件堆砌。
- 改动: 新增 `web_ui`：`cached_pipeline`（评估与基线缓存）、`dataset_k`、`metrics_eval`、`top2`、`pages/*`、`application_store`；`web_app.py` 改为入口；测试页侧栏含 β/k 提示、Macro-P/R/F1、混淆矩阵、耗时与提升幅度；对比页 k 网格与分面/叠线；应用页 JSON 建档；`requirements.txt` 增加 pandas、matplotlib；同步架构与模块文档。
- 影响: 启动方式不变（`start.py --mode frontend`）；新增 `history/application_systems.json` 与 `application_uploads/` 于首次使用时创建。
- 验证: `python -m compileall web_ui web_app.py`；`python -c "from web_ui.app import main"`（system 目录）。

## 2026-04-19
- 作者: AI
- 文件: `project-info/product-requirements.md`、`project_workspace/log.md`
- 原因: 用户确认补充对比报告中「多数据集」展示规则：在保留分面默认的前提下，明确可选「同图叠线」及图例、脚注与禁用情形。
- 改动: PRD §9.7 扩充模式 A（默认分面）与模式 B（同图叠线）的界面与文案要求；§5 对比报告要点一句同步。
- 影响: 实现对比页图表控件时有可验收的交互与提示文案。
- 验证: §9.7 单数据集 / 多数据集逻辑连贯，与 §9.4 指标命名不冲突。

## 2026-04-18
- 作者: AI
- 文件: `project-info/product-requirements.md`、`project_workspace/log.md`
- 原因: 用户已定稿评估口径（baseline、Top-2、macro P/R/F1、PCA/KPCA 命名、「应用」入库）；此后补充 k=min(round((N_total/P)×α×β),200) 与 α 表、冻结基准 k，及对比报告跨模型 k 曲线与数据集/指标筛选。
- 改动: PRD 第 9 节收录 9.1–9.7（含 k 公式与答辩对齐表、9.7 曲线与筛选）；第 5 节与用户故事同步；合并日志本条以免同日重复。
- 影响: 实现 `web_app` 对比页、`k_baseline` 与论文主表时有统一验收口径。
- 验证: `product-requirements.md` 章节 9.1–9.7 连贯；无重复小节。

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/react-patterns.mdc`
- 原因: 完成 React 规则模板，补齐前置元数据与执行条目
- 改动: 新增组件开发、类型约束、接口副作用规范
- 影响: 前端改动有统一标准可依
- 验证: 文件已创建可读，规则格式为 `.mdc` frontmatter

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/project-basics.mdc`
- 原因: 建立项目级通用规则
- 改动: 增加中文输出、Windows 环境、两条硬规则
- 影响: 所有会话默认遵守统一执行基线
- 验证: `alwaysApply: true` 已配置

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/api-guidelines.mdc`
- 原因: 约束接口调用必须结合函数白名单
- 改动: 新增 API 调用、错误处理、数据校验规则
- 影响: 降低接口调用风格不一致和漏处理错误的风险
- 验证: globs 已覆盖前后端常用文件类型

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/change-boundary-rule.mdc`
- 原因: 落地“修改前先看边界”的硬规则
- 改动: 新增边界检查顺序与禁止项约束
- 影响: 减少误改不可变更文件的风险
- 验证: `alwaysApply: true` 已配置

## 2026-03-26
- 作者: AI
- 文件: `output/函数白名单.md`
- 原因: 固化必须优先使用的函数入口
- 改动: 新增白名单规则与示例表格
- 影响: 保证核心流程统一调用路径
- 验证: 文档模板可直接扩展

## 2026-03-26
- 作者: AI
- 文件: `output/修改边界.md`
- 原因: 标记可改/不可改范围
- 改动: 新增边界规则、路径表、边界确认格式
- 影响: 改动前可明确权限范围与风险
- 验证: 文档包含可直接填写的模板

## 2026-03-26
- 作者: AI
- 文件: `output/版本说明.md`
- 原因: 支持“存一个档”与回退管理
- 改动: 新增正式版/测试版建议、存档规则、版本模板
- 影响: 版本流转与回退流程可执行
- 验证: 文档含记录表示例与口令模板

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/README`
- 原因: 同步更新为当前实际结构
- 改动: 改写规则目录与 output 目录说明，并补充执行说明
- 影响: 后续维护更容易定位规则和文档职责
- 验证: 与当前已创建文件一致

## 2026-03-26
- 作者: AI
- 文件: `output/开发总纲.md`
- 原因: 建立七段式开发大纲统一入口
- 改动: 新增 7 部分导航、强制规则与维护建议
- 影响: 项目治理结构更清晰，便于后续扩展
- 验证: 文档可直接导航到对应模块文档

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/project-rules/*.mdc`
- 原因: 按计划将项目规则迁移到 `project-rules` 子目录
- 改动: 迁移 `project-basics`、`change-boundary-rule`、`react-patterns`、`api-guidelines`
- 影响: Rules 结构从平铺变为按职责分层
- 验证: 根目录旧 `.mdc` 已移除，新目录文件可读

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/use-rules/workflow-prompts.mdc`
- 原因: 新增 Use Rules 层，固定开发交互流程
- 改动: 增加需求澄清、实施说明、收尾说明和质量底线
- 影响: AI 协作执行过程更稳定、可复用
- 验证: `alwaysApply: true` 已配置

## 2026-03-26
- 作者: AI
- 文件: `output/项目开发文档.md`、`output/功能开发文档.md`、`output/开发过程提示词.md`、`output/工具分享.md`、`output/开发习惯.md`
- 原因: 补齐七段式中的项目文档、功能文档、提示词、工具与习惯模板
- 改动: 新增模板结构与示例条目
- 影响: 新增功能或迭代时有统一文档骨架可复用
- 验证: 5 个文档均已创建并可直接填写

## 2026-03-26
- 作者: AI
- 文件: `.cursor/rules/README`
- 原因: 与七段式改造后的目录保持一致
- 改动: 更新为 `use-rules` + `project-rules` 双层结构说明，并补齐 output 文档清单
- 影响: 规则与文档入口统一，降低维护成本
- 验证: README 描述与当前目录一致

## 2026-03-26
- 作者: AI
- 文件: `output/cursorignore.template`
- 原因: 根目录 `.cursorignore` 受当前权限策略限制无法直接创建
- 改动: 生成可直接复制的 `.cursorignore` 模板（含排除项与强包含说明）
- 影响: 你可一键复制后启用忽略策略
- 验证: 模板文件已创建，可手动落地到根目录

## 2026-03-27 01:02:39
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`log.md`
- 原因: 统一变更日志时间精度，并修正后续记录按本机当前日期时间写入
- 改动: 新增日志时间格式硬规则 `YYYY-MM-DD HH:mm:ss`；补充本条精确时间记录
- 影响: 后续日志可精确追踪到秒，时间口径统一
- 验证: 当前记录已按本机时间写入 `2026-03-27 01:02:39`

> 说明：历史记录创建时仅按日期写入（`2026-03-26`），因缺少当时秒级时间戳，保留原记录不做伪造改写。

## 2026-03-27 01:18:38
- 作者: AI
- 文件: `output/需求文档.md`、`output/功能开发文档.md`
- 原因: 执行“Output 文档逐步完善计划”前两步，补齐目标、功能与验收内容
- 改动: 将模板文档改为项目真实需求与4项核心功能（含异常处理与验证清单）
- 影响: 需求到功能映射可直接指导后续开发执行
- 验证: 文档结构完整，核心功能与验收标准已可落地

## 2026-03-27 01:18:38
- 作者: AI
- 文件: `output/函数白名单.md`、`output/修改边界.md`
- 原因: 执行计划第三步，替换模板为项目约束基线
- 改动: 白名单改为 PCA 项目基线函数；边界表替换为当前真实目录与禁止项
- 影响: 后续开发有明确“必须函数”与“可改/不可改”约束
- 验证: 模板项已移除，文档可直接执行

## 2026-03-27 01:18:38
- 作者: AI
- 文件: `output/开发过程提示词.md`、`output/开发习惯.md`
- 原因: 执行计划第四步，固定个人协作提示词与检查清单
- 改动: 新增3条常用提示词和改动前后 checklist
- 影响: 你后续与 AI 协作更稳定，减少漏项与误改
- 验证: 提示词和检查项已明确可直接复制使用

## 2026-03-27 01:18:38
- 作者: AI
- 文件: `output/版本说明.md`、`output/工具分享.md`
- 原因: 执行计划第五步，补齐版本与工具规范并定义存档触发条件
- 改动: 新增“何时存档”强制条件、精确时间格式、推荐工具组合
- 影响: 版本节点可预测、可回退，工具使用策略更统一
- 验证: 存档条件与版本记录模板已可直接使用

## 2026-03-27 02:05:35
- 作者: AI
- 文件: `output/开发总纲.md`
- 原因: 落地“毕业论文协作与存档执行计划”的目录边界与协作模式
- 改动: 新增默认协作模式、`Lin_try` 禁改与 `system` 可改规则，并写入固定协作流程
- 影响: 后续迭代统一为“讨论确认后执行”，避免误改目录
- 验证: 总纲已包含边界与流程条目

## 2026-03-27 02:05:35
- 作者: AI
- 文件: `output/版本说明.md`
- 原因: 固定存档集合、命名规范与不覆盖策略
- 改动: 新增存档命名格式、`system + output` 存档范围、条件纳入文件清单
- 影响: 存档动作更可预测，回退目标更清晰
- 验证: 版本文档已包含固定范围与命名规则

## 2026-03-27 02:05:35
- 作者: AI
- 文件: `output/项目开发文档.md`、`output/开发习惯.md`
- 原因: 明确文档职责边界并建立标准迭代节奏
- 改动: 增加 `log.md` 与 `版本说明.md` 职责边界，补充“讨论-确认-执行-记录-存档/回档”流程与检查项
- 影响: 每次协作有统一执行路径，减少沟通歧义
- 验证: 两份文档均新增固定流程段落

## 2026-03-27 02:10:59
- 作者: AI
- 文件: `output/修改边界.md`、`output/开发总纲.md`、`.cursor/rules/project-rules/project-basics.mdc`、`.cursor/rules/project-rules/change-boundary-rule.mdc`
- 原因: 按用户补充规则收紧目录边界与代码引用说明要求
- 改动: 新增“仅在 `PCA_facial recognition_system/` 下执行改动”；`data/` 禁改且需同意后复制到 `system/` 使用；`Lin_try/` 仅可读参考且引用必须说明来源/原因/功能
- 影响: 开发边界与协作透明度进一步提升，避免误改数据与试验代码
- 验证: 相关规则与边界文档均已同步新增约束条目

## 2026-03-27 02:26:20
- 作者: AI
- 文件: `project_workspace/`（目录重命名）
- 原因: 按用户确认，将原子目录名改为更直观的工作区命名
- 改动: `Research and System Implementation of Facial Recognition Method Based on PCA` 重命名为 `project_workspace`
- 影响: 项目结构语义更清晰，便于区分主目录、试验区与工作区
- 验证: 新目录 `D:\\VSCode\\hello world\\PCA_facial recognition_system\\project_workspace` 已存在且可访问

## 2026-03-27 03:02:03
- 作者: AI
- 文件: `system/data_io.py`、`system/preprocess.py`、`system/train_pca.py`、`system/inference.py`、`system/main.py`
- 原因: 落地“PCA 人脸识别 V1 方案（讨论确认版）”，完成最小可运行主流程
- 改动: 新增数据读取（含 s1/s2 索引访问）、V1 预处理、PCA 训练、最近邻推理、主流程串联与结果统计
- 影响: 已具备 ORL 数据集上的端到端识别能力，可作为论文 V1 基线
- 验证: 运行 `python system/main.py` 成功，结果 `total=80 correct=76 accuracy=0.9500`

## 2026-03-27 03:02:03
- 作者: AI
- 文件: `output/项目开发文档.md`、`output/功能开发文档.md`
- 原因: 同步确认 V1 模块结构、PCA 参数与可交付标准
- 改动: 增加 system 模块职责表、`k=40`、欧氏距离、输出格式（身份+距离）以及 V1 验收口径
- 影响: 讨论结论与实际实现保持一致，后续迭代有明确基线
- 验证: 文档已包含与当前代码一致的参数和目标

## 2026-03-27 03:23:59
- 作者: AI
- 文件: `system/data_io.py`、`system/data_preview.py`、`system/main.py`
- 原因: 按用户测试习惯增强 system 数据访问方式，支持“按人+按第几张”直观调用
- 改动: 新增 `build_data_by_person()` 与 1-based 的 `get_face_image()`；新增 `data_preview.py` 供无前端阶段可视化测试；`main.py` 切换为同样的数据访问风格
- 影响: system 与 Lin_try 的调用思路一致，便于理解、验证与后续提需求
- 验证: 运行 `python system/main.py` 成功，仍输出 `accuracy=0.9500`

## 2026-03-27 08:36:45
- 作者: AI
- 文件: `system/data_io.py`、`system/data_preview.py`
- 原因: 按用户需要，增加「样本 + 文件名 + 路径」便于调试；并修正 ORL 文件名按数字顺序排序（避免 1,10,2 字典序问题）
- 改动: 新增 `FaceSample` 与 `get_face_sample()`、`list_subject_image_paths()` 数字序排序；`data_preview.py` 改为打印 `file_name`/`file_path` 与预览
- 影响: 「第N张」与磁盘文件 `N.pgm` 一致，便于对照
- 验证: `get_face_sample(..., "s2", 3)` 对应 `3.pgm`；`python system/main.py` 仍可运行（划分顺序随数字序修正，准确率数值可能略有变化，属预期）

## 2026-03-27 09:10:33
- 作者: AI
- 文件: `system/data_io.py`、`system/main.py`、`system/data_preview.py`、`project_workspace/.cursor/plans/`
- 原因: 按用户要求，明确 ORL 为测试数据命名，并将 plan 同步到项目目录便于长期查看
- 改动: 新增 ORL 前缀函数名 `build_orl_data_by_person()` / `get_orl_face_image()`（保留兼容别名）；更新 `main.py` 与 `data_preview.py` 使用 ORL 语义变量；复制全局 `.plan.md` 到 `project_workspace/.cursor/plans/`
- 影响: 训练测试数据语义更清晰，计划文件随项目一起管理
- 验证: `project_workspace/.cursor/plans/` 已存在并包含计划文件

## 2026-03-27 09:28:38
- 作者: AI
- 文件: `.env`、`.env.example`、`system/config.py`、`system/check_api_config.py`、`project_workspace/log.md`
- 原因: 按“双 API 配置与校验计划”接入 Kimi Code 与智谱 AI 的密钥管理与自检能力
- 改动: 新增项目级 `.env`（真实值）与 `.env.example`（脱敏模板）；新增 `config.py` 统一读取 `KIMI_API_KEY` / `ZHIPU_API_KEY`（含轻量 `.env` 加载）；新增 `check_api_config.py` 输出掩码检测结果；并将两项 key 写入 Windows 用户环境变量
- 影响: 项目可通过 `.env` 或用户环境变量稳定读取 API Key，后续调用前可先执行自检降低配置错误风险
- 验证: 运行 `python system/check_api_config.py` 输出两项 `[OK]` 且检测通过；用户环境变量读取结果为 `KIMI_API_KEY=sk-kim...F0ln`、`ZHIPU_API_KEY=b82482...7bsK`

## 2026-04-01 规则索引与 README 归位
- 作者: AI
- 文件: `project_workspace/output/索引文档.md`、`Research and System Implementation of Facial Recognition Method Based on PCA/.cursor/rules/README.md`、`project_workspace/log.md`
- 原因: 用户希望索引中的 rules 区格式统一，且将规则总览 README 放入 `.cursor/rules/` 便于检索
- 改动: 在索引新增“开发规则（`.cursor/rules/`）”小节并统一为路径+职责格式；将 `.../.cursor/rules/README` 移动为 `.../.cursor/rules/README.md`；索引同步引用新路径
- 影响: 开发者可从索引直接定位规则入口，README 命名规范与 Markdown 预览更一致
- 验证: 已确认索引仅引用 `README.md`，旧 `README` 文件已移除

## 2026-04-01 用户手动调整规则文档
- 作者: 用户（记录由 AI 补写）
- 文件: `project_workspace/.cursor/rules/README`、`project_workspace/output/索引文档.md`、`project_workspace/log.md`
- 原因: 用户按自己的想法微调规则说明与索引呈现，增强本项目规则优先级表达与检索可读性
- 改动: 在 `project_workspace/.cursor/rules/README` 的“执行说明”补充优先级条款（项目规则优先于全局/用户级规则；项目内以 `project-rules` 的 `alwaysApply: true` 与 `output/修改边界.md` 为准）；索引中保留“开发规则（`.cursor/rules/`）”入口用于定位规则文件
- 影响: 团队在冲突场景下能更快判断规则生效顺序，减少执行歧义
- 验证: 规则 README 与索引均可正常读取，关键路径可直接定位

## 2026-04-01 项目开发文档改为目录结构
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/output/项目开发文档/开发文档.md`、删除 `project_workspace/output/项目开发文档.md`；`project_workspace/output/索引文档.md`、`project_workspace/output/开发总纲.md`、`project_workspace/output/版本说明.md`、`project_workspace/output/文档目录草图.md`、`project_workspace/.cursor/rules/README`、`project_workspace/log.md`
- 原因: 用户希望将单文件 `项目开发文档.md` 升级为文件夹，拆分「思路文档」与「开发文档」便于查阅
- 改动: 新建 `output/项目开发文档/` 并拆分原内容为两份文档；删除旧单文件；同步更新索引、总纲、版本说明、文档目录草图及 rules README 中的引用路径
- 影响: 项目文档导航由“单文件”变为“目录+子文档”，后续扩展更清晰；旧路径 `output/项目开发文档.md` 不再可用
- 验证: 在 `project_workspace` 范围检索，已无活动文档引用旧路径（仅历史日志保留）

## 2026-04-01 六种组合补同步到思路文档
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/log.md`
- 原因: 用户反馈“PCA/KPCA × 欧几里得/SVM/神经网络”六种组合未同步到思路文档
- 改动: 在思路文档新增“实验路线（六种组合）”表，并调整后续章节编号顺序
- 影响: 方案层文档与 `文档目录草图.md` 的组合定义保持一致，后续讨论与实现映射更直接
- 验证: 思路文档中已可见 1-6 组合表（PCA/KPCA × 三类分类/匹配）

## 2026-04-01 固化「新内容及时同步」开发习惯
- 作者: AI
- 文件: `project_workspace/output/开发习惯.md`、`project_workspace/log.md`
- 原因: 用户要求不仅本次补同步，以后对话中新提出的内容也要及时写入文档，避免后期遗忘
- 改动: 在 `开发习惯.md` 增加「新内容同步」映射表与最小检查；在「每次改动后」与「改动后检查清单」中补充文档同步项
- 影响: 后续需求/路线/架构/索引类约定有明确落点与收尾自检项
- 验证: `开发习惯.md` 已包含同步表与清单勾选项

## 2026-04-01 工具分享改版与六种实验理论框架
- 作者: AI
- 文件: `project_workspace/output/工具分享.md`、`project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/log.md`
- 原因: 用户希望「工具分享」侧重 GitHub/MCP/教程-代码-知识类资源；补充 GitHub 仓库 `styluck/mech_learn`；在确认理论后再开发，需先梳理六种组合的理论要点
- 改动: 重写 `工具分享.md` 结构（GitHub 表、MCP、PocketFlow 范式、本地简表）；在 `思路文档.md` 新增「六种实验理论梳理（进行中）」含组合 1–6 与全局待确认项
- 影响: 资源检索与实验理论讨论有固定落点；编码阶段前可逐项打勾确认
- 验证: 文档可打开；`mech_learn` 链接为 https://github.com/styluck/mech_learn

## 2026-04-01 思路文档：OvR/OvO 与 k 释义及训练/推理理论展开
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/log.md`
- 原因: 用户询问 OvR/OvO 与 \(k\) 的含义，并希望用「训练阶段 / 推理阶段」组织六种实验的详细理论过程
- 改动: 在思路文档中新增术语简释；说明训练阶段需同时包含表示学习（PCA/KPCA）与分类器学习；分节撰写训练阶段与推理阶段理论；用表格对应六种组合
- 影响: PCA+SVM 等与基线 NN 的差异在文档层面可对照阅读，便于后续定稿与实现
- 验证: `思路文档.md` 已含 §7–§11 完整结构

## 2026-04-01 新增毕业论文公式稿（逐步推导）
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/毕业论文-公式与计算步骤.md`、`project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/output/索引文档.md`、`project_workspace/output/版本说明.md`、`project_workspace/output/开发总纲.md`、`project_workspace/log.md`
- 原因: 用户强调毕业论文需以公式逐步推导为主（先算什么、怎么算），再写程序实现；原思路文档以文字结构为主，需单独承载数学过程
- 改动: 新增 `毕业论文-公式与计算步骤.md`（含 PCA 与 `train_pca.py` 一致的 \(L=AA^\top\) 推导、投影、\(k\) 维空间最近邻、SVM 对偶与多类、MLP 损失、KPCA 概要）；思路文档顶部增加指向；索引与存档范围补充该文件
- 影响: 论文「算法原理」章节可直接以此稿为骨架；KPCA 测试样本投影细节须与所选教材公式完全对齐后再定稿
- 验证: 文件已创建且索引可定位

## 2026-04-01 毕业论文公式稿改为人话版叙述
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/毕业论文-公式与计算步骤.md`、`project_workspace/log.md`
- 原因: 用户反馈原稿符号与 LaTeX 过密，像「机器语言」，希望以人类可读叙述为主、公式为辅
- 改动: 全文重写为「先白话步骤、再配简短式子」；符号表改为中文为主；压缩 ℝ、粗体向量链；KPCA 强调与引用教材对齐
- 影响: 论文「算法原理」可先按人话理解，再向学校模板摘公式
- 验证: 单文件通读无未闭合结构

## 2026-04-01 毕业论文改为五章模板并重命名为「毕业论文-实验」
- 作者: AI
- 文件: 新增 `project_workspace/output/项目开发文档/毕业论文-实验.md`、删除 `project_workspace/output/项目开发文档/毕业论文-公式与计算步骤.md`；`project_workspace/output/项目开发文档/思路文档.md`、`project_workspace/output/索引文档.md`、`project_workspace/output/开发总纲.md`、`project_workspace/output/版本说明.md`、`project_workspace/output/文档目录草图.md`、`project_workspace/log.md`
- 原因: 用户希望按「第一章线代—第二章 PCA—第三章 KPCA—第四章系统—第五章数据集」组织论文实验文档，并合并原公式稿内容
- 改动: 按模板撰写五章骨架（含 2.2.1 n>d、2.2.2 n<d、2.3 三种推理、KPCA 三节、第四章 框架/变量表/技术栈、第五章 ORL）；Lin_try 中 Tutorial 中英文资料作参考文献占位；对「测试样本加入训练」增加学术规范提醒；附录六种组合速查
- 影响: 论文主文档文件名统一为 `毕业论文-实验.md`；旧文件名不再使用
- 验证: 全仓库引用已替换为 `毕业论文-实验.md`（历史 log 条目保留旧名）

## 2026-04-02 毕业论文-实验：按老师 SVM 示例扩写 §2.3.2
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/毕业论文-实验.md`、`project_workspace/log.md`
- 原因: 用户希望根据 styluck/mech_learn 中 `chp3_svm_demo.py`、`chp3_svm_iris_ans.py` 撰写 SVM 部分
- 改动: 在 §2.3.2 增加课程代码链接与步骤说明（线性 SVC、fit、decision_function、levels=[-1,0,1]、支持向量）；补充与 PCA+ORL 多类的对应及 OvR/OvO；§3.2.2 与 §4.3 技术栈中增加交叉引用
- 影响: 论文「SVM 方法」可与课堂代码一一对应，再衔接到本课题特征空间
- 验证: Markdown 内链接可打开至 GitHub 指定文件

## 2026-04-02 毕业论文-实验 §2.3.2 收紧为仅课程代码复述
- 作者: AI
- 文件: `project_workspace/output/项目开发文档/毕业论文-实验.md`、`project_workspace/log.md`
- 原因: 用户希望 SVM 部分只按老师给定两段代码写，不扩展课本外内容，便于答辩与写作
- 改动: 删除 OvR/OvO、额外公式与学术规范长段；改为按 `chp3_svm_demo.py`、`chp3_svm_iris_ans.py` 逐步罗列；PCA 与人脸仅保留一句衔接；§3.2.2、§4.3 相应缩短
- 验证: §2.3.2 内容与公开仓库脚本步骤一致

## 2026-04-02 PCA 模块重命名、新增 SVM 与 Streamlit 三选项
- 作者: AI
- 文件: `system/PCA.py`（由原 `train_pca.py` 更名）、`system/SVM.py`、`system/inference.py`、`system/main.py`、`system/web_app.py`；删除 `system/train_pca.py`；`project_workspace/output/索引文档.md`、`project_workspace/output/项目开发文档/开发文档.md`、`project_workspace/output/项目架构文档.md`、`project_workspace/output/项目开发文档/毕业论文-实验.md`、`project_workspace/log.md`
- 原因: 统一以 `PCA.py` 作为 PCA 入口；在 PCA 特征上增加线性 SVM 分类；前端提供「降维方式 / 分类方式 / 数据库」选项（当前各仅一项可选：PCA、欧氏最近邻或 SVM、ORL），并保持 ORL 每人 1–8 训练、9–10 测试的固定划分
- 改动: `extract_pca_features` 与 `PcaModel` 迁入 `PCA.py`；`SVM.py` 提供 `fit_linear_svm`、`decision_scores_one_sample`（`SVC(kernel='linear', decision_function_shape='ovr')`）；`inference` 增加 `best_train_index_for_label`；`web_app` 缓存键含分类方式，指标与单张预测在 NN/SVM 间分支；历史记录兼容旧字段 `top1_distance`/`top2_distance`
- 影响: 所有原 `train_pca` 引用改为 `PCA`；文档中文件名与模块说明已同步
- 验证: `python -m py_compile` 通过；`import web_app` 成功

## 2026-04-02 新增 CNN.py（nndl chap5 卷积网）
- 作者: AI
- 文件: `system/CNN.py`、`requirements.txt`、`project_workspace/output/索引文档.md`、`project_workspace/log.md`
- 原因: 用户根据 [nndl/exercise chap5_CNN](https://github.com/nndl/exercise/tree/master/chap5_CNN) 资料要求实现卷积神经网络相关代码
- 改动: 按 `CNN_pytorch.ipynb` 补全 Conv2d（7×7/5×5、padding 保持空间尺寸）、两层 MaxPool、`view` 展平、1024 隐层与 Dropout；`forward` 输出 logits 以配合 `CrossEntropyLoss`；提供 ORL 固定划分训练辅助 `train_orl_cnn` / `predict_orl_class` 与 MNIST 演示 `train_mnist_demo`；根目录 `requirements.txt` 列出 `torch`/`torchvision`
- 影响: 网页端尚未接入 CNN，需安装 PyTorch 后方可 `import CNN` 与训练
- 验证: `python -m py_compile CNN.py` 通过（本机未装 torch 时无法运行前向冒烟）

## 2026-04-02 Streamlit「分类方式」增加 CNN
- 作者: AI
- 文件: `system/web_app.py`、`system/CNN.py`、`project_workspace/log.md`
- 原因: 用户需要在网页分类方式中选择 CNN，与欧氏最近邻、SVM 并列
- 改动: `CLASSIFIER_OPTIONS` 增加 `CNN`；`_prepare_cnn_bundle` 缓存 ORL 上训练的 `NndlStyleCNN`；`CNN.py` 增加 `orl_cnn_top2_probs`、`best_train_index_for_label_cnn`、`_gray_to_model_input`；固定划分准确率与单张检测在 CNN 分支走 softmax Top-2 与像素 MSE 选训练展示图；未装 torch 时给出 `pip install` 提示并 `st.stop()`
- 影响: 选 CNN 时「降维方式」仍显示 PCA 但不参与 CNN 流程（caption 已说明）；首次选 CNN 会训练若干 epoch，耗时较 PCA+NN/SVM 更长
- 验证: `python -m py_compile web_app.py CNN.py` 通过

## 2026-04-02 CNN 与 PCA 叙事对齐：特征空间最近邻
- 作者: AI
- 文件: `system/CNN.py`、`system/web_app.py`、`project_workspace/log.md`
- 原因: 用户强调 PCA/特征脸的意义是紧凑特征空间中的比对而非像素域逐张对照；CNN 分支应体现「深度特征 + 特征空间距离」，与投影空间最近邻同一逻辑
- 改动: `NndlStyleCNN` 增加 `forward_embeddings`；训练后缓存 `train_embeddings`；测试集与界面 Top-2 均改为特征欧氏距离最近邻（同 PCA+欧氏最近邻结构）；`predict_orl_embedding_nn_label`；全连接 softmax 仅保留为 `predict_orl_class_softmax` 供对照；模块与页面 caption 补充与大规模「类原型」扩展说明
- 影响: CNN 指标与历史记录中 metric 回到「距离」语义（特征空间）；首次加载仍须训练若干 epoch
- 验证: `python -m py_compile CNN.py web_app.py` 通过

## 2026-04-02 新增 KPCA.py 并接入 Streamlit「降维方式」
- 作者: AI
- 文件: `system/KPCA.py`、`system/inference.py`（`project_face`、`match_face_identity(dim_red)`）、`system/SVM.py`、`system/web_app.py`、`project_workspace/output/索引文档.md`、`project_workspace/log.md`
- 原因: 用户依据《Tutorial on PCA and approximate PCA and approximate kernel PCA》中 KPCA 流程实现程序并挂到网站
- 改动: `extract_kpca_features` / `KpcaModel` / `project_kpca`；文档字符串写明 Gram 矩阵、HKH 中心化、特征分解与投影步骤（实现与 sklearn KernelPCA 一致）；`DIM_RED_OPTIONS` 增加 `KPCA`；固定划分与单张检测在 PCA/KPCA 下共用欧氏最近邻与 SVM，经 `dim_red` 分支投影
- 影响: `main.py` 全量流水线仍为 PCA+最近邻（默认 `dim_red=PCA`）；网页可选 KPCA（RBF，`gamma` 默认 1/特征维数）
- 验证: `python -m py_compile KPCA.py inference.py SVM.py web_app.py main.py` 通过

## 2026-04-02 多数据集：Yale / Yale B / AR 接入 unified_face_data 与网页
- 作者: AI
- 文件: `system/test_datasets/unified_face_data.py`、`system/web_app.py`、`system/CNN.py`、`project_workspace/output/索引文档.md`、`project_workspace/log.md`
- 原因: 用户使用 `data/` 下耶鲁人脸库、耶鲁 B、AR Face Database，需在 `test_datasets` 统一处理并可在 Streamlit 选择
- 改动: 自动发现 `data/**/yale-face-database`、`data/**/cropped`（yaleB*）、`AR Face Database/.../ar_database_stacked_128x128.npz`（65×51）；Yale A 用 PIL 读 GIF/无扩展名；Yale B 每人最多 48 张再 8/其余划分；AR 按 65 人×51 张；`train_orl_cnn(dataset=...)`；网页「数据库」四选一，测试身份与编号随库变化
- 影响: `main.py` 全量日志仍为 ORL；`kpca_svm_k_sweep.py` 仍针对 ORL
- 验证: `import web_app`；`build_fixed_split` 四库可跑通

## 2026-04-02 KPCA+SVM 扫参 k 与网页可调 k
- 作者: AI
- 文件: `system/kpca_svm_k_sweep.py`、`system/web_app.py`、`project_workspace/log.md`
- 原因: 用户反馈 KPCA+SVM 准确率低，询问 k 是否可调、能否扫参找到 >95% 的 k
- 结果（ORL 固定划分、RBF 默认 gamma、线性 SVM、k 步长 5）：**最高约 87.5%**，出现在 **k≈46～60**（如 k=50、55、60）；**无 k 使准确率 ≥95%**
- 改动: 网页增加「特征维数 k」滑条（1～319）；KPCA 默认 k=50、PCA 默认 k=40；缓存键含 `k_components`；扫参脚本写入仓库便于复现
- 验证: `python kpca_svm_k_sweep.py` 已跑通；`web_app.py` 可编译

## 2026-04-06 01:33:38
- 作者: AI
- 文件: `requirements.txt`、`.env.example`、`system/README`、`system/config.py`、`system/start.py`、`system/check_api_config.py`、`system/inference.py`、`project_workspace/output/索引文档.md`、`project_workspace/output/需求文档.md`、`project_workspace/output/开发总纲.md`、`project_workspace/output/开发习惯.md`、`project_workspace/output/修改边界.md`、`project_workspace/output/函数白名单.md`、`project_workspace/output/cursorignore.template`、`project_workspace/.cursor/rules/README`、`project_workspace/log.md`
- 原因: 按 Cursor 用户规则与用户级 Skills 路径说明统一文档与配置；本机未检出 `%USERPROFILE%\.cursor\skills\requirements-doc` 等文件时以项目内 `output/` 与 `project_workspace/.cursor/rules/` 为准。
- 改动: 补全依赖与 `.env.example` 说明；修正 `system/README` 启动命令；统一部分 `system` 下脚本换行；`inference.py` import 顺序；多份 `output` 文档路径、协作与 Skills 优先级、白名单与边界表；`cursorignore.template` 强包含路径。
- 影响: 文档与当前代码入口一致；算法与业务逻辑未改。
- 验证: `python -m py_compile` 已通过（`system` 下 `main.py`、`inference.py`、`web_app.py`、`CNN.py` 等所列模块）。

## 2026-04-06 01:58:26
- 作者: AI
- 文件: 删除 `project_workspace/output/` 整目录；新增根目录 `ARCHITECTURE.md`、`INDEX.md`、`REQUIREMENTS.md`；新增 `project-info/` 下模块设计文档与 `change-boundary.md`、`cursorignore.template`；更新 `project_workspace/.cursor/rules/README`、`project-rules/project-basics.mdc`、`project-rules/change-boundary-rule.mdc`、`use-rules/workflow-prompts.mdc`、`project-rules/api-guidelines.mdc`、`system/README`
- 原因: 按用户要求以「根目录三文件简洁 + project-info 单模块文档」重建文档体系，便于 AI 先索引后改代码；移除旧 `output` 树。
- 影响: 历史 `log.md` 中仍会出现已删除路径，属审计保留；现行约定以 `INDEX.md` 与 `project-info/` 为准。
- 验证: `project_workspace/output` 已不存在；规则文件内已无指向 `output/` 的生效路径。

## 2026-04-06 02:35:43
- 作者: AI
- 文件: `.gitignore`、Git 仓库首次提交 `dc4a22f`
- 原因: 用户希望用 Git 存档；排除 `.env`、`data/`、`Lin_try/`（试验区体积极大）；首次提交作者信息使用一次性 `-c user.name/email`，请用户在本机执行 `git config user.name` / `user.email` 后可用 `git commit --amend --reset-author` 更正作者。
- 影响: 远程推送前需配置身份与（可选）GitHub/Gitee 远程仓库。
- 验证: `git log -1 --oneline` 可见初始提交。

## 2026-04-16 17:28:20
- 作者: AI
- 文件: `system/KPCA.py`、`project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户要求以手搓 KPCA 作为主实现，同时保留项目既有导入接口命名并去除教学命名后缀，恢复前端可运行性与代码可讲解性。
- 改动: `KPCA.py` 重写为分步手工实现（核矩阵、中心化、特征分解、训练/推理投影），并统一导出 `KpcaModel` / `extract_kpca_features_full` / `extract_kpca_features` / `kpca_select_components` / `project_kpca`；同步更新 `project-info/kpca.md` 的实现与依赖描述。
- 影响: `inference.py`、`web_app.py`、`SVM.py` 的旧接口导入恢复可用；KPCA 主线实现从 sklearn 路线切换为手工实现。
- 验证: 对 `KPCA.py` 与依赖模块执行导入/编译检查通过（见本次会话验证命令）。

## 2026-04-17 01:25:28
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`.cursor/rules/use-rules/workflow-prompts.mdc`、`project-info/change-boundary.md`、`ARCHITECTURE.md`、`大框架.md`、`INDEX.md`、新增 `project_workspace/README.md`、`project_workspace/log.md`
- 原因: 用户约定 Cursor 规则仅保留 `use rules/` 与 `project rules/`（位于仓库根 `.cursor/`），不再在 `project_workspace/` 下维护 `.cursor` 与 `plans`；明确 `project-info/` 为模块/实现向文档、`project_workspace/` 为需求整理与会话沉淀；用户已自行调整 Cursor User Rules，需在项目规则与索引中同步路径与职责说明。
- 改动: 更新 `project-basics.mdc` 中规则路径、`log.md` 路径、目录职责与 Plans 废弃说明；将 `workflow-prompts.mdc` 恢复为协作流程模板（含 `project_workspace/log.md` 与目录分工）；`change-boundary.md` 将规则路径改为根 `.cursor/rules/`，补充 `project_workspace/**` 与 `.cursor/rules/**` 边界行；`ARCHITECTURE.md` / `大框架.md` / `INDEX.md` 同步表述；新增 `project_workspace/README.md` 说明本目录用途。
- 影响: 历史 `log.md` 中仍可能出现已废弃路径 `project_workspace/.cursor/...`，属审计保留；现行约定以本条目及上述文件为准。本机工作区已无 `project_workspace/.cursor/` 目录，故未执行删除操作。
- 验证: 全仓库检索 `project_workspace/.cursor` 仅命中历史日志与说明性文字；已打开的规则文件路径与 `change-boundary.md` 一致。

## 2026-04-17 02:20:04
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`project_workspace/log.md`
- 原因: 用户要求仅调整 `project-rules`，且明确项目改用 Git 作为存档主流程，早期保存方式可移除。
- 改动: 在 `project-basics.mdc` 的目录约定中删除早期 plans 存档表述，改为不再使用早期本地快照/计划目录；新增“存档与版本管理”章节，明确以 Git 提交历史为唯一主流程。
- 影响: 后续协作默认不再引导使用本地手工存档目录；版本回溯以 Git 记录为准。
- 验证: `project-basics.mdc` 已包含 “存档与版本管理” 章节且未修改 `use-rules`/`user rules`。

## 2026-04-17 02:24:58
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`.cursor/rules/project-rules/change-boundary-rule.mdc`、`.cursor/rules/project-rules/api-guidelines.mdc`、`.cursor/rules/project-rules/react-patterns.mdc`、`project_workspace/log.md`
- 原因: 用户要求进一步精简 `project-rules`，保留最小可执行规则集，不修改 `user rules`。
- 改动: 将四个 `project-rules` 文件改为“最小版”表述：保留核心约束、目录职责、边界顺序、基础错误处理与前端最小约束，删除冗长说明与重复内容。
- 影响: 规则阅读与维护成本下降；执行重点更聚焦于边界检查、Git 存档主流程与最小工程规范。
- 验证: 四个 `project-rules` 文件均可读取且 frontmatter 保持有效；`use-rules` 与 `user rules` 未改动。

## 2026-04-17 02:30:12
- 作者: AI
- 文件: 新增 `project-info/product-requirements.md`、`project-info/technical-architecture.md`、`project-info/README.md`；更新 `INDEX.md`、`ARCHITECTURE.md`、`REQUIREMENTS.md`、`project_workspace/README.md`、`.cursor/rules/project-rules/project-basics.mdc`、`.cursor/rules/use-rules/workflow-prompts.mdc`、`project_workspace/log.md`
- 原因: 用户明确 `project_workspace` 用于不要求纳入 `project-info` 结构化总结时的生成资料；要求在 `project-info` 中整理产品需求文档与技术架构设计文档，并理顺文档导航。
- 改动: 撰写 PRD（背景、定位、用户故事、功能、Streamlit 概要、追溯表）与通俗技术架构（一体式、技术栈、目录、数据流、无 DB、安全）；根文档增加链接；规则与 `workflow-prompts` 同步目录分工表述。
- 影响: 正式需求与架构有单一入口；模块 md 仍为改代码对照；协作草稿继续落在 `project_workspace/`。
- 验证: 根 `INDEX.md` 可打开新增三份 `project-info` 文档；`REQUIREMENTS.md` / `ARCHITECTURE.md` 顶部链接有效。

## 2026-04-17 02:39:20
- 作者: AI
- 文件: `project-info/technical-architecture.md`、`project_workspace/log.md`
- 原因: 用户提出技术栈需要按“前端/后端/移动端/云/数据库/UI/基础设施/DevOps”更清楚标记，并确认 Git 是否属于技术栈。
- 改动: 将技术栈章节改为按类别标记的表格，补充当前项目“使用/不使用”状态，并将 Git 明确归入 DevOps / 版本管理。
- 影响: 架构文档可读性更高，非技术读者能快速判断各技术类别是否在当前项目范围内。
- 验证: `technical-architecture.md` 第 2 节已显示分类表，包含 Git 行。

## 2026-04-17 02:42:02
- 作者: AI
- 文件: `project-info/technical-architecture.md`、`project_workspace/log.md`
- 原因: 用户希望在“按类别标记”之外，再增加“按层次分层”表格，便于从两种视角理解架构。
- 改动: 在技术栈章节新增“2.2 按系统层次分层（第二张表）”，补充界面层、应用编排层、算法与业务层、数据处理层、工程与交付层对应实现。
- 影响: 同一文档可同时按“类别”与“层次”阅读，非技术读者更容易建立整体认知。
- 验证: `technical-architecture.md` 第 2 节现有两张表（按类别 + 按层次）。

## 2026-04-17 02:55:38
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`REQUIREMENTS.md`、`INDEX.md`、`project-info/product-requirements.md`、`project-info/technical-architecture.md`、`project-info/README.md`、`project-info/kpca.md`、`project-info/pca.md`、`project-info/inference.md`、`project-info/svm.md`、`project-info/cnn.md`、`project-info/preprocess.md`、`project-info/datasets.md`、`project-info/application.md`、`project_workspace/log.md`
- 原因: 用户要求需求拆分文档要详细记录实现内容，尤其 KPCA 需完整过程和数学公式；并要求项目规则补充“架构可扩展性”，支持后续在现有架构上增量扩展新需求。
- 改动: 在 `project-basics.mdc` 增加可扩展性约束；在需求/功能文档加入统一“实现步骤+公式+变量+代码映射”写作要求；重写 `kpca.md` 为详细版（变量表、8 步实现流程、关键公式、推理投影与距离判别、修改指引）。
- 影响: 文档从“索引型”升级为“可教学复盘型”，非技术读者可按步骤理解实现逻辑；后续新增需求可按扩展约束纳入现架构。
- 验证: `kpca.md` 已包含完整公式与逐步说明；相关需求/功能文档均新增实现记录要求条目。

## 2026-04-17 02:59:38
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`project_workspace/log.md`
- 原因: 用户要求在项目规则中明确数学公式的书写规范。
- 改动: 在 `project-basics.mdc` 核心约束中新增“文档中的数学公式请使用 LaTeX 语法插入与维护”。
- 影响: 后续需求/功能/架构文档中的公式表达格式统一，可读性与可维护性提升。
- 验证: `project-basics.mdc` 已出现 LaTeX 公式规范条目。

## 2026-04-17 03:02:03
- 作者: AI
- 文件: `project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户要求将所有含数学公式的文档统一为 LaTeX 语法表达。
- 改动: 将 `kpca.md` 变量说明表中残留的非 LaTeX 公式（如 `K_ij = k(x_i, x_j)`、`I - (1/n)11^T`）改为 LaTeX 内联写法。
- 影响: KPCA 文档中的公式表达风格统一，便于渲染与阅读。
- 验证: `kpca.md` 的变量表公式已改为 `\\( ... \\)` 形式。

## 2026-04-17 03:05:09
- 作者: AI
- 文件: `project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户反馈公式在当前视角可读性不佳，要求改成更直观且能看懂的写法。
- 改动: 将 `kpca.md` 中展示公式统一由 `\\[ ... \\]` 改为 `$$ ... $$`；将内联 `\\( ... \\)` 改为 `$ ... $`；在 RBF 核公式后新增“通俗读法”说明。
- 影响: 文档在常见 Markdown 预览器中更容易正确渲染，非技术读者更易理解公式含义。
- 验证: `kpca.md` 关键公式块均为 `$$` 包裹，且核函数处已出现“通俗读法”说明。

## 2026-04-17 03:07:13
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`project_workspace/log.md`
- 原因: 用户要求在项目规则里明确“这种公式写法”的名称与具体格式。
- 改动: 将公式规范条目细化为“Markdown 的 LaTeX 数学公式语法”，并明确行内使用 `$...$`、独立公式块使用 `$$...$$`。
- 影响: 后续文档编写时公式格式标准更清晰，避免不同写法混用导致渲染不一致。
- 验证: `project-basics.mdc` 中已出现 `$...$` / `$$...$$` 的明确规则描述。

## 2026-04-17 03:11:12
- 作者: AI
- 文件: `.cursor/rules/project-rules/project-basics.mdc`、`project-info/pca.md`、`project-info/datasets.md`、`project-info/preprocess.md`、`project-info/inference.md`、`project-info/svm.md`、`project-info/cnn.md`、`project-info/application.md`、`project-info/config.md`、`project_workspace/log.md`
- 原因: 用户要求将“拆散功能文档”统一按 KPCA 模板编写，并在项目规则中明确统一格式。
- 改动: 在 `project-basics.mdc` 新增“模块文档模板（按 KPCA 风格）”章节；将 PCA/数据集/预处理/投影匹配/SVM/CNN/应用/配置文档统一重写为 8 段式模板（职责、代码入口、变量、步骤、公式、依赖、修改指引、实现记录要求）。
- 影响: 模块文档结构统一，可读性与可扩展性提升；后续新增功能可按同模板直接追加，避免文档风格漂移。
- 验证: 上述 8 个 `project-info` 文档均已包含 `## 1)` 到 `## 8)` 结构，且公式采用 `$...$` / `$$...$$` 写法。

## 2026-04-19 02:37:53
- 作者: AI
- 文件: `system/web_app.py`、`project-info/application.md`、`project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户希望在网页选择「KPCA」时可切换高斯核、多项式核、Sigmoid 核，并与手搓 `KPCA.py` 一致。
- 改动: 增加 `KPCA_KERNEL_*` 常量与 `kpca_kernel` 状态；`_cached_kpca_full` 增加核参数并传入 `extract_kpca_features_full`；`_prepare_pca_classifier_bundle` / `_compute_fixed_split_metrics` 透传 `kpca_kernel`；页面在 `dim_red==KPCA` 时显示核函数下拉框；文档补充 `kpca_kernel` 与 Streamlit 说明。
- 影响: 切换核会触发 KPCA 全量拟合缓存重建；KPCA2.0/PCA/CNN 行为不变（KPCA 以外仍使用默认 `rbf` 占位参数）。
- 验证: `python -m py_compile system/web_app.py` 通过。

## 2026-04-19 02:40:46
- 作者: AI
- 文件: `project-info/kpca.md`、`project-info/application.md`、`project-info/inference.md`、`REQUIREMENTS.md`、`project-info/product-requirements.md`、`project-info/technical-architecture.md`、`ARCHITECTURE.md`、`project_workspace/log.md`
- 原因: 用户要求同步与「手搓 KPCA 三核可选 + Streamlit 选择」相关的文档说明。
- 改动: `kpca.md` 补充三核公式、`kpca_kernel` 与 `web_app` 缓存入口、`train_projections` 形状与 Step 6 与代码对齐；`application.md` 补充缓存函数名与 KPCA/KPCA2.0 差异；`inference.md` 补充 KPCA 分支说明；根目录与 PRD/架构简表同步 KPCA 核选项描述。
- 影响: 文档与当前 `system/KPCA.py`、`system/web_app.py` 行为一致，便于答辩与维护。
- 验证: 人工通读各文件交叉引用无断链；公式与 `KPCA.py` 中 Sigmoid 不使用 `degree` 一致。

## 2026-04-19 02:45:23
- 作者: AI
- 文件: `project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户希望中心化部分采用 $\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n$ 的推导脉络，并强调 $\tilde{\phi}(x_i)=\phi(x_i)-\bar{\phi}$ 与核矩阵间接实现的关系。
- 改动: `kpca.md` Step 3 重写为「特征空间去均值 → 内积展开 → 矩阵形式」；变量表与 Step 4/6 中中心化核矩阵统一记为 $\tilde{K}$（对应代码 `k_centered`）。
- 影响: 与常见教材推导一致，便于答辩口述；与 `KPCA.py` 中 `_center_kernel_train` 仍等价。
- 验证: 公式与 $\mathbf{1}_n=\frac{1}{n}\mathbf{1}\mathbf{1}^\top$ 的约定一致。

## 2026-04-19 03:52:27
- 作者: AI
- 文件: `project_workspace/PCA与KPCA对照说明.md`、`project_workspace/log.md`
- 原因: 用户希望在 `project_workspace` 增加个人阅读用对照稿，强调 PCA 与 KPCA 步骤平行、KPCA 因特征空间显式计算不可行而采用核与 $\tilde{K}$。
- 改动: 新增讲稿式 Markdown（对照表、核接手位置、与 `PCA.py`/`KPCA.py` 粗略对应、口语 30 秒、常见误解）。
- 影响: 不替代 `project-info/pca.md` / `kpca.md`；仅供自述与答辩叙事整理。
- 验证: 文件已创建可读；与仓库 `(n,d)` 行样本约定一致。

## 2026-04-19 03:54:56
- 作者: AI
- 文件: `project_workspace/PCA与KPCA对照说明.md`、`project_workspace/log.md`
- 原因: 用户希望改为「上篇详写 PCA、下篇详写 KPCA」的细过程叙述，避免表格对比体例，并写明每步动机与核方法插入点。
- 改动: 全文重写为：PCA 分 8 步（矩阵约定、均值、中心化、$L=X_c X_c^\top$ 动机、eigh、特征脸、训练投影、推理）；KPCA 分 7 步对齐叙事（核、$K$、$\tilde{K}$ 与去 $\bar{\phi}$、分解、投影、测试核向量）；收尾答辩合成句。
- 影响: 仍为 `project_workspace` 阅读稿；与 `PCA.py`/`KPCA.py` 步骤对应。
- 验证: Markdown 结构通读无断节；公式与代码变量名一致。

## 2026-04-19 04:00:28
- 作者: AI
- 文件: `project_workspace/KPCA核函数与核矩阵中心化完整推导.md`、`project_workspace/log.md`
- 原因: 用户要求毕业论文体例展开 RBF/多项式/Sigmoid 三核公式与特点，并写出从内积四项展开到 $\tilde{K}=K-K\mathbf{1}_n-\mathbf{1}_nK+\mathbf{1}_nK\mathbf{1}_n$ 的完整推导过程。
- 改动: 新增独立长文：三核与 `KPCA.py` 对齐、超参数说明、优缺点与适用场景；第二节逐步推导 ①–④ 项并化为行均值/列均值/全局均值与矩阵形式；附 $HKH$ 等价与文献提示。
- 影响: 供写作与答辩引用；不替代 `project-info/kpca.md` 模块验收职责。
- 验证: 公式与 `system/KPCA.py` 中 `_kernel`、Sigmoid 不使用 `degree` 一致。

## 2026-04-18
- 作者: AI
- 文件: `project_workspace/PCA与KPCA对照说明.md`、已删除 `project_workspace/KPCA核函数与核矩阵中心化完整推导.md`、`project_workspace/log.md`
- 原因: 用户希望将《PCA 与 KPCA 对照说明》与《KPCA 核函数与核矩阵中心化完整推导》合并为同一篇阅读稿。
- 改动: 以 `PCA与KPCA对照说明.md` 为唯一载体，追加第三篇（三核）、第四篇（$\tilde{K}$ 从内积四项到矩阵式）、第五篇（衔接与文献提示）；更新总标题、目录与开篇说明；删除独立推导文件以免双处维护。
- 影响: 查阅与引用以合并稿为准；若曾收藏旧文件名需改指向合并稿。
- 验证: 合并稿含原两篇核心内容；文末合并说明已标注来源。

## 2026-04-19
- 作者: AI
- 文件: `project_workspace/PCA与KPCA对照说明.md`、`project_workspace/log.md`
- 原因: 用户希望按 `Lin_try/毕业论文.docx` 中 PCA（§2.3）表述修订对照稿，使论文与代码记号可对齐。
- 改动: 上篇增加「A 部分」与论文一致的 Pearson/Hotelling、列样本 $\tilde{X}\in\mathbb{R}^{d\times n}$、均值/中心化、$C=\frac{1}{n-1}\tilde{X}_{\mathrm{c}}\tilde{X}_{\mathrm{c}}^{\top}$、特征分解、$W_k$ 与 $Z=W_k^{\top}\tilde{X}_{\mathrm{c}}$；增加「B 部分」论文矩阵与仓库 $X=\tilde{X}^{\top}$ 及 $C$ 等价关系；原第 1–8 步改为实现侧并承接 A/B；开篇说明指向毕业论文与 `PCA.py`。
- 影响: 答辩时可先按论文章节口述，再说明 $n\times n$ 技巧为工程实现；论文中若出现 $X^{\top}X$ 与「列样本」混排，文中已加一句自检提示。
- 验证: 与 `PCA.py` 行样本、$L=X_{\mathrm{c}}X_{\mathrm{c}}^{\top}$ 路径一致；公式与论文 §2.3.1 步骤对应。

## 2026-04-24 15:40:15
- 作者: AI
- 文件: `project-info/cnn.md`、`project_workspace/log.md`
- 原因: 用户要求将 CNN 模块文档改为“详细步骤 + 计算过程”，用于按实现过程进行阅读与复现。
- 改动: 重写 `cnn.md` 为 8 步流程，补全输入/中间/输出张量形状、卷积输出尺寸公式推导、`flat_dim` 计算、交叉熵损失公式、嵌入空间最近邻判定、参数量计算与复杂度说明，并补充代码入口与修改指引。
- 影响: `project-info/cnn.md` 与 `system/CNN.py` 的训练与识别链路映射更直接，可用于课程汇报或项目答辩讲解。
- 验证: 按 `system/CNN.py` 中 `NndlStyleCNN`、`train_orl_cnn`、`forward_embeddings`、`predict_orl_embedding_nn_label` 对照检查，公式与维度一致。

## 2026-04-24 15:56:41
- 作者: AI
- 文件: `project-info/cnn.md`、`project_workspace/log.md`
- 原因: 用户指出文档缺少 CNN 基础机制细节（Kernel、Padding、Stride、多过滤器与深度、权重共享、池化层）。
- 改动: 在 `cnn.md` 新增“CNN 核心概念”章节，逐项补充上述机制，并结合本项目 `Conv2d(1,32,7,p3,s1)` 与 `Conv2d(32,64,5,p2,s1)` 给出形状流、公式和参数解释；同步调整后续章节编号。
- 影响: 文档从“流程说明”升级为“原理 + 实现参数 + 计算过程”三位一体，更适合课程讲解与论文答辩。
- 验证: 与 `system/CNN.py` 当前网络定义逐项对照，一致。

## 2026-04-24 16:16:09
- 作者: AI
- 文件: `project-info/svm.md`、`project_workspace/log.md`
- 原因: 用户要求 SVM 文档详细记录完整流程步骤，并补齐关键数学公式，便于复现与讲解。
- 改动: 重写 `svm.md` 为完整流程版，按 Step 1-8 明确输入矩阵组织、线性 SVM 训练、单样本打分与多类决策；新增线性判别函数、软间隔优化、hinge loss、几何间隔、OvR 决策等公式，并补充变量形状、代码入口、调优建议与修改指引。
- 影响: `project-info/svm.md` 可直接对应 `system/SVM.py` 与 `system/web_app.py` 的调用链路，提升实验复现与答辩可读性。
- 验证: 对照 `system/SVM.py` 中 `fit_linear_svm`、`decision_scores_one_sample` 的输入输出形状与流程，文档描述一致。

## 2026-05-01 00:51:54
- 作者: AI
- 文件: `project_workspace/项目大框架一页式说明.md`、`project_workspace/log.md`
- 原因: 用户要求将会话中给出的项目大框架说明保存到 `project_workspace`，便于后续答辩与文档复用。
- 改动: 新增一页式说明文档，包含项目定位、Mermaid 结构图和 4 条答辩口播要点；同步追加本次日志记录。
- 影响: 可直接在 `project_workspace` 查阅并复用该说明，不影响 `system/` 代码执行。
- 验证: 文档已创建且内容完整，结构图可在支持 Mermaid 的 Markdown 预览中渲染。

## 2026-05-05 17:16:00
- 作者: AI
- 文件: `system/SVM.py`、`project_workspace/log.md`
- 原因: 用户重写了公式版线性 SVM，但尚未与现有系统接口对齐，导致网页评估链路无法直接调用。
- 改动: 在保留“公式实现（multi-class hinge loss + L2 正则）”前提下，补齐系统兼容入口 `fit_linear_svm(...)`，并实现 `decision_function(...)`、`predict(...)`、`decision_scores_one_sample(...)`；同时加入标签编码与 `PCA/KPCA` 模型投影矩阵 `(k,n)->(n,k)` 的对接逻辑。
- 影响: `web_ui/cached_pipeline.py`、扫参脚本等既有调用无需改动即可使用新的公式版 SVM。
- 验证: 1) `python -c "from SVM import fit_linear_svm, LinearSVM; print('ok')"` 导入通过；2) 用随机投影矩阵完成训练并验证 `predict` 输出形状 `(2,)`、`decision_function` 输出形状 `(2,3)`。

## 2026-05-05 17:19:30
- 作者: AI
- 文件: `system/web_ui/top2.py`、`system/web_ui/pages/test_page.py`、`project-info/svm.md`、`project_workspace/log.md`
- 原因: 用户要求 SVM 模式下 Top-2 由 `decision_scores_one_sample` 分数直接排序获得，且明确“不取绝对值”。
- 改动: `top2.py` 新增 SVM 分支：对 `decision_function` 分数按降序取 Top-2 类（不取绝对值），并将类别映射到对应标签最近训练样本；`test_page.py` 更新 Top-2 说明文案；`svm.md` 补充 Top-2 公式与“分数越大越好、正值越大越属于该类”的规则说明。
- 影响: 页面 Top-2 在 SVM 模式下不再使用欧氏距离排序，而改为按决策函数分数排序；欧氏最近邻模式保持原行为。
- 验证: 1) `ReadLints` 无新增错误；2) `python -c "from web_ui.top2 import top2_nearest_training_samples; print('top2 ok')"` 导入通过。

## 2026-05-05 19:20:30
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`system/web_ui/cached_pipeline.py`、`system/classifier_heads.py`、`project_workspace/log.md`
- 原因: 用户要求移除 `Top-2命中率` 与 `双正确率` 展示，并统一第一/第二结果准确率文案口径；同时清理本轮排查留下的调试日志代码。
- 改动: `test_page.py` 删除 Top-2命中率/双正确率及对应计数展示，改为仅显示第一结果准确率、第二结果准确率、相对基线提升；更新两项准确率帮助文案为“正确数/总测试人数”；新增说明“欧式最近邻按单张照片距离识别，SVM 按类别决策分数识别”。`cached_pipeline.py` 与 `classifier_heads.py` 删除 H1-H5 调试写日志逻辑及相关导入变量。
- 影响: 前端指标与术语和当前产品口径一致，界面更简洁；运行时不再写入 `debug-193771.log`。
- 验证: `python -m py_compile "system/web_ui/pages/test_page.py" "system/web_ui/cached_pipeline.py" "system/classifier_heads.py"` 通过。

## 2026-05-05 20:00:20
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户要求不再保留 PCA 页面的 `β` 与 `p` 交互项，避免与累计方差概念重复，并确认 PCA/KPCA 均可手动调整 `k`。
- 改动: 删除侧边栏 `调整因子 β（用于公式推荐 k）` 及相关推荐文案；删除 PCA 的“固定 k / 按累计方差比例≥p”二选一与 `p` 滑条；统一为 PCA、KPCA 均通过 `k` 滑条设置主成分维数；新增说明文案提示论文常用累计方差参考阈值 `η(k)≥0.95`。
- 影响: 前端参数更简洁，避免“β 与 p 都在讲累计方差”造成误解；当前版本不再支持通过 UI 直接按 `p` 自动选取 PCA 的 `k`。
- 验证: `python -m py_compile "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 20:24:30
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户确认应保留两种 `k` 选取方式，且 PCA 与 KPCA 都应支持“固定规则（η(k)≥0.95 的最小 k）”与“手动设置 k”。
- 改动: 在侧边栏新增统一的“主成分选取”模式切换；PCA 在固定规则模式下沿用累计方差阈值 `0.95` 自动取最小 `k`；KPCA 在固定规则模式下基于核特征值累计能量比自动取最小 `k`；两者均保留手动 `k` 滑条模式。
- 影响: 参数设置与论文描述口径一致，同时支持自动与手动两种实验方式，PCA/KPCA 体验对齐。
- 验证: `python -m py_compile "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 20:29:40
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户要求删除页面中仅针对 `PCA+欧氏 NN` 的冻结基线展示，避免“只做单一组合实验”的误导。
- 改动: 移除侧边栏“冻结基准 k（PCA+欧氏 NN）”文案；移除主指标区“相对 PCA 基线提升”卡片及其基线说明，主指标改为仅保留第一结果准确率与第二结果准确率。
- 影响: 页面展示聚焦当前所选模型组合，不再突出单一固定基线。
- 验证: `python -m py_compile "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 20:33:10
- 作者: AI
- 文件: `system/web_ui/app.py`、`project_workspace/log.md`
- 原因: 用户希望首页“欢迎使用”显示更大，并去掉副标题“基于 PCA 的人脸识别方法研究及系统实现”下方多余空白。
- 改动: 将标题与副标题由 `st.markdown + st.caption + st.divider` 改为单个自定义 HTML 区块渲染；放大主标题字号并压缩标题区上下边距，移除分割线以消除额外空白。
- 影响: 首页顶部视觉更聚焦，标题更醒目，副标题与正文衔接更紧凑。
- 验证: `python -m py_compile "system/web_ui/app.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 20:36:40
- 作者: AI
- 文件: `system/web_ui/app.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户要求将“基于 PCA 的人脸识别方法研究及系统实现”作为唯一大标题，并删除“欢迎使用”“人脸识别”及多段说明性文案，同时将“全量测试（ORL CLI 流水线）”改名为“测试结果”。
- 改动: `app.py` 改为仅显示 `SUBTITLE` 的大标题；`test_page.py` 删除顶部“人脸识别”与三段说明/提示文本、删除数据集划分说明文本，保留核心交互与指标区；将“全量测试（ORL CLI 流水线）”标题改为“测试结果”。
- 影响: 页面顶部更简洁，信息密度更集中在模型参数与结果展示；标题层级与用户预期一致。
- 验证: `python -m py_compile "system/web_ui/app.py" "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 21:16:20
- 作者: AI
- 文件: `system/web_ui/cached_pipeline.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户希望“正在计算测试集指标”阶段可看到处理进度，明确当前已评估到第几张测试图像。
- 改动: 在 `cached_pipeline.py` 的 CNN/PCA/KPCA 测试循环中增加可选 `progress_callback(done,total)` 回调；在 `test_page.py` 评估入口增加 `st.progress`，实时显示“已完成/总数”，评估结束后自动隐藏。
- 影响: 参数变更触发整集评估时，页面可实时反馈进度，降低“卡住/未知耗时”感知。
- 验证: `python -m py_compile "system/web_ui/cached_pipeline.py" "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 22:08:10
- 作者: AI
- 文件: `system/web_ui/cached_pipeline.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 用户要求进度条应覆盖每个模型选项，不能只在单一环节显示。
- 改动: 将进度回调升级为阶段化 `progress(float,text)`：新增“准备数据与模型”“训练/加载 CNN”“开始评估测试集”“逐张评估进度”“汇总指标”“评估完成”等状态；页面端同步改为展示阶段文本与百分比进度。
- 影响: 切换 PCA/KPCA/CNN 与分类器选项触发重算时，都会显示连续进度反馈，等待体验更一致。
- 验证: `python -m py_compile "system/web_ui/cached_pipeline.py" "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 22:40:30
- 作者: AI
- 文件: `system/inference.py`、`project_workspace/log.md`
- 原因: 用户反馈 CNN 模式下检测报 OpenCV `resize` 参数类型错误（`Can't parse 'dsize'`）。
- 改动: 修复 `top2_nearest_training_samples` 的 `cnn_input_hw` 参数类型：由默认元组改为整数，并增加对历史元组入参的兼容转换后再传给 `orl_cnn_query_embedding`。
- 影响: CNN 单图检测路径不再向 `cv2.resize` 传入错误尺寸类型，避免该报错。
- 验证: `python -m py_compile "system/inference.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 23:08:40
- 作者: AI
- 文件: `system/KPCA.py`、`system/web_ui/cached_pipeline.py`、`project_workspace/log.md`
- 原因: 用户反馈 `Yale B + KPCA + SVM` 在 `Running cached_kpca_full(...)` 阶段耗时长且缺乏可见进度，难以判断是否仍在运行。
- 改动: 在 `KPCA.py` 为 `extract_kpca_features_full` 与核矩阵构建流程增加可选进度回调（包含核矩阵行级进度、中心化、特征分解、投影阶段）；在 `cached_pipeline.py` 打通该回调至 `cached_kpca_full`（使用 `_progress_callback` 兼容缓存签名），并在 KPCA 模型准备阶段把子进度映射到页面总进度条。
- 影响: 首次构建 KPCA full 模型时，前端可显示“构建到第几行/当前阶段”，不再只有固定 running 文案。
- 验证: `python -m py_compile "system/KPCA.py" "system/web_ui/cached_pipeline.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 23:16:10
- 作者: AI
- 文件: `system/web_ui/pages/test_page.py`、`system/web_ui/cached_pipeline.py`、`system/KPCA.py`、`project_workspace/log.md`
- 原因: 用户明确要求进度条显示“已处理多少张图”，且反馈仍看不到 KPCA 构建进度。
- 改动: 将评估阶段文案统一为“测试图已评估 x/n”；将 KPCA 构建阶段文案改为“训练图已处理 x/n（核矩阵行）”；移除侧边栏对 `cached_kpca_full` 的前置调用，改为在评估流程中计算 KPCA 自动 `k`（阈值 0.9），确保进度条覆盖该耗时步骤。
- 影响: `Yale B + KPCA + SVM` 首次运行可在同一进度条看到训练图处理计数与测试图评估计数，不再只显示 running。
- 验证: `python -m py_compile "system/KPCA.py" "system/web_ui/cached_pipeline.py" "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-06 02:31:20
- 作者: AI
- 文件: `system/KPCA.py`、`project_workspace/log.md`
- 原因: 运行证据显示 `Yale B + KPCA + SVM` 的核心瓶颈在核矩阵双层 Python 循环构建（`n_train=16240`），导致单轮耗时过长。
- 改动: 在 `KPCA.py` 将核矩阵构建从逐元素双循环改为分块向量化（RBF/Poly/Sigmoid 三核均支持），保留原有进度回调与里程碑日志，确保可继续观测“训练图已处理 x/n”。
- 影响: 不改变核函数数学定义与结果口径前提下，显著减少 Python 循环开销，预期缩短 KPCA full 构建耗时。
- 验证: `python -m py_compile "system/KPCA.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-06 02:37:40
- 作者: AI
- 文件: `system/KPCA.py`、`project_workspace/log.md`
- 原因: 用户反馈“卡在特征分解”，需用运行证据区分“数值分解正常耗时”与“异常阻塞”。
- 改动: 在 `_eigen_decompose_topk` 增加 H5 日志（分解开始/结束、矩阵规模、请求维度、耗时秒数），不改算法逻辑，仅增强可观测性。
- 影响: 下一轮复现可直接量化特征分解阶段耗时，便于决定是否进一步做近似分解优化。
- 验证: 待用户复现后读取 `system/debug-193771.log` 校验 H5 记录。

## 2026-05-06 02:43:15
- 作者: AI
- 文件: `system/web_ui/cached_pipeline.py`、`project_workspace/log.md`
- 原因: 用户反馈“现在反而运行不出来了”，且运行日志只到 `evaluate_configuration`，需定位是否在 `_evaluate_core` 前段或异常路径中断。
- 改动: 新增 H6 日志：`_evaluate_core` 入口、`cached_preprocessed_split` 完成、`evaluate_configuration` 异常捕获（记录 error_type/error）。
- 影响: 下一轮可明确区分“数据加载阶段阻塞”与“评估流程异常抛错”，避免盲改。
- 验证: `python -m py_compile "system/web_ui/cached_pipeline.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-06 03:10:20
- 作者: AI
- 文件: `system/web_ui/cached_pipeline.py`、`project_workspace/log.md`
- 原因: 运行报错显示 `cached_kpca_full()` 在 `@st.cache_resource` 回放阶段调用了布局相关 Streamlit 元素（来自进度回调），与缓存机制冲突导致评估失败。
- 改动: 移除 `cached_kpca_full` 的 `@st.cache_resource` 装饰器，保留进度回调路径与调试日志，避免缓存回放时触发布局对象失效错误。
- 影响: 解决当前 `cached effect` 报错，评估可继续执行；代价是 `cached_kpca_full` 不再跨次缓存（后续可再做“无 UI 回调 + 可缓存”重构优化）。
- 验证: `python -m py_compile "system/web_ui/cached_pipeline.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-06 04:08:10
- 作者: AI
- 文件: `system/KPCA.py`、`system/web_ui/cached_pipeline.py`、`system/web_ui/pages/test_page.py`、`project_workspace/log.md`
- 原因: 多轮运行日志已确认 `cached_kpca_full` 的 cache 回放报错修复成功；按调试流程收尾，移除本轮临时 instrumentation。
- 改动: 删除 H1/H2/H3/H4/H5/H6 调试日志函数与调用、移除对应 `debug-193771.log` 写入代码，保留功能性修复（`cached_kpca_full` 不再使用 `@st.cache_resource`）与进度条逻辑。
- 影响: 代码恢复干净运行路径，不再产生会话级调试日志；页面行为与修复结果保持不变。
- 验证: `python -m py_compile "system/KPCA.py" "system/web_ui/cached_pipeline.py" "system/web_ui/pages/test_page.py"` 通过；`ReadLints` 无新增错误。

## 2026-05-05 23:42:00
- 作者: AI
- 文件: `project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户要求 `kpca.md` 与当前 `system/KPCA.py` 实现逐项对齐，避免“文档步骤与程序行为”不一致。
- 改动: 更新代码入口映射到 `system/web_app.py` 的 `_cached_kpca_full`；变量表补充 `k_row_mean`、`k_all_mean`；将 Step 4 改为 full 路径先取 `n-1` 并说明正特征值过滤；新增按 `k` 截取与超限告警（`extract_kpca_features`/`kpca_select_components`）；将推理中心化公式改为与 `project_kpca` 代码完全一致（`k_vec - k_row_mean - mean(k_vec) + k_all_mean`），并把投影写成 `A^T k_x^c`；原“推理/识别”步骤顺延编号。
- 影响: 文档中的公式、变量名、接口与当前手搓 KPCA 代码可一一对应，便于答辩与后续维护。
- 验证: 人工对照 `system/KPCA.py` 中 `_center_kernel_train`、`extract_kpca_features_full`、`extract_kpca_features`、`project_kpca`，关键流程与记号一致。

## 2026-05-05 23:49:20
- 作者: AI
- 文件: `project-info/kpca.md`、`project_workspace/log.md`
- 原因: 用户再次确认“是否完全一一对应”，需要清除文档中残留的入口命名与维护指引歧义。
- 改动: 将正文中 `cached_kpca_full` 文案统一为代码实际符号 `_cached_kpca_full`；修改“修改指引”中同步路径说明，优先指向当前主链路 `system/web_app.py`，并补充 `system/web_ui/` 为并行分支时的同步提示。
- 影响: 文档对外术语与代码符号完全一致，降低答辩或联调时的命名歧义。
- 验证: 复核 `project-info/kpca.md` 中入口名、流程公式、变量名与 `system/KPCA.py` 当前实现一致。

## 2026-05-06 18:28:00
- 作者: AI
- 文件: `project-info/cnn.md`、`project_workspace/log.md`
- 原因: 用户反馈 CNN 文档未明确“softmax/CE 与 embedding+NN”的关系，容易在答辩或评审中被理解为实现口径不一致。
- 改动: 新增“2.1) 训练与推理口径（避免歧义）”小节，明确训练阶段使用 `CrossEntropyLoss` 学习特征、推理主路径使用 embedding 欧氏最近邻；补充 `predict_orl_class_softmax` 仅作调试/对照用途及设计原因（训练稳定性 + 与 PCA/KPCA 评测口径统一）。
- 影响: 文档可直接回答“是否都用到、主流程用哪条、为何不统一一个”的问题，减少术语歧义。
- 验证: 人工对照 `system/CNN.py` 与 `system/web_ui/cached_pipeline.py`，文档描述与现有实现一致。

## 2026-05-07 23:06:00
- 作者: AI
- 文件: `system/test_datasets/unified_face_data.py`、`project_workspace/log.md`
- 原因: 用户要求统一 Yale B 数据源路径，避免自动扫描命中其它目录导致样本规模异常波动。
- 改动: 将 `resolve_yale_b_cropped_root` 改为固定使用 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）`，并增加目录存在性与 `yaleB*` 子目录结构校验；保留调试打印显示最终选中路径与身份数。
- 影响: Yale B 数据读取来源唯一且可预测，不再因目录遍历策略切换到其它候选路径。
- 验证: 代码逻辑检查通过（固定路径 + 结构校验 + 明确报错分支）。

## 2026-05-07 23:10:00
- 作者: AI
- 文件: `system/test_datasets/unified_face_data.py`、`project_workspace/log.md`
- 原因: 固定 Yale B 路径后，用户本地数据为 `CroppedYalePNG` 平铺命名（`yaleBxx_*.png`），不含 `yaleB*` 子目录，导致报错。
- 改动: 在保持固定主路径不变的前提下，新增对平铺格式兼容：若存在 `CroppedYalePNG` 则将其作为 Yale B 根；`list_yale_b_subject_names` 与 `_yale_b_sorted_paths_for_subject` 支持从文件名前缀解析身份并按前缀筛图。
- 影响: Yale B 数据源仍固定，但可同时兼容“子目录式”和“平铺文件式”两种剪切版结构。
- 验证: 结合用户目录结构（`CroppedYalePNG` 且 2452 张 `yaleBxx_*.png`）进行逻辑核对，匹配规则正确。

## 2026-05-08 02:22:00
- 作者: AI
- 文件: `project-info/datasets.md`、`project-info/application.md`、`project-info/product-requirements.md`、`project-info/technical-architecture.md`、`ARCHITECTURE.md`、`INDEX.md`、`REQUIREMENTS.md`、`project_workspace/log.md`
- 原因: 用户要求“把所有相关文档更新”，需将 Yale B 数据源改造（固定路径 + 兼容平铺结构）同步到需求、架构、模块与索引文档，消除实现与文档口径差异。
- 改动: 在多份文档中统一声明 Yale B 固定路径 `data/耶鲁人脸数据库B/Yale Face Database B（剪切版）/`，补充 `CroppedYalePNG` 平铺命名兼容说明，更新应用流程与架构层描述，并在索引中显式标注 Yale B 路径约束。
- 影响: 文档口径与当前代码实现一致，协作者可按同一数据入口复现实验，避免再因“自动扫描路径”产生理解偏差。
- 验证: 人工对照 `system/test_datasets/unified_face_data.py` 当前实现（固定路径解析 + 两种布局兼容）与文档描述一致。

## 2026-05-08 02:41:00
- 作者: AI
- 文件: `project-info/kpca.md`、`project-info/cnn.md`、`project-info/svm.md`、`project_workspace/log.md`
- 原因: 用户要求补充 KPCA/CNN/SVM 程序文档，需把当前实现细节（参数策略、训练机制、推理口径）与文档逐项对齐。
- 改动: KPCA 文档补充 `gamma` 自适应默认公式（按均值方差缩放）与特征值过滤阈值实现（相对阈值+绝对下限）；CNN 文档补充 `progress_callback` 训练进度上报机制；SVM 文档补充标准化公式、学习率分段衰减公式与默认训练超参（120 epoch / batch 32）。
- 影响: 三个模块文档与当前代码行为一致，后续复现与答辩解释不再依赖阅读源码才能确认关键实现细节。
- 验证: 人工对照 `system/KPCA.py`、`system/CNN.py`、`system/SVM.py` 的对应函数实现，文档描述一致。
