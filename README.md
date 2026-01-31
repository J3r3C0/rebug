# ReBug

**Replay production bugs deterministically from event logs.**

ReBug is a small, local-first tool that turns event logs into **deterministic replays**.
It helps you reproduce bugs that only occur in production by reconstructing system behavior and producing stable state fingerprints.

---

## What ReBug does

- Replays event logs in a deterministic way
- Produces a stable `state_hash` (behavior fingerprint)
- Allows comparison of two runs to detect behavioral drift
- Makes non-reproducible bugs reproducible

ReBug focuses on **reproduction**, not observation.

---

## What ReBug is not

- ❌ Not a logging system
- ❌ Not tracing or observability
- ❌ Not monitoring
- ❌ Not automatic bug fixing
- ❌ Not a SaaS

---

## Why ReBug exists

Some bugs:
- only happen once
- only happen in production
- disappear when you add more logging

Logs show *what happened*.
ReBug helps you answer *why it happened* by replaying the behavior deterministically.

---

## Quick start

```bash
rebug run examples/simple_bug/events.json
```

Output:
- final `state_hash`
- optional per-cycle hashes

---

## Compare two runs

```bash
rebug compare examples/simple_bug/events_prod.json examples/simple_bug/events_local.json
```

Result:
- `MATCH` — identical behavior
- `DRIFT @ cycle N` — first deterministic divergence

---

## Engine backends

ReBug separates the **CLI** from the **replay engine**.

- `simple` (default): in-process deterministic toy engine (ships with ReBug)
- `sheratan-http`: bridge to a running **sheratan-core** instance

### Sheratan bridge (HTTP)

1) Start sheratan-core so it exposes its API (default port in docs: `8001`).

2) Run ReBug against it:

```bash
rebug run events.json --engine sheratan-http --engine-url http://localhost:8001
```

Notes:
- The remote API must implement `POST /api/event` and `GET /api/state`.
- Remote state reset is not standardized; for fully isolated runs, run sheratan-core per run (fresh process/container).

---

## Input format

ReBug works with ordered event logs (JSON / JSONL / CSV — v0.1 ships JSON).
Each event must contain at least:

- `timestamp`
- `type`
- `payload`

---

## Determinism contract

ReBug guarantees deterministic output **under defined constraints**:

- single-threaded execution
- no wall-clock time
- no randomness
- fixed dependency versions
- CPU execution

Given the same events and constraints, ReBug produces the same `state_hash`.

---

## Status

- Version: v0.1 (experimental)
- Scope: local replay, single-run, deterministic core

---

## License

MIT
