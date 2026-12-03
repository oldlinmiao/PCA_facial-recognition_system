# 模块：配置与 API 键（详细版）

## 1) 职责
管理项目运行时配置：从 `.env` 或系统环境读取密钥，并提供配置自检。

---

## 2) 代码入口
| 文件 | 关键符号 |
| --- | --- |
| `system/config.py` | `PROJECT_ROOT`、`ENV_FILE`（根目录 `.env` 路径）、`get_api_config()`、`validate_required_api_keys()`、`_load_dotenv_if_exists()` |
| `system/check_api_config.py` | `main()`：读取配置并打印掩码后的状态（缺键仍退出码 1，**不**影响人脸识别主流程） |
| 根目录 `.env.example` | 键名模板：与 `config.py` 一致，复制为 `.env` 后填写；**不包含**真实密钥 |

---

## 3) 关键变量说明
| 变量 | 含义 | 示例 |
| --- | --- | --- |
| `KIMI_API_KEY` | Kimi 服务密钥 | `sk-...` |
| `ZHIPU_API_KEY` | 智谱服务密钥 | `...` |
| `ENV_FILE` | 代码内约定的本地 `.env` 路径 | `Path(__file__).resolve().parents[1] / ".env"`（仓库根目录） |

---

## 4) 完整实现流程（Step）

### Step 1. 加载本地环境变量
若存在 `.env`，按“未设置则填充”的策略加载。

### Step 2. 组装配置字典
收集目标键并返回统一结构。

### Step 3. 必填项校验（可选调用）
`validate_required_api_keys()`：在需要「两键都必须存在」的调用方使用；默认 CLI/网页识别流程可不调用。

### Step 4. 命令行自检
通过脚本输出掩码状态，确认配置有效。

---

## 5) 关键公式
无核心数学公式（本模块是配置管理模块）。

---

## 6) 依赖关系
- 人脸识别主流程默认不依赖在线 API。
- 仅在接入在线能力时需要配置密钥。

---

## 7) 修改指引
- 新增环境变量时，需同时更新：`system/config.py`、根目录 `.env.example`、本文件说明；若对外文档提到密钥，同步 [technical-architecture.md](technical-architecture.md) 等引用处。
- 真实密钥只存本机 `.env` 或系统环境变量，禁止入库。

---

## 8) 实现记录要求
- 记录“键名来源→加载策略→校验输出”流程。
- 配置项变更时补充变量说明与受影响文件。
