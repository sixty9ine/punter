from __future__ import annotations
import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any
from playwright.async_api import Page, Response
from app.models import Fixture, MarketSelection
from app.scraper.browser_manager import BrowserManager
from app.scraper.market_map import normalize_market_type, normalize_selection

logger = logging.getLogger(__name__)

_BANNER_SELECTORS = [
    "button:has-text('Accept')",
    "button:has-text('Got it')",
    "button:has-text('Close')",
    "button:has-text('Dismiss')",
    "[data-dismiss='modal']",
    ".cookie-accept",
    ".modal-close",
    "[aria-label='Close']",
]

_FOOTBALL_NAV = [
    "a:has-text('Football')",
    "[data-sport='football']",
    "nav a:has-text('Soccer')",
    ".sport-nav a:has-text('Football')",
    "li:has-text('Football') > a",
]

_TODAY_FILTER = [
    "button:has-text('Today')",
    ".tab:has-text('Today')",
    "[data-filter='today']",
    "a:has-text('Today')",
    ".time-filter:has-text('Today')",
]

# One worker so only one browser runs at a time.
_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="playwright")


_UPCOMING_BASE = (
    "https://www.sportybet.com/api/ng/factsCenter/pcUpcomingEvents"
    "?sportId=sr%3Asport%3A1&marketId=1%2C18%2C10%2C29%2C11%2C26%2C36%2C14%2C60100"
)


class FixtureScraper:
    def __init__(self) -> None:
        self._fixtures: dict[str, Fixture] = {}
        self._selections: list[MarketSelection] = []

    async def scrape(self) -> tuple[list[Fixture], list[MarketSelection]]:
        """
        Run async Playwright in a thread-isolated event loop.

        asyncio.run() on Windows creates a ProactorEventLoop (required for
        Playwright's subprocess transport). Running it inside a ThreadPoolExecutor
        thread keeps it completely separate from uvicorn's event loop, avoiding
        the "Sync API inside asyncio loop" guard AND the
        NotImplementedError from SelectorEventLoop.create_subprocess_exec.
        """
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(_EXECUTOR, self._run_in_thread)
        return list(self._fixtures.values()), self._selections

    # ------------------------------------------------------------------ #
    # Thread entry point                                                   #
    # ------------------------------------------------------------------ #

    def _run_in_thread(self) -> None:
        """Called inside the ThreadPoolExecutor. Creates a fresh event loop."""
        asyncio.run(self._scrape_async())

    # ------------------------------------------------------------------ #
    # Async implementation (runs inside the thread's isolated loop)        #
    # ------------------------------------------------------------------ #

    async def _scrape_async(self) -> None:
        async with BrowserManager() as bm:
            page = await bm.new_page()
            self._setup_interceptor(page)
            try:
                await self._navigate_to_today(page, bm)
                await self._load_extended_markets(page, bm)
            except Exception as e:
                logger.error("Scrape error: %s", e)
            finally:
                await asyncio.sleep(1)

    # ------------------------------------------------------------------ #
    # Response interception                                                #
    # ------------------------------------------------------------------ #

    def _setup_interceptor(self, page: Page) -> None:
        async def _on_response(response: Response) -> None:
            if "sportybet.com" not in response.url:
                return
            if response.status != 200:
                return
            ct = response.headers.get("content-type", "")
            if "json" not in ct:
                return
            try:
                data = await response.json()
                self._process_response(response.url, data)
            except Exception:
                pass

        page.on("response", _on_response)

    def _process_response(self, url: str, data: Any) -> None:
        import json as _json
        logger.info(
            "SportyBet XHR: %s keys=%s sample=%s",
            url.split("?")[0],
            list(data.keys())[:8] if isinstance(data, dict) else type(data).__name__,
            _json.dumps(data)[:300] if isinstance(data, dict) else str(data)[:300],
        )
        events: list[dict] = []

        if isinstance(data, dict):
            inner = data.get("data") or data.get("result")
            if isinstance(inner, list):
                # SportyBet wraps matches inside tournament groups:
                # data.data = [{id, name, events: [{eventId, homeTeamName, ...}]}]
                for item in inner:
                    if isinstance(item, dict):
                        sub = item.get("events") or item.get("matches") or []
                        if isinstance(sub, list) and sub:
                            # The group name is the league (e.g. "Liga DIMAYOR").
                            # Copy it onto each event so the league filter can read it.
                            group_name = str(item.get("name") or item.get("tournamentName") or "")
                            for ev in sub:
                                if isinstance(ev, dict):
                                    events.append({
                                        **ev,
                                        "leagueName": ev.get("leagueName") or ev.get("tournamentName") or group_name,
                                    })
                        elif "eventId" in item or "homeTeamName" in item:
                            # Flat list of match objects
                            events.append(item)
            elif isinstance(inner, dict) and isinstance(inner.get("tournaments"), list):
                # pcUpcomingEvents: data.tournaments = [{name, categoryName, events}]
                # Label each event "Country: Competition" (e.g. "England: Premier League").
                for t in inner["tournaments"]:
                    if not isinstance(t, dict):
                        continue
                    sub = t.get("events") or []
                    label = f"{t.get('categoryName', '')}: {t.get('name', '')}".strip(": ")
                    for ev in sub:
                        if isinstance(ev, dict):
                            events.append({
                                **ev,
                                "leagueName": ev.get("leagueName") or label,
                            })
            elif isinstance(inner, dict):
                events = (
                    inner.get("events", [])
                    or inner.get("matches", [])
                    or inner.get("sportEvents", [])
                    or []
                )
            if not events:
                # Fallback: top-level lists
                events = (
                    data.get("events", [])
                    or data.get("matches", [])
                    or data.get("sportEvents", [])
                    or []
                )
        elif isinstance(data, list):
            events = data

        if events:
            logger.info(
                "Found %d events from %s, sample keys: %s",
                len(events),
                url.split("?")[0],
                list(events[0].keys())[:10] if events else [],
            )

        parsed = 0
        for event in events:
            if not isinstance(event, dict):
                continue
            fixture = self._parse_fixture(event)
            if fixture:
                # Same event can arrive on several pages/endpoints: keep the first copy only.
                if fixture.event_id in self._fixtures:
                    continue
                self._fixtures[fixture.event_id] = fixture
                self._parse_selections(event, fixture.event_id)
                parsed += 1
        if events:
            # Log enough of the first event to understand market structure
            first = events[0]
            markets_sample = []
            for mkt_key in ("markets", "oddsGroup", "odds", "marketGroups"):
                mkts = first.get(mkt_key)
                if mkts and isinstance(mkts, list):
                    m0 = mkts[0] if mkts else {}
                    outs_key = next((k for k in ("outcomes", "odds", "selections") if k in m0), None)
                    o0 = m0.get(outs_key, [{}])[0] if outs_key else {}
                    markets_sample = [f"mkt_key={mkt_key} market[0]={list(m0.keys())} outcome[0]={list(o0.keys())}"]
                    break
            logger.info(
                "Parsed %d/%d events as fixtures from %s. Event keys=%s. %s",
                parsed, len(events), url.split("?")[0],
                list(first.keys())[:15],
                markets_sample,
            )

    def _parse_fixture(self, event: dict) -> Fixture | None:
        eid = str(
            event.get("eventId")
            or event.get("matchId")
            or event.get("id")
            or event.get("gameId")
            or ""
        )
        if not eid:
            return None

        # Filter out SRL / virtual / simulated games
        if _is_virtual(eid, event):
            return None

        home = _team_name(event, "home")
        away = _team_name(event, "away")
        if not home or not away:
            return None

        kick_off: datetime | None = None
        raw = None
        for _key in ("estimateStartTime", "matchTime", "kickOff", "startTime", "eventTime", "kickoff"):
            _val = event.get(_key)
            if _val is not None and _val != 0:
                raw = _val
                break
        if not kick_off and raw is None:
            # Log timestamp fields once to identify the correct key
            ts_fields = {k: v for k, v in event.items()
                         if any(t in k.lower() for t in ("time", "start", "kick", "date"))}
            if ts_fields:
                logger.debug("Event %s timestamp fields: %s", eid, ts_fields)
        if raw is not None:
            try:
                if isinstance(raw, (int, float)):
                    kick_off = datetime.fromtimestamp(raw / 1000, tz=timezone.utc)
                else:
                    kick_off = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            except Exception:
                pass

        if kick_off is not None and kick_off <= datetime.now(tz=timezone.utc):
            return None

        league = str(
            _nested(event, "leagueName")
            or _nested(event, "tournamentName")
            or _nested(event, "competition", "name")
            or _nested(event, "league", "name")
            or event.get("leagueName", "")
        ).strip()

        return Fixture(
            event_id=eid,
            home_team=str(home).strip(),
            away_team=str(away).strip(),
            kick_off_utc=kick_off,
            league=league,
        )

    def _parse_selections(self, event: dict, event_id: str) -> None:
        markets: list[dict] = (
            event.get("markets", [])
            or event.get("oddsGroup", [])
            or event.get("odds", [])
            or event.get("marketGroups", [])
            or []
        )

        for market in markets:
            if not isinstance(market, dict):
                continue
            market_name = str(
                market.get("marketName")
                or market.get("name")
                or market.get("title")
                or market.get("type")
                or ""
            )
            market_id = str(market.get("marketId") or market.get("id") or "")
            market_specifier = str(market.get("specifier") or "")
            market_type = normalize_market_type(market_name)

            outcomes: list[dict] = (
                market.get("outcomes", [])
                or market.get("odds", [])
                or market.get("selections", [])
                or []
            )

            for outcome in outcomes:
                if not isinstance(outcome, dict):
                    continue
                outcome_id = str(outcome.get("outcomeId") or outcome.get("id") or "")
                outcome_name = str(
                    outcome.get("outcomeName")
                    or outcome.get("desc")   # SportyBet uses 'desc' for outcome display name
                    or outcome.get("name")
                    or outcome.get("label")
                    or outcome.get("type")
                    or outcome.get("code")
                    or outcome.get("id")
                    or ""
                )
                odds_raw = (
                    outcome.get("odds")
                    or outcome.get("price")
                    or outcome.get("value")
                    or outcome.get("oddsValue")
                )
                if not odds_raw:
                    continue
                try:
                    odds = float(odds_raw)
                except (ValueError, TypeError):
                    continue
                if odds < 1.0:
                    continue

                self._selections.append(
                    MarketSelection(
                        event_id=event_id,
                        market_type=market_type,
                        market_display_name=market_name,
                        selection_name=normalize_selection(market_type, outcome_name),
                        odds=odds,
                        sportybet_outcome_id=outcome_id,
                        sportybet_market_id=market_id,
                        sportybet_specifier=market_specifier,
                    )
                )

    # ------------------------------------------------------------------ #
    # Navigation (async)                                                   #
    # ------------------------------------------------------------------ #

    async def _fetch_upcoming_pages(self, page: Page, max_pages: int = 30) -> None:
        """Page through pcUpcomingEvents (100 matches per page) until all are read.

        Uses the browser's request API, which shares the page's cookies. Pages
        overlap on tournaments, so events are deduplicated in _process_response.
        """
        import time as _time
        total: int | None = None
        for num in range(1, max_pages + 1):
            url = (
                f"{_UPCOMING_BASE}&pageSize=100&pageNum={num}"
                f"&option=1&_t={int(_time.time() * 1000)}"
            )
            try:
                resp = await page.request.get(url, timeout=60_000)
                if resp.status != 200:
                    logger.warning("pcUpcomingEvents page %d returned %d", num, resp.status)
                    break
                data = await resp.json()
            except Exception as exc:
                logger.warning("pcUpcomingEvents page %d failed: %s", num, exc)
                break

            self._process_response(url, data)
            inner = data.get("data") or {}
            total = inner.get("totalNum", total)
            tournaments = inner.get("tournaments") or []
            if not any(t.get("events") for t in tournaments if isinstance(t, dict)):
                break
            if total is not None and num * 100 >= total:
                break
        logger.info("pcUpcomingEvents: %d fixtures after paging (total reported %s)", len(self._fixtures), total)

    async def _navigate_to_today(self, page: Page, bm: BrowserManager) -> None:
        # Homepage triggers liveOrPrematchEvents / importantEvents XHRs
        await page.goto(
            "https://sportybet.com/ng/",
            wait_until="domcontentloaded",
            timeout=30_000,
        )
        bm.human_delay(2000, 4000)

        # Football page triggers pcUpcomingEvents: upcoming matches grouped by
        # country and competition, which the league filter needs.
        await page.goto(
            "https://www.sportybet.com/ng/sport/football",
            wait_until="domcontentloaded",
            timeout=30_000,
        )
        bm.human_delay(4000, 6000)
        await self._fetch_upcoming_pages(page)

        for sel in _BANNER_SELECTORS:
            try:
                btn = page.locator(sel).first
                if await btn.is_visible(timeout=1500):
                    await btn.click()
                    bm.human_delay(300, 600)
                    break
            except Exception:
                pass

        # Fetch prematch events for the next 7 days
        from datetime import date as _date, timedelta as _timedelta
        for day_offset in range(7):
            date_str = (_date.today() + _timedelta(days=day_offset)).isoformat()
            endpoint = (
                f"/api/ng/factsCenter/prematchEvents"
                f"?sportId=sr:sport:1&date={date_str}&pageSize=500&page=1"
            )
            try:
                result = await page.evaluate(
                    f"async () => {{ const r = await fetch('{endpoint}'); return r.ok ? await r.json() : null; }}"
                )
                if result:
                    self._process_response(endpoint, result)
                    logger.info("Fetched fixtures for %s", date_str)
            except Exception as e:
                logger.debug("Direct fetch %s failed: %s", endpoint, e)

        # Also hit importantEvents for extended market data (prematch only)
        for endpoint in [
            "/api/ng/factsCenter/importantEvents",
        ]:
            try:
                result = await page.evaluate(
                    f"async () => {{ const r = await fetch('{endpoint}'); return r.ok ? await r.json() : null; }}"
                )
                if result:
                    self._process_response(endpoint, result)
            except Exception as e:
                logger.debug("Direct fetch %s failed: %s", endpoint, e)

        # Navigate Football > Today to trigger remaining XHRs
        for sel in _FOOTBALL_NAV:
            try:
                el = page.locator(sel).first
                if await el.is_visible(timeout=3000):
                    await el.click()
                    bm.human_delay(1000, 2000)
                    break
            except Exception:
                pass

        for sel in _TODAY_FILTER:
            try:
                el = page.locator(sel).first
                if await el.is_visible(timeout=3000):
                    await el.click()
                    bm.human_delay(1000, 2000)
                    break
            except Exception:
                pass

        for _ in range(5):
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            bm.human_delay(700, 1200)

        await asyncio.sleep(3)

    async def _load_extended_markets(self, page: Page, bm: BrowserManager) -> None:
        expand_selectors = [
            ".event-row:not(.expanded) .more-markets",
            ".match-item .expand-btn",
            "[data-markets-loaded='false']",
            ".odd-toggle",
        ]
        expanded = 0
        for sel in expand_selectors:
            try:
                elements = await page.locator(sel).all()
                for el in elements[:15]:
                    try:
                        if await el.is_visible(timeout=800):
                            await el.click()
                            bm.human_delay(200, 500)
                            expanded += 1
                    except Exception:
                        pass
            except Exception:
                pass
            if expanded:
                break

        if expanded:
            await asyncio.sleep(2)


# ------------------------------------------------------------------ #
# Helpers                                                             #
# ------------------------------------------------------------------ #

def _dig(d: dict, *keys: str) -> list:
    cur: Any = d
    for k in keys:
        if not isinstance(cur, dict):
            return []
        cur = cur.get(k)
    return cur if isinstance(cur, list) else []


def _nested(d: dict, *keys: str) -> Any:
    cur: Any = d
    for k in keys:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


_SRL_KEYWORDS = {"srl", "simulated", "virtual", "virt", "esoccer", "esports", "cyber"}


def _is_virtual(event_id: str, event: dict) -> bool:
    # SRL event IDs are abnormally long (15+ digits after the prefix)
    numeric_part = event_id.split(":")[-1]
    if len(numeric_part) > 12:
        return True
    # Check league/tournament name
    league = str(
        _nested(event, "leagueName")
        or _nested(event, "tournamentName")
        or event.get("leagueName", "")
        or event.get("tournamentName", "")
    ).lower()
    return any(kw in league for kw in _SRL_KEYWORDS)


def _team_name(event: dict, side: str) -> str:
    return str(
        event.get(f"{side}TeamName")
        or event.get(f"{side}Name")
        or (_nested(event, side, "name") or "")
        or (_nested(event, f"{side}Team", "name") or "")
        or (event.get(f"{side}Team") if isinstance(event.get(f"{side}Team"), str) else "")
        or (_nested(event, "teams", side, "name") or "")
        or ""
    )
