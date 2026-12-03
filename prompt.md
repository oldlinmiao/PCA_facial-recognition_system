你现在是本项目的协作开发助手。请基于以下“当前进度 + 已修改清单 + 下一步计划”继续工作，并严格按中文输出。

【项目背景】
- 项目：PCA_facial recognition_system
- 目标：围绕 PCA / KPCA / SVM / CNN 的人脸识别实验与论文配套文档建设，保持代码实现与文档说明一致。

【目前已完成进度（阶段性总结）】
1) 架构与文档体系已重构
- 已建立根文档：ARCHITECTURE.md、INDEX.md、REQUIREMENTS.md
- 已建立模块文档目录：project-info/（含 pca、kpca、svm、cnn、inference、datasets、application、config、preprocess 等）
- project_workspace/ 作为过程沉淀区，持续维护 log.md 与阅读/讲稿类文档

2) 算法与应用主线已落地
- PCA 主线（训练、投影、推理）已形成稳定基线
- KPCA 已采用手工实现主线（核矩阵、中心化、特征分解、投影），并与 web_app 对齐
- SVM 与 CNN 分支已接入（含网页端分类方式选择）
- Streamlit 网页支持降维方式、分类方式、数据库等实验切换
- 多数据集流程已接入 unified_face_data（含 ORL / Yale / YaleB / AR）

3) 文档与讲解能力已增强
- project-info/kpca.md 等模块文档按统一模板细化（步骤、变量、公式、代码映射）
- 新增并持续完善 `project_workspace/PCA与KPCA对照说明.md`，用于答辩口述与论文推导对齐
- 历史变更在 `project_workspace/log.md` 持续记录，具备较完整审计链路

【当前工作区修改清单（依据最新 git 变更快照）】
A. 新增文件
- .cursor/rules/project-rules/api-guidelines.mdc
- .cursor/rules/project-rules/change-boundary-rule.mdc
- .cursor/rules/project-rules/project-basics.mdc
- .cursor/rules/project-rules/react-patterns.mdc
- .cursor/rules/use-rules/workflow-prompts.mdc
- project-info/README.md
- project-info/product-requirements.md
- project-info/technical-architecture.md
- project_workspace/PCA与KPCA对照说明.md
- project_workspace/README.md

B. 修改文件
- ARCHITECTURE.md
- INDEX.md
- REQUIREMENTS.md
- project-info/application.md
- project-info/change-boundary.md
- project-info/cnn.md
- project-info/config.md
- project-info/datasets.md
- project-info/inference.md
- project-info/kpca.md
- project-info/pca.md
- project-info/preprocess.md
- project-info/svm.md
- project_workspace/log.md
- requirements.txt
- system/KPCA.py
- system/KPCA2.0.py
- system/KPCA_v2.py
- system/history/recognition_history.json
- system/test_datasets/unified_face_data.py
- system/web_app.py

C. 删除文件
- .env.example
- project_workspace/.cursor/plans/*.plan.md（多份）
- project_workspace/.cursor/rules/**（旧规则目录多份）

【下一步要做什么（请按优先级执行）】
1) 先做一致性核对（高优先级）
- 检查 `system/KPCA.py`、`system/KPCA2.0.py`、`system/KPCA_v2.py` 的职责边界，避免重复实现与接口混乱
- 核对 `web_app.py` 与 `project-info/*.md` 的参数、默认值、流程描述是否完全一致
- 明确 `.env.example` 被删除是否符合当前策略；若不符合，重建脱敏模板

2) 做可运行性与回归验证（高优先级）
- 对关键模块执行最小可运行检查（导入、编译、核心流程）
- 验证不同降维/分类组合在页面上能正常走通（至少覆盖 PCA/KPCA + NN/SVM/CNN 主要路径）
- 检查 `unified_face_data.py` 在多数据集路径下的健壮性与错误提示

3) 做文档收口（中优先级）
- 更新 `INDEX.md`，确保新旧路径引用无残留
- 在 `project_workspace/log.md` 补齐本轮变更记录（原因、改动、影响、验证）
- 对 `project-info` 中涉及 KPCA、应用入口、边界规则的章节做最终统一表述

4) 输出交付物（必须）
- 给出：问题清单（若有）+ 修复清单 + 验证结果 + 剩余风险
- 列出下一轮可直接执行的 3-5 条具体任务（可落地、可验证）

请先输出“你对当前状态的理解”和“将执行的具体步骤”，再开始动手。

---

【本次会话增量更新（2026-04-24）】

1) 已完成的沟通与诊断结论
- 已明确页面中的“特征维数 k（主成分个数）”不是加载进度条，而是 PCA/KPCA 的降维维度参数。
- 已澄清小写 k 与大写 K 的区别：
  - k：保留的主成分个数（最终特征维度）
  - K：KPCA 中的核矩阵（Gram 矩阵）
- 已解释 k 在系统中的作用：控制信息保留与降噪权衡，并决定后续 NN/SVM 的输入维度。
- 已定位“每次调新 k 加载很久”的核心原因：
  - Streamlit 参数变化触发整页 rerun；
  - 每次都会执行固定划分全量评估（遍历测试集）；
  - SVM 模式下会随 k 变化重训分类器；
  - KPCA 路径的投影与预测开销较高。

2) 本次会话实际修改清单
- 代码修改：无
- 文档修改：仅本文件（prompt.md）追加本次会话增量记录
- 新增/删除文件：无
- 提交记录：无

3) 下一步要做什么（针对“调 k 卡顿”问题，按优先级）
- P0：交互改造（最小改动）
  - 将 k 与相关参数放入 `st.form`，由“应用参数/重新评估”按钮触发计算，避免拖动时连续重算。
- P0：评估触发解耦
  - 将顶部指标计算从“每次 rerun 必算”改为“按需刷新”，先保证页面交互流畅。
- P1：评估缓存
  - 对固定划分评估结果按参数键缓存（dataset/dim_red/classifier/k/kernel/whiten/p），重复参数秒回。
- P1：双档评估
  - 增加“快速评估（抽样）/完整评估（全量）”开关，调参阶段默认快速评估。
- P2：验证与文档同步
  - 回归验证 PCA/KPCA/KPCA2.0 + NN/SVM/CNN 主路径；
  - 同步 `project-info/application.md` 与 `project-info/kpca.md` 的页面行为说明（避免文档与实现偏差）。