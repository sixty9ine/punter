from __future__ import annotations
import asyncio
import difflib
import logging
import re
from pathlib import Path
from typing import Optional
import httpx
from app.models import Fixture, FixtureStats, MatchResult
from app.algorithm.probability import calculate_hit_rates
from app.algorithm.names import normalise as _normalise
from app.cache import DiskTTLCache
from app.scraper.livescore import attach_goal_sequences

# Team history and competition team lists change only when matches finish,
# so they are cached on disk for 12 hours. Set to 0 to disable.
STATS_CACHE_TTL_SECONDS = 12 * 3600
_STATS_CACHE = DiskTTLCache(
    Path(__file__).resolve().parent.parent.parent / "data" / "cache" / "stats.json",
    ttl_seconds=STATS_CACHE_TTL_SECONDS,
)

logger = logging.getLogger(__name__)

_COMP_API = "https://prod-cdn-public-api.lsmedia1.com/v1/api/app/competition/{comp_id}/details-w/-5?locale=en"
_TEAM_API = "https://prod-cdn-team-api.lsmedia1.com/v1/api/app/team/{team_id}/details?locale=en"




def _fuzzy_match(name: str, candidates: dict[str, str]) -> Optional[str]:
    norm = _normalise(name)
    norm = _TEAM_ALIASES.get(norm, norm)
    if norm in candidates:
        return candidates[norm]
    # Try without normalisation too
    lower = name.lower()
    if lower in candidates:
        return candidates[lower]
    matches = difflib.get_close_matches(norm, list(candidates.keys()), n=1, cutoff=0.6)
    if matches:
        return candidates[matches[0]]
    # Fallback: substring containment
    for cand_norm, team_id in candidates.items():
        if norm in cand_norm or cand_norm in norm:
            return team_id
    return None


def _is_cup(league: str) -> bool:
    from app.algorithm.league_filter import classify
    rule = classify(league)
    return rule is not None and rule.tier == "cup"


def _find_comp_id(league: str) -> Optional[int]:
    from app.algorithm.league_filter import classify
    rule = classify(league)
    return rule.comp_id if rule else None


def _parse_team_history(data: dict) -> list[MatchResult]:
    results: list[MatchResult] = []
    stages = data.get("Stages") or []
    for stage in stages:
        if not isinstance(stage, dict):
            continue
        events = stage.get("Events") or []
        for ev in events:
            if not isinstance(ev, dict):
                continue
            if ev.get("Eps") != "FT":
                continue
            t1_list = ev.get("T1") or []
            t2_list = ev.get("T2") or []
            if not t1_list or not t2_list:
                continue
            home_name = (t1_list[0] if isinstance(t1_list[0], str) else t1_list[0].get("Nm", "")) if t1_list else ""
            away_name = (t2_list[0] if isinstance(t2_list[0], str) else t2_list[0].get("Nm", "")) if t2_list else ""
            tr1 = ev.get("Tr1") or ev.get("Tr1OR") or ""
            tr2 = ev.get("Tr2") or ev.get("Tr2OR") or ""
            try:
                home_goals = int(str(tr1).split(":")[0]) if ":" in str(tr1) else int(tr1)
                away_goals = int(str(tr2).split(":")[0]) if ":" in str(tr2) else int(tr2)
            except (ValueError, TypeError):
                continue
            date_str = str(ev.get("Esd", ""))
            home_id = str(t1_list[0].get("ID", "")) if isinstance(t1_list[0], dict) else ""
            away_id = str(t2_list[0].get("ID", "")) if isinstance(t2_list[0], dict) else ""
            results.append(MatchResult(
                home_team=home_name,
                away_team=away_name,
                home_goals=home_goals,
                away_goals=away_goals,
                date_str=date_str,
                home_id=home_id,
                away_id=away_id,
                kickoff=date_str,
            ))
    return results


_COMP_TEAMS_API = "https://prod-cdn-public-api.lsmedia1.com/v1/api/app/competition/{comp_id}/teams?locale=en"

# Common short names used on SportyBet that differ from the stats source's names.
_TEAM_ALIASES: dict[str, str] = {
    "man utd": "manchester united",
    "man city": "manchester city",
    "spurs": "tottenham hotspur",
    "wolves": "wolverhampton wanderers",
    "newcastle": "newcastle united",
    "inter": "inter milan",
    "atletico madrid": "atletico de madrid",
    "heart of midlothian": "hearts",
    "psg": "paris saint germain",
    "paris sg": "paris saint germain",
}


async def _fetch_comp_teams(comp_id: int, client: httpx.AsyncClient) -> dict[str, str]:
    key = f"comp_teams:{comp_id}"
    cached = _STATS_CACHE.get(key)
    if cached:
        return cached
    teams = await _fetch_comp_teams_live(comp_id, client)
    if teams:  # never cache a failed or empty lookup
        _STATS_CACHE.set(key, teams)
    return teams


async def _fetch_comp_teams_live(comp_id: int, client: httpx.AsyncClient) -> dict[str, str]:
    teams: dict[str, str] = {}

    # Full team list: competition/{id}/teams → Teams[].{ID, Nm}
    try:
        resp = await client.get(_COMP_TEAMS_API.format(comp_id=comp_id), timeout=10)
        resp.raise_for_status()
        for t in resp.json().get("Teams") or []:
            if isinstance(t, dict) and t.get("Nm") and t.get("ID"):
                teams[_normalise(t["Nm"])] = str(t["ID"])
                teams[t["Nm"].lower()] = str(t["ID"])
    except Exception as e:
        logger.warning("Failed to fetch comp %d team list: %s", comp_id, e)

    url = _COMP_API.format(comp_id=comp_id)
    try:
        resp = await client.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.warning("Failed to fetch comp %d teams: %s", comp_id, e)
        return teams


    # Standings table lists every team with its ID (Tables[].team[].Tid / Tnm).
    for table in data.get("Tables") or []:
        if not isinstance(table, dict):
            continue
        for t in table.get("team") or []:
            if not isinstance(t, dict):
                continue
            name = t.get("Tnm") or ""
            tid = str(t.get("Tid") or "")
            if name and tid:
                teams[_normalise(name)] = tid
                teams[name.lower()] = tid

    # Fallback: Stages → Teams / Participants (not present in current responses)
    stages = data.get("Stages") or []
    for stage in stages:
        if not isinstance(stage, dict):
            continue
        teams_list = stage.get("Teams") or stage.get("Participants") or []
        for t in teams_list:
            if not isinstance(t, dict):
                continue
            name = t.get("Nm") or t.get("name") or ""
            tid = str(t.get("ID") or t.get("id") or "")
            if name and tid:
                teams[_normalise(name)] = tid
                teams[name.lower()] = tid
    return teams


async def _fetch_team_history(team_id: str, client: httpx.AsyncClient) -> list[MatchResult]:
    key = f"team_history_v2:{team_id}"
    cached = _STATS_CACHE.get(key)
    if cached:
        return [MatchResult(**m) for m in cached]
    matches = await _fetch_team_history_live(team_id, client)
    if matches:  # never cache a failed or empty lookup
        _STATS_CACHE.set(key, [m.model_dump(mode="json") for m in matches])
    return matches


async def _fetch_team_history_live(team_id: str, client: httpx.AsyncClient) -> list[MatchResult]:
    url = _TEAM_API.format(team_id=team_id)
    try:
        resp = await client.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.warning("Failed to fetch team %s history: %s", team_id, e)
        return []
    return _parse_team_history(data)


class StatsScraper:
    def __init__(self) -> None:
        self._comp_teams_cache: dict[int, dict[str, str]] = {}
        self._team_history_cache: dict[str, list[MatchResult]] = {}

    async def get_all_fixture_stats(
        self,
        fixtures: list[Fixture],
        client: httpx.AsyncClient,
    ) -> dict[str, FixtureStats]:
        # Phase 1: resolve competition IDs per league
        league_to_comp: dict[str, Optional[int]] = {}
        for f in fixtures:
            if f.league not in league_to_comp:
                league_to_comp[f.league] = _find_comp_id(f.league)

        # Cup fixtures have no league table of their own. Their teams are looked up in the
        # team lists of every covered league, so a cup tie gets history when both sides play
        # in one of those leagues.
        cup_fixtures = [f for f in fixtures if _is_cup(f.league)]
        comp_ids_needed = {cid for cid in league_to_comp.values() if cid is not None}
        if cup_fixtures:
            from app.algorithm.league_filter import RULES
            comp_ids_needed |= {r.comp_id for r in RULES if r.comp_id is not None}

        # Phase 2: fetch competition team lists (deduplicated)
        for comp_id in comp_ids_needed:
            if comp_id not in self._comp_teams_cache:
                self._comp_teams_cache[comp_id] = await _fetch_comp_teams(comp_id, client)

        # Phase 3: resolve team IDs per fixture
        cup_teams: dict[str, str] = {}
        for comp_teams in self._comp_teams_cache.values():
            cup_teams.update(comp_teams)
        fixture_team_ids: dict[str, tuple[Optional[str], Optional[str]]] = {}
        for f in fixtures:
            if _is_cup(f.league):
                teams = cup_teams
            else:
                comp_id = league_to_comp.get(f.league)
                if comp_id is None:
                    fixture_team_ids[f.event_id] = (None, None)
                    continue
                teams = self._comp_teams_cache.get(comp_id, {})
            home_id = _fuzzy_match(f.home_team, teams)
            away_id = _fuzzy_match(f.away_team, teams)
            fixture_team_ids[f.event_id] = (home_id, away_id)
            if home_id is None:
                logger.warning("Could not resolve team ID for %s in %s", f.home_team, f.league)
            if away_id is None:
                logger.warning("Could not resolve team ID for %s in %s", f.away_team, f.league)

        # Phase 4: fetch team histories (parallelised, capped at 10 concurrent)
        all_team_ids = set()
        for home_id, away_id in fixture_team_ids.values():
            if home_id:
                all_team_ids.add(home_id)
            if away_id:
                all_team_ids.add(away_id)
        uncached = [tid for tid in all_team_ids if tid not in self._team_history_cache]

        semaphore = asyncio.Semaphore(10)

        async def fetch_with_sem(team_id: str) -> None:
            async with semaphore:
                self._team_history_cache[team_id] = await _fetch_team_history(team_id, client)

        if uncached:
            await asyncio.gather(*[fetch_with_sem(tid) for tid in uncached])

        # Phase 5: samples per fixture (last 10 form, last 10 H2H)
        samples: dict[str, tuple[list[MatchResult], list[MatchResult], list[MatchResult]]] = {}
        for f in fixtures:
            home_id, away_id = fixture_team_ids.get(f.event_id, (None, None))
            if home_id is None or away_id is None:
                continue
            all_home = self._team_history_cache.get(home_id, [])
            all_away = self._team_history_cache.get(away_id, [])
            samples[f.event_id] = (
                _last_n(all_home, f.home_team, 10),
                _last_n(all_away, f.away_team, 10),
                _find_h2h(all_home, f.home_team, f.away_team, 10),
            )

        # Phase 6: goal order for every sampled match (livescore). Cached after first fetch.
        sampled = [m for trio in samples.values() for group in trio for m in group]
        goal_counts = await attach_goal_sequences(sampled) if sampled else {}
        logger.info("Goal order: %s", goal_counts)

        # Phase 7: build FixtureStats per fixture
        resolved = 0
        result: dict[str, FixtureStats] = {}
        for f in fixtures:
            if f.event_id not in samples:
                result[f.event_id] = FixtureStats()
                continue
            home_form, away_form, h2h = samples[f.event_id]

            stats = FixtureStats(
                home_form=home_form,
                away_form=away_form,
                h2h=h2h,
                home_sample_low=len(home_form) < 5,
                away_sample_low=len(away_form) < 5,
                h2h_sample_low=len(h2h) < 5,
            )
            stats.hit_rates, stats.qualified = calculate_hit_rates(
                home_form=home_form,
                away_form=away_form,
                h2h=h2h,
                home_team=f.home_team,
                away_team=f.away_team,
            )
            result[f.event_id] = stats
            resolved += 1

        logger.info(
            "StatsScraper: resolved %d of %d fixtures",
            resolved, len(fixtures),
        )
        return result


def _newest_first(matches: list[MatchResult]) -> list[MatchResult]:
    return sorted(matches, key=lambda m: m.date_str or "", reverse=True)


def _last_n(history: list[MatchResult], team_name: str, n: int) -> list[MatchResult]:
    norm = _normalise(team_name)
    matches = [
        m for m in _newest_first(history)
        if _normalise(m.home_team) == norm or _normalise(m.away_team) == norm
    ]
    return matches[:n]


def _find_h2h(
    home_history: list[MatchResult],
    home_team: str,
    away_team: str,
    n: int,
) -> list[MatchResult]:
    h_norm = _normalise(home_team)
    a_norm = _normalise(away_team)
    h2h = []
    for m in _newest_first(home_history):
        m_home = _normalise(m.home_team)
        m_away = _normalise(m.away_team)
        pair = {m_home, m_away}
        if h_norm in pair and a_norm in pair:
            h2h.append(m)
        if len(h2h) >= n:
            break
    return h2h
