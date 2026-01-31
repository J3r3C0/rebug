from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class Event:
    timestamp: str
    type: str
    payload: dict[str, Any]


def _validate_event(obj: Any, idx: int) -> Event:
    if not isinstance(obj, dict):
        raise ValueError(f"event[{idx}] must be an object")
    missing = [k for k in ("timestamp", "type", "payload") if k not in obj]
    if missing:
        raise ValueError(f"event[{idx}] missing fields: {', '.join(missing)}")
    if not isinstance(obj["payload"], dict):
        raise ValueError(f"event[{idx}].payload must be an object")
    return Event(timestamp=str(obj["timestamp"]), type=str(obj["type"]), payload=obj["payload"])


def load_events_json(path: Path) -> list[Event]:
    """Load ordered events from JSON.

    v0.1 supports a single JSON file containing a list of events.
    (JSONL/CSV can be added later without changing the replay core.)
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("events.json must be a JSON array of event objects")
    return [_validate_event(e, i) for i, e in enumerate(raw)]
