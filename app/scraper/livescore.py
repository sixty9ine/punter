"""Goal order for finished matches, from livescore.com (the stats source named in CLAUDE.md).

Two steps:
1. Mapping. A stats-API match is found in livescore's day list by kick-off date and the
   two team IDs. The stats API and livescore use the same team IDs (checked for Hull City
   2871 and Tottenham Hotspur 3339).
2. Goal order. The match page embeds its incident list in __NEXT_DATA__. Each goal has a
   minute and the running score, so the scoring side is the side whose score went up.

Caches: day lists for a day, goal sequences for a year (finished matches don't change).
"""
from __future__ import annotations
import asyncio
import json
import logging
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import httpx

from app.cache import DiskTTLCache
from app.models import GoalEvent, MatchResult

logger = logging.getLogger(__name__)

_CACHE_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "cache"
_DAYS = DiskTTLCache(_CACHE_DIR / "livescore_days.json", ttl_seconds=24 * 3600)
_GOALS = DiskTTLCache(_CACHE_DIR / "livescore_goals.json", ttl_seconds=365 * 24 * 3600)

DAY_API = "https://prod-public-api.livescore.com/v1/api/app/date/soccer/{day}/0?locale=en"
MATCH_PAGE = "https://www.livescore.com/en/football/england/premier-league/x/{lid}/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.9",
    "Referer": "https://www.livescore.com/",
}
CONCURRENCY = 3  # be polite to livescore

_NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
_MINUTE = re.compile(r"^(\d+)(?:\+(\d+))?$")
_GOAL_TYPE_PREFIXES = ("FootballGoal", "FootballOwnGoal")


def _minute(label: str) -> Optional[tuple[float, bool]]:
    """'67' -> (67.0, False); '90+3' -> (90.03, False); '105' -> (105.0, True) (extra time)."""
    m = _MINUTE.match(label.strip().replace(" ", ""))
    if not m:
        return None
    base, extra = int(m.group(1)), m.group(2)
    if extra is not None:
        return base + int(extra) / 100, False
    return float(base), base > 90


def parse_goal_events(incs: dict) -> Optional[list[GoalEvent]]:
    """Goal sequence in regulation time from an incidents dict. None if it can't be read reliably."""
    items: set[tuple[float, int, int]] = set()  # (minute, home_score, away_score)
    for section in incs.values():
        if not isinstance(section, dict):
            continue
        for label, entries in section.items():
            parsed = _minute(str(label))
            if parsed is None:
                return None
            minute, is_extra_time = parsed
            for entry in entries or []:
                if not isinstance(entry, dict):
                    continue
                for side_key in ("HOME", "AWAY"):
                    for ev in entry.get(side_key) or []:
                        event_type = str(ev.get("type") or "")
                        if not event_type.startswith(_GOAL_TYPE_PREFIXES) or "Miss" in event_type:
                            continue  # misses (FootballGoalMiss, FootballGoalPenMiss) are not goals
                        score = ev.get("score")
                        if not isinstance(score, dict):
                            return None  # a goal with no running score can't be ordered
                        if is_extra_time:
                            continue  # regulation only, to match full-time settlement
                        items.add((minute, int(score["home"]), int(score["away"])))

    sequence: list[GoalEvent] = []
    prev_home = prev_away = 0
    for minute, home, away in sorted(items):
        if home == prev_home + 1 and away == prev_away:
            side = "home"
        elif away == prev_away + 1 and home == prev_home:
            side = "away"
        else:
            return None  # score jumped by more than one goal or moved both ways: unreliable
        sequence.append(GoalEvent(minute=minute, side=side))
        prev_home, prev_away = home, away
    return sequence


def _find_incs(node) -> Optional[dict]:
    if isinstance(node, dict):
        if "incs" in node and isinstance(node["incs"], dict):
            return node["incs"]
        for value in node.values():
            found = _find_incs(value)
            if found is not None:
                return found
    elif isinstance(node, list):
        for value in node:
            found = _find_incs(value)
            if found is not None:
                return found
    return None


def parse_day_events(payload: dict) -> list[dict]:
    """Compact list of every event in a livescore day response."""
    out: list[dict] = []
    for stage in payload.get("Stages") or []:
        for ev in stage.get("Events") or []:
            t1 = ev.get("T1") or []
            t2 = ev.get("T2") or []
            if not t1 or not t2 or not isinstance(t1[0], dict) or not isinstance(t2[0], dict):
                continue
            out.append({
                "lid": str(ev.get("Eid", "")),
                "home": str(t1[0].get("ID", "")),
                "away": str(t2[0].get("ID", "")),
                "status": str(ev.get("Eps", "")),
                "kickoff": str(ev.get("Esd", "")),
            })
    return out


async def _day_events(day: str, client: httpx.AsyncClient) -> Optional[list[dict]]:
    cached = _DAYS.get(day)
    if cached is not None:
        return cached
    try:
        resp = await client.get(DAY_API.format(day=day), timeout=20)
        resp.raise_for_status()
        events = parse_day_events(resp.json())
    except Exception as exc:
        logger.warning("livescore day %s failed: %s", day, exc)
        return None
    _DAYS.set(day, events)
    return events


async def find_livescore_id(match: MatchResult, client: httpx.AsyncClient) -> Optional[str]:
    if not match.home_id or not match.away_id or len(match.kickoff) < 8:
        return None
    base = datetime.strptime(match.kickoff[:8], "%Y%m%d")
    wanted = {match.home_id, match.away_id}
    # Check the kick-off day first, then the days either side (time-zone edge cases).
    for delta in (0, -1, 1):
        day = (base + timedelta(days=delta)).strftime("%Y%m%d")
        events = await _day_events(day, client)
        if not events:
            continue
        for ev in events:
            if ev["status"] == "FT" and {ev["home"], ev["away"]} == wanted:
                return ev["lid"]
    return None


async def fetch_goal_sequence(livescore_id: str, client: httpx.AsyncClient) -> Optional[list[GoalEvent]]:
    cached = _GOALS.get(livescore_id)
    if cached is not None:
        return [GoalEvent(**g) for g in cached]
    try:
        resp = await client.get(MATCH_PAGE.format(lid=livescore_id), timeout=20)
        resp.raise_for_status()
        m = _NEXT_DATA.search(resp.text)
        if not m:
            return None
        incs = _find_incs(json.loads(m.group(1)))
        if incs is None:
            return None
        sequence = parse_goal_events(incs)
    except Exception as exc:
        logger.warning("livescore match %s failed: %s", livescore_id, exc)
        return None
    if sequence is None:
        return None
    _GOALS.set(livescore_id, [g.model_dump() for g in sequence])
    return sequence


async def attach_goal_sequences(matches: list[MatchResult]) -> dict[str, int]:
    """Fill `goals` on each match in place. Matches that can't be mapped or read keep goals=None.

    Duplicate matches (the same game appears in several teams' histories) are fetched once.
    """
    groups: dict[tuple[str, str, str], list[MatchResult]] = {}
    for m in matches:
        if m.goals is not None:
            continue
        groups.setdefault((m.home_id, m.away_id, m.kickoff), []).append(m)

    counts = {"matches": len(groups), "mapped": 0, "with_goals": 0}
    sem = asyncio.Semaphore(CONCURRENCY)

    async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True) as client:
        async def one(key: tuple[str, str, str], group: list[MatchResult]) -> None:
            async with sem:
                lid = await find_livescore_id(group[0], client)
                if lid is None:
                    return
                counts["mapped"] += 1
                seq = await fetch_goal_sequence(lid, client)
                if seq is None:
                    return
                counts["with_goals"] += 1
                for m in group:
                    m.goals = seq

        await asyncio.gather(*(one(k, g) for k, g in groups.items()))
    return counts
