"""Caches for scraped data.

DiskTTLCache: JSON-backed key/value store with a per-entry TTL. Survives server
restarts. Used for stats data (team history, competition team lists), which only
changes when matches finish.

FeedCache: in-memory, single-entry TTL cache for the SportyBet fixture and odds
feed. Odds move during the day, so this one is kept short and never written to disk.
"""
from __future__ import annotations
import asyncio
import json
import logging
import os
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Awaitable, Callable, Optional

logger = logging.getLogger(__name__)


class DiskTTLCache:
    def __init__(self, path: Path, ttl_seconds: float) -> None:
        self._path = path
        self._ttl = ttl_seconds
        self._lock = threading.Lock()
        self._data: Optional[dict[str, Any]] = None  # loaded lazily

    def _load(self) -> dict[str, Any]:
        if self._data is None:
            try:
                self._data = json.loads(self._path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                self._data = {}
            except Exception:
                logger.exception("Cache file unreadable, starting empty: %s", self._path)
                self._data = {}
        return self._data

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            entry = self._load().get(key)
        if not entry or time.time() - entry.get("stored_at", 0) > self._ttl:
            return None
        return entry.get("value")

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            data = self._load()
            data[key] = {"stored_at": time.time(), "value": value}
            try:
                self._path.parent.mkdir(parents=True, exist_ok=True)
                fd, tmp = tempfile.mkstemp(dir=self._path.parent, suffix=".tmp")
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    json.dump(data, fh, ensure_ascii=False)
                os.replace(tmp, self._path)  # atomic: readers never see a half-written file
            except Exception:
                logger.exception("Could not write cache file: %s", self._path)


class FeedCache:
    """Caches the result of an async loader for `ttl_seconds`.

    Concurrent callers during a refresh wait for the same load instead of
    starting their own browser scrape.
    """

    def __init__(self, ttl_seconds: float) -> None:
        self._ttl = ttl_seconds
        self._value: Any = None
        self._stored_at: Optional[float] = None
        self._lock = asyncio.Lock()

    def age_seconds(self) -> Optional[float]:
        return None if self._stored_at is None else time.time() - self._stored_at

    def clear(self) -> None:
        """Forget the cached value. The next call loads fresh data."""
        self._value = None
        self._stored_at = None

    async def get(self, loader: Callable[[], Awaitable[Any]], accept: Callable[[Any], bool]) -> tuple[Any, bool]:
        """Return (value, from_cache). `accept` decides whether a fresh load is worth caching."""
        async with self._lock:
            age = self.age_seconds()
            if self._value is not None and age is not None and age < self._ttl:
                return self._value, True
            value = await loader()
            if accept(value):
                self._value = value
                self._stored_at = time.time()
            return value, False
