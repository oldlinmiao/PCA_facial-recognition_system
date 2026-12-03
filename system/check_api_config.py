from __future__ import annotations

from config import get_api_config


def _mask_secret(value: str) -> str:
    if not value:
        return "(missing)"
    if len(value) <= 10:
        return "*" * len(value)
    return f"{value[:6]}...{value[-4:]}"


def main() -> int:
    config = get_api_config()
    missing = []

    for name, value in config.items():
        if value:
            print(f"[OK] {name}: {_mask_secret(value)}")
        else:
            print(f"[MISSING] {name}: (missing)")
            missing.append(name)

    if missing:
        print(f"[RESULT] 配置不完整，缺少: {', '.join(missing)}")
        return 1

    print("[RESULT] API 配置检测通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
