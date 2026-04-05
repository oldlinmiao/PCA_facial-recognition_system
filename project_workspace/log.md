# 变更日志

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
