from __future__ import annotations

from dataclasses import dataclass, field

from ..adapters import Event


@dataclass
class SimpleEngine:
    """A tiny deterministic in-process engine.

    This exists so ReBug is useful immediately (no external deps).
    Replace/extend by selecting a different engine backend.

    State model (intentionally simple):
    - counters[type] += 1
    - last_payload[type] = payload
    """

    _state: dict = field(default_factory=lambda: {"counters": {}, "last_payload": {}})

    def reset(self) -> None:
        self._state = {"counters": {}, "last_payload": {}}

    def ingest(self, ev: Event) -> None:
        counters = self._state["counters"]
        counters[ev.type] = int(counters.get(ev.type, 0)) + 1
        self._state["last_payload"][ev.type] = ev.payload

    def snapshot(self) -> dict:
        # Must be JSON-serializable.
        return self._state
