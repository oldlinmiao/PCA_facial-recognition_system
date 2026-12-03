from __future__ import annotations

import json
import time
from pathlib import Path

_LOG_PATH = Path(r"d:\VSCode\hello world\PCA_facial recognition_system\debug-ca703c.log")
_SESSION_ID = "ca703c"


def debug_log(*, run_id: str, hypothesis_id: str, location: str, message: str, data: dict | None = None) -> None:
    payload = {
        "sessionId": _SESSION_ID,
        "runId": run_id,
        "hypothesisId": hypothesis_id,
        "location": location,
        "message": message,
        "data": data or {},
        "timestamp": int(time.time() * 1000),
    }
    try:
        with _LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except OSError:
        pass
