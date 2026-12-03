# 修改边界

> 动代码前必读；与仓库根目录 `.cursor/rules/project-rules/change-boundary-rule.mdc` 一致。

## 规则摘要
- 未在表中声明的路径，默认谨慎修改；突破边界须先更新本文件并记入 `project_workspace/log.md`。
- 项目改动范围：`PCA_facial recognition_system/`（勿在仓库外改文件）。

## 路径清单
| 路径 | 是否可改 | 说明 |
| --- | --- | --- |
| `system/**` | 可改 | 主开发与重构目录 |
| `project-info/**`、根目录 `ARCHITECTURE.md` / `INDEX.md` / `REQUIREMENTS.md` | 可改 | 文档与索引 |
| `project_workspace/log.md` | 可追加 | 禁止删改历史事实条目 |
| `project_workspace/**`（不含 `log.md`、不含 `archives/**`） | 可改 | 需求整理、草案、会话沉淀等协作产出 |
| `.cursor/rules/**` | 可部分改 | 仅保留 `use-rules/`、`project-rules/`；勿删除 `alwaysApply` 硬规则核心 |
| `project_workspace/archives/**` | 禁止自动改 | 用户快照存档 |
| `data/**` | 禁止 | 需用时经同意后复制到 `system/` 再处理 |
| `Lin_try/**` | 禁止 | 只读参考；引用须说明来源/原因/功能 |

## 引用 Lin_try 时
写明：来源文件、引用片段用途、为何引用、对应实现功能。
