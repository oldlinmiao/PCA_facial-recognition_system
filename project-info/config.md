# 模块：配置与 API 键

## 职责
从项目根 `.env` 轻量加载环境变量（不覆盖已存在的环境变量）；提供 Kimi / 智谱 API 键读取；命令行自检脚本。

## 代码入口
| 文件 | 符号 |
| --- | --- |
| `system/config.py` | `PROJECT_ROOT`、`get_api_config()`、`validate_required_api_keys()`、`_load_dotenv_if_exists()` |
| `system/check_api_config.py` | `main()` 打印掩码后的键状态 |
| 根目录 `.env.example` | 模板；真实密钥在 `.env`（勿提交） |

## 依赖关系
- 人脸识别主流程**不依赖**在线 API；仅在接入 LLM 等能力时需要配置。

## 修改指引
- 新增环境变量：在 `get_api_config` 与 `.env.example` 同步增加键名说明。
