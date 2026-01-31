from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..adapters import Event


@dataclass(frozen=True)
class EngineConfig:
    """Engine selection/config.

    - name: backend selector (e.g. "simple", "sheratan-http")
    - engine_url: only used for remote engines
    """

    name: str = "simple"
    engine_url: str | None = None


class Engine(Protocol):
    """Minimal contract ReBug needs from an engine.

    The engine consumes events one-by-one and can return a JSON-serializable snapshot.
    ReBug's fingerprinting is applied to that snapshot.
    """

    def reset(self) -> None: ...

    def ingest(self, ev: Event) -> None: ...

    def snapshot(self) -> dict: ...


def make_engine(cfg: EngineConfig) -> Engine:
    name = (cfg.name or "simple").lower()

    if name == "simple":
        from .simple import SimpleEngine

        return SimpleEngine()

    if name in {"sheratan-http", "sheratan_http", "http"}:
        from .sheratan_http import SheratanHttpEngine

        if not cfg.engine_url:
            raise ValueError("Engine 'sheratan-http' requires --engine-url (e.g. http://localhost:8001)")
        return SheratanHttpEngine(base_url=cfg.engine_url)

    raise ValueError(f"Unknown engine '{cfg.name}'. Try: simple | sheratan-http")
