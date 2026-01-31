from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json_bytes(obj: Any) -> bytes:
    """Produce canonical JSON bytes.

    - sort keys
    - no whitespace
    - stable encoding

    Note: This does not solve floating point determinism across platforms.
    v0.1 stays in int/str/dict territory.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def fingerprint_state(state: Any) -> str:
    b = canonical_json_bytes(state)
    return hashlib.sha256(b).hexdigest()


def diff_states(a: Any, b: Any, max_items: int = 5) -> list[dict[str, Any]]:
    """Very small, human-readable diff (v0.1).

    Returns a list of at most `max_items` differences.
    """
    diffs: list[dict[str, Any]] = []

    def walk(path: str, va: Any, vb: Any) -> None:
        nonlocal diffs
        if len(diffs) >= max_items:
            return
        if type(va) != type(vb):
            diffs.append({"path": path, "a": va, "b": vb, "reason": "type_mismatch"})
            return
        if isinstance(va, dict):
            keys = set(va.keys()) | set(vb.keys())
            for k in sorted(keys):
                if len(diffs) >= max_items:
                    return
                ka = va.get(k, "__MISSING__")
                kb = vb.get(k, "__MISSING__")
                if ka == "__MISSING__" or kb == "__MISSING__":
                    diffs.append({"path": f"{path}.{k}" if path else k, "a": ka, "b": kb, "reason": "missing_key"})
                    continue
                walk(f"{path}.{k}" if path else k, ka, kb)
            return
        if isinstance(va, list):
            if len(va) != len(vb):
                diffs.append({"path": path, "a": len(va), "b": len(vb), "reason": "list_len"})
                return
            for i, (ea, eb) in enumerate(zip(va, vb)):
                if len(diffs) >= max_items:
                    return
                walk(f"{path}[{i}]", ea, eb)
            return
        if va != vb:
            diffs.append({"path": path, "a": va, "b": vb, "reason": "value"})

    walk("", a, b)
    return diffs
