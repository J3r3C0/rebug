from __future__ import annotations

import json
from dataclasses import dataclass
from urllib import request

from ..adapters import Event


@dataclass
class SheratanHttpEngine:
    """HTTP bridge to a running sheratan-core (FastAPI) instance.

    This backend is intentionally conservative in v0.1:
    - It assumes sheratan-core exposes `/api/event` and `/api/state`.
    - Resetting remote state is *not standardized* across deployments. For deterministic
      local workflows, prefer the in-process `simple` engine or run sheratan-core in an
      isolated process/container per run.

    Expected endpoints (based on sheratan-core API docs):
    - POST /api/event   (ingest)
    - GET  /api/state   (snapshot)
    """

    base_url: str

    def _url(self, path: str) -> str:
        return self.base_url.rstrip("/") + path

    def reset(self) -> None:
        # No universal reset endpoint in sheratan-core docs.
        # If you control the deployment, you can add a reset endpoint and call it here.
        return

    def ingest(self, ev: Event) -> None:
        # sheratan-core's documented wire format is a list of tuples:
        # (id, value, timestamp, channel). We map:
        # - id: stable hash of the event content is overkill in v0.1; we send 0
        # - value: numeric if payload contains `value`, else 1.0
        # - timestamp: float if possible, else 0.0
        # - channel: ev.type

        payload_value = ev.payload.get("value", 1.0)
        try:
            value = float(payload_value)
        except Exception:
            value = 1.0

        try:
            ts = float(ev.timestamp)
        except Exception:
            ts = 0.0

        body = {"events": [(0, value, ts, ev.type)]}
        data = json.dumps(body).encode("utf-8")

        req = request.Request(
            self._url("/api/event"),
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with request.urlopen(req, timeout=10) as resp:
            if resp.status >= 400:
                raise RuntimeError(f"sheratan-core /api/event failed: HTTP {resp.status}")

    def snapshot(self) -> dict:
        req = request.Request(self._url("/api/state"), method="GET")
        with request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
        try:
            return json.loads(raw)
        except Exception as e:
            raise RuntimeError(f"Invalid JSON from sheratan-core /api/state: {e}")
