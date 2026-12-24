"""A tool's own list of actions waiting for a human. Copied into a tool from saddlery helpers/approvals.py.

The tool calls `add`, its `approvals list --json` and `approvals decide` verbs call `items` and `decide`, and the tool
carries out what was approved. The file is private to the tool: others go through the verbs.
"""

import datetime as dt
import fcntl
import json
import os
from contextlib import contextmanager
from pathlib import Path


def _now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")


@contextmanager
def _store(path: Path):
    """The items, under an exclusive lock; saved atomically when the block ends without error."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{path}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        for item in data:
            expired = item["expires"] and dt.datetime.fromisoformat(item["expires"]) <= dt.datetime.now(dt.UTC)
            if item["status"] == "pending" and expired:
                item["status"] = "expired"
        yield data
        temporary = f"{path}.tmp"
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=1, ensure_ascii=False)
        os.replace(temporary, path)


def add(path: Path, key: str, title: str, body: str = "", expires_in: float | None = None) -> dict:
    """Queue an action; the same key never queues twice."""
    with _store(path) as data:
        for item in data:
            if item["id"] == key:
                return item
        expires = None
        if expires_in is not None:
            expires = (dt.datetime.now(dt.UTC) + dt.timedelta(seconds=expires_in)).isoformat(timespec="seconds")
        item = {"id": key, "title": title, "body": body, "status": "pending", "created": _now(), "expires": expires}
        data.append(item)
        return item


def items(path: Path, status: str | None = "pending") -> list[dict]:
    with _store(path) as data:
        return [i for i in data if status is None or i["status"] == status]


def decide(path: Path, key: str, decision: str) -> bool:
    """True when a pending item took the decision ("approve" or "reject")."""
    result = {"approve": "approved", "reject": "rejected"}[decision]
    with _store(path) as data:
        for item in data:
            if item["id"] == key and item["status"] == "pending":
                item["status"] = result
                return True
    return False
