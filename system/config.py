from __future__ import annotations

import os
from pathlib import Path
from typing import Dict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"


def _load_dotenv_if_exists(env_path: Path = ENV_FILE) -> None:
    """
    轻量 .env 加载器：
    - 仅在变量未设置时写入 os.environ
    - 支持注释行和空行
    - 支持可选的引号包裹值
    """
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_api_config() -> Dict[str, str]:
    _load_dotenv_if_exists()
    return {
        "KIMI_API_KEY": os.getenv("KIMI_API_KEY", ""),
        "ZHIPU_API_KEY": os.getenv("ZHIPU_API_KEY", ""),
    }


def validate_required_api_keys() -> Dict[str, str]:
    config = get_api_config()
    missing = [name for name, value in config.items() if not value]
    if missing:
        missing_text = ", ".join(missing)
        raise RuntimeError(f"缺少 API Key: {missing_text}")
    return config
