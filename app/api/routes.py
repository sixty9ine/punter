from __future__ import annotations
import json
import logging
from datetime import datetime, timezone
from fastapi import APIRouter
from fastapi import HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from app.models import CurateRequest, CurateResponse
from app.parser.preference_parser import parse_preferences
from app.scraper.fixture_scraper import FixtureScraper
import httpx
from app.algorithm.ticket_builder import build_tickets
from app.scraper.stats_scraper import StatsScraper
from app.algorithm.league_filter import ALL_LEAGUE_KEYS, apply_league_filter, apply_time_window, timeframe_window
from app.coupon.booking_code import get_booking_code, format_fallback
from app.history import log_tickets, recent_codes
from app.cache import FeedCache
from app import analysis_store
from app.algorithm.probability import market_breakdown
from app.scraper.event_markets import fetch_event_markets, clear_cache as clear_event_market_cache

router = APIRouter()
logger = logging.getLogger(__name__)

# Odds move during the day, so the SportyBet feed is cached in memory for 10 minutes only.
ODDS_CACHE_TTL_SECONDS = 600
_feed_cache = FeedCache(ODDS_CACHE_TTL_SECONDS)


async def _scrape_feed():
    scraper = FixtureScraper()
    return await scraper.scrape()


def _sse(status: str, message: str = "", result=None) -> str:
    payload: dict = {"status": status, "message": message}
    if result is not None:
        payload["result"] = result
    return f"data: {json.dumps(payload)}\n\n"


@router.post("/api/curate")
async def curate(body: CurateRequest):
    if body.preferences and body.preferences.leagues is not None:
        unknown = set(body.preferences.leagues) - ALL_LEAGUE_KEYS
        if unknown:
            raise HTTPException(status_code=422, detail=f"Unknown leagues: {sorted(unknown)}")

    async def gen():
        warnings: list[str] = []

        try:
            if body.preferences is not None:
                # Slider UI: structured input, parser not needed.
                prefs = body.preferences.to_prefs()
            else:
                # Prose fallback (Claude parser, then regex).
                yield _sse("parsing", "Parsing your preferences…")
                prefs = parse_preferences(body.text)
            market_names = ", ".join(prefs.preferred_markets) or "any market"
            yield _sse(
                "parsed",
                f"{market_names} · "
                f"odds {prefs.min_total_odds}–{prefs.max_total_odds}",
            )

            yield _sse("scraping", "Opening SportyBet, loading match fixtures…")
            (fixtures, selections), from_cache = await _feed_cache.get(
                _scrape_feed, accept=lambda r: bool(r[0])
            )
            fixtures, selections = list(fixtures), list(selections)
            if from_cache:
                age_min = int((_feed_cache.age_seconds() or 0) // 60)
                warnings.append(
                    f"Odds reused from a SportyBet scrape {age_min} min ago (refreshes after {ODDS_CACHE_TTL_SECONDS // 60} min)."
                )

            if not fixtures:
                yield _sse(
                    "error",
                    "No fixtures found. SportyBet may have blocked the browser — "
                    "try setting HEADLESS=false in .env and re-running.",
                )
                return

            # Time window (slider only): Friday-based, Lagos time (or from today if enabled).
            slider = body.preferences
            if slider is not None and slider.timeframe:
                start, end, tf_label = timeframe_window(
                    slider.timeframe, include_today=slider.include_today
                )
                fixtures, dropped = apply_time_window(fixtures, start, end)
                warnings.append(f"{tf_label}: {len(fixtures)} fixtures in window, {dropped} outside it.")

            # League picker (slider) or default core leagues (prose path).
            selected = set(slider.leagues) if slider is not None and slider.leagues is not None else None
            async with httpx.AsyncClient(timeout=15) as lf_client:
                include_cups = bool(slider is not None and slider.include_cups)
                fixtures, lf_report = await apply_league_filter(
                    fixtures, lf_client, selected, include_cups=include_cups
                )
            warnings.extend(lf_report.warnings)
            kept_ids = {f.event_id for f in fixtures}
            selections = [s for s in selections if s.event_id in kept_ids]

            if not fixtures:
                yield _sse(
                    "error",
                    "No fixtures match your leagues and timeframe. Try more leagues or a longer timeframe.",
                )
                return

            # Goal-sequence markets (3 in a row, lead by 3) come from per-match event pages.
            extra, failed_events = await fetch_event_markets([f.event_id for f in fixtures])
            selections.extend(extra)
            if failed_events:
                warnings.append(
                    f"Could not load goal-sequence markets for {len(failed_events)} fixtures; "
                    "3 in a row and lead by 3 were skipped for those."
                )

            yield _sse("analyzing", f"Found {len(fixtures)} fixtures. Analysing historical form…")
            try:
                async with httpx.AsyncClient(timeout=15) as stats_client:
                    stats_scraper = StatsScraper()
                    fixture_stats = await stats_scraper.get_all_fixture_stats(fixtures, stats_client)
            except Exception as stats_exc:
                # Never build picks without the analysis: they would rest on preferences alone.
                logger.exception("Stats analysis failed")
                yield _sse("error", f"Stats analysis failed, so no picks were built: {stats_exc}")
                return
            analysed = sum(1 for st in fixture_stats.values() if st.hit_rates)
            warnings.append(f"Analysis found history for {analysed} of {len(fixtures)} fixtures.")

            yield _sse("building", "Building your ticket…")
            tickets, build_warnings = build_tickets(fixtures, selections, prefs, fixture_stats=fixture_stats)
            warnings.extend(build_warnings)

            if not tickets:
                yield _sse("error", build_warnings[0] if build_warnings else "Could not build a valid ticket.")
                return

            yield _sse("booking", "Generating booking code(s)…")
            for ticket in tickets:
                code = await get_booking_code(ticket)
                if code:
                    ticket.booking_code = code
                else:
                    ticket.fallback_text = format_fallback(ticket)
                    warnings.append("Booking code automation failed — use the manual list.")

            log_tickets(tickets, prefs, fixture_count=len(fixtures))

            # Keep the analysis that produced each pick, so the coupon can show why.
            for ticket in tickets:
                for leg in ticket.legs:
                    stats = fixture_stats.get(leg.fixture.event_id)
                    if stats is None:
                        continue
                    leg.analysis_id = analysis_store.put({
                        "fixture": leg.fixture.model_dump(mode="json"),
                        "selection": leg.selection.model_dump(mode="json"),
                        "stats": stats,
                    })

            response = CurateResponse(
                preferences=prefs,
                tickets=tickets,
                scrape_timestamp=datetime.now(tz=timezone.utc),
                warnings=warnings,
                fixture_count=len(fixtures),
                fixtures=fixtures,
            )
            yield _sse("done", result=response.model_dump(mode="json"))

        except Exception as exc:
            logger.exception("Curate error")
            yield _sse("error", f"Unexpected error: {exc}")

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/api/odds/refresh")
async def refresh_odds():
    """Clear the cached SportyBet feed and per-match prices, so the next Build fetches fresh odds.

    Team history and goal-order caches are not cleared: they hold finished matches, not odds.
    """
    _feed_cache.clear()
    cleared_matches = clear_event_market_cache()
    logger.info("Odds cache cleared: feed and %d per-match price sets", cleared_matches)
    return JSONResponse({"status": "ok", "cleared_match_prices": cleared_matches})


@router.get("/api/analysis/{analysis_id}")
async def leg_analysis(analysis_id: str):
    record = analysis_store.get(analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Analysis expired or not found. Generate the coupon again.")
    fixture = record["fixture"]
    selection = record["selection"]
    breakdown = market_breakdown(
        record["stats"],
        selection["market_type"],
        selection["selection_name"],
        fixture["home_team"],
        fixture["away_team"],
    )
    return JSONResponse({
        "fixture": fixture,
        "selection": selection,
        "breakdown": breakdown,  # None when the stats model doesn't cover this market
    })


@router.get("/api/fixtures")
async def cached_fixtures():
    """Return fixtures currently held in the in-memory feed cache (no new scrape)."""
    cached = getattr(_feed_cache, "_value", None)
    if not cached:
        return JSONResponse({"fixtures": [], "fixture_count": 0, "age_seconds": None})
    fixtures, _ = cached
    return JSONResponse({
        "fixtures": [f.model_dump(mode="json") for f in fixtures],
        "fixture_count": len(fixtures),
        "age_seconds": int(_feed_cache.age_seconds() or 0),
    })


@router.get("/api/codes")
async def get_recent_codes(limit: int = 10):
    """Return the most recent generated SportyBet booking codes for the homepage."""
    safe_limit = max(1, min(50, limit))
    codes = recent_codes(limit=safe_limit)
    return JSONResponse({"codes": codes, "count": len(codes)})


@router.get("/api/health")
async def health():
    return JSONResponse({"status": "ok"})
