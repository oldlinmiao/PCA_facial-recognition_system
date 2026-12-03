from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from .constants import APPLICATION_STORE_PATH, APPLICATION_UPLOADS_DIR


def ensure_store() -> None:
    APPLICATION_STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    APPLICATION_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    if not APPLICATION_STORE_PATH.exists():
        APPLICATION_STORE_PATH.write_text(
            json.dumps({"systems": []}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def load_application_doc() -> dict[str, Any]:
    ensure_store()
    try:
        data = json.loads(APPLICATION_STORE_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "systems" in data:
            return data
    except Exception:
        pass
    return {"systems": []}


def save_application_doc(doc: dict[str, Any]) -> None:
    ensure_store()
    APPLICATION_STORE_PATH.write_text(
        json.dumps(doc, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def new_system(name: str, description: str) -> dict[str, Any]:
    doc = load_application_doc()
    sid = str(uuid.uuid4())
    row = {
        "id": sid,
        "name": name.strip(),
        "description": description.strip(),
        "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "persons": [],
        "scans": [],
        "model_runs": [],
        "preprocess_params": {"size": [64, 64], "equalize_hist": True},
    }
    doc["systems"].append(row)
    save_application_doc(doc)
    return row


def find_system(doc: dict[str, Any], sid: str) -> dict[str, Any] | None:
    for s in doc["systems"]:
        if s["id"] == sid:
            return s
    return None


def save_uploaded_photo(system_id: str, person_id: str, upload_bytes: bytes, filename: str) -> str:
    """返回相对于 system/history 的可移植 posix 风格路径字符串。"""
    d = APPLICATION_UPLOADS_DIR / system_id / person_id
    d.mkdir(parents=True, exist_ok=True)
    safe = Path(filename).name
    path = d / safe
    path.write_bytes(upload_bytes)
    try:
        rel = path.relative_to(APPLICATION_STORE_PATH.parent)
        return rel.as_posix()
    except ValueError:
        return path.as_posix()
