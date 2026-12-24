"""In-memory store for the analysis behind each ticket leg.

When a coupon is built, each leg's FixtureStats is saved here under a short ID, and the
leg carries that ID. Clicking a leg fetches its analysis by ID. The analysis is the one
that produced the pick, not a recalculation, so the reason can't drift from the pick.

Entries expire after TTL_SECONDS. A server restart clears them.
"""
from __future__ import annotations
import threading
import time
import uuid
from typing import Any, Optional

TTL_SECONDS = 2 * 3600

_lock = threading.Lock()
_entries: dict[str, tuple[float, dict[str, Any]]] = {}


def _purge(now: float) -> None:
    for key in [k for k, (stored, _) in _entries.items() if now - stored > TTL_SECONDS]:
        del _entries[key]


def put(record: dict[str, Any]) -> str:
    now = time.time()
    analysis_id = uuid.uuid4().hex[:12]
    with _lock:
        _purge(now)
        _entries[analysis_id] = (now, record)
    return analysis_id


def get(analysis_id: str) -> Optional[dict[str, Any]]:
    now = time.time()
    with _lock:
        _purge(now)
        entry = _entries.get(analysis_id)
    return None if entry is None else entry[1]
