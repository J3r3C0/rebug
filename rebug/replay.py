from __future__ import annotations

from dataclasses import dataclass

from .adapters import Event
from .engines.base import EngineConfig, make_engine
from .fingerprint import fingerprint_state


@dataclass(frozen=True)
class ReplayConfig:
    emit_cycle_hashes: bool = False
    max_events: int | None = None
    engine: str = "simple"
    engine_url: str | None = None


@dataclass
class ReplayResult:
    state: dict
    cycles: int
    cycle_hashes: list[str]


def replay_events(events: list[Event], cfg: ReplayConfig) -> ReplayResult:
    """Replay events deterministically using a selectable engine backend.

    The CLI surface should not change when swapping engines. The only hard contract:
    - ingest events sequentially
    - produce a JSON-serializable snapshot
    """

    eng = make_engine(EngineConfig(name=cfg.engine, engine_url=cfg.engine_url))
    eng.reset()

    cycle_hashes: list[str] = []
    max_n = cfg.max_events if cfg.max_events is not None else len(events)

    for _i, ev in enumerate(events[:max_n], start=1):
        eng.ingest(ev)
        if cfg.emit_cycle_hashes:
            cycle_hashes.append(fingerprint_state(eng.snapshot()))

    state = eng.snapshot()
    return ReplayResult(state=state, cycles=min(len(events), max_n), cycle_hashes=cycle_hashes)
