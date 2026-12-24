"""Per-match fetch for markets that the upcoming-events feed doesn't carry.

SportyBet's upcoming-events feed omits the goal-sequence markets. Each match's
event endpoint has them on the Main tab. Only the markets in WANTED_MARKET_TYPES
are kept. Results are cached in memory for the same 10 minutes as the odds feed.
"""
from __future__ import annotations
import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

from app.models import MarketSelection
from app.scraper.browser_manager import BrowserManager
from app.scraper.market_map import MARKET_TYPE_MAP, normalize_selection

logger = logging.getLogger(__name__)

EVENT_API = "https://www.sportybet.com/api/ng/factsCenter/event?eventId={event_id}&productId=3"
CACHE_TTL_SECONDS = 600
WANTED_MARKET_TYPES = frozenset({"three_in_a_row", "lead_by_3"})
_CONCURRENCY = 4

_cache: dict[str, tuple[float, list[MarketSelection]]] = {}
_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="event-markets")


def clear_cache() -> int:
    """Forget cached per-match markets (their prices). Returns how many matches were cached."""
    count = len(_cache)
    _cache.clear()
    return count


def parse_event_markets(event_id: str, payload: dict) -> list[MarketSelection]:
    """Extract the wanted markets from one event response. Matches on `desc` only:
    the `name` and `title` fields are blank or differ for these markets."""
    out: list[MarketSelection] = []
    for market in (payload.get("data") or {}).get("markets") or []:
        if not isinstance(market, dict):
            continue
        desc = str(market.get("desc") or "").strip()
        market_type = MARKET_TYPE_MAP.get(desc.lower())
        if market_type not in WANTED_MARKET_TYPES:
            continue
        if str(market.get("status")) != "0" or market.get("banned"):
            continue
        for outcome in market.get("outcomes") or []:
            if not isinstance(outcome, dict) or str(outcome.get("isActive")) != "1":
                continue
            try:
                odds = float(outcome.get("odds"))
            except (TypeError, ValueError):
                continue
            if odds < 1.0:
                continue
            name = str(outcome.get("desc") or "").strip()
            out.append(MarketSelection(
                event_id=event_id,
                market_type=market_type,
                market_display_name=desc,
                selection_name=normalize_selection(market_type, name),
                odds=odds,
                sportybet_outcome_id=str(outcome.get("id") or ""),
                sportybet_market_id=str(market.get("id") or ""),
                sportybet_specifier="",
            ))
    return out


async def _fetch_all(event_ids: list[str]) -> dict[str, list[MarketSelection]]:
    results: dict[str, list[MarketSelection]] = {}
    async with BrowserManager() as bm:
        page = await bm.new_page()
        await page.goto("https://sportybet.com/ng/", wait_until="domcontentloaded", timeout=30_000)
        sem = asyncio.Semaphore(_CONCURRENCY)

        async def one(event_id: str) -> None:
            async with sem:
                try:
                    url = EVENT_API.format(event_id=quote(event_id, safe=""))
                    resp = await page.request.get(url, timeout=30_000)
                    if not resp.ok:
                        logger.warning("Event %s returned HTTP %s", event_id, resp.status)
                        return
                    results[event_id] = parse_event_markets(event_id, await resp.json())
                except Exception as exc:
                    logger.warning("Event %s fetch failed: %s", event_id, exc)

        await asyncio.gather(*(one(e) for e in event_ids))
    return results


def _run_in_thread(event_ids: list[str]) -> dict[str, list[MarketSelection]]:
    return asyncio.run(_fetch_all(event_ids))


async def fetch_event_markets(event_ids: list[str]) -> tuple[list[MarketSelection], list[str]]:
    """Return (selections, failed_event_ids) for the given fixtures, using the cache where fresh."""
    now = time.time()

    def fresh(eid: str) -> bool:
        return eid in _cache and now - _cache[eid][0] < CACHE_TTL_SECONDS

    missing = [e for e in dict.fromkeys(event_ids) if not fresh(e)]
    if missing:
        loop = asyncio.get_running_loop()
        loaded = await loop.run_in_executor(_EXECUTOR, _run_in_thread, missing)
        stored_at = time.time()
        for eid, sels in loaded.items():
            _cache[eid] = (stored_at, sels)

    selections: list[MarketSelection] = []
    failed: list[str] = []
    for eid in dict.fromkeys(event_ids):
        if fresh(eid):
            selections.extend(_cache[eid][1])
        else:
            failed.append(eid)
    return selections, failed
