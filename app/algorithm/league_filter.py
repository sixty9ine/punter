"""League filter: keeps only fixtures from the leagues in CLAUDE.md.

Core leagues: every fixture is kept.
Extra leagues (Croatia HNL, Greece Super League, Russia Premier League):
kept only when one team is in the top 4 of its table. The table needs a
competition ID, and the extras have none yet, so their fixtures are
excluded with a warning.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional

import httpx

from app.models import Fixture

logger = logging.getLogger(__name__)

_COMP_DETAILS = "https://prod-cdn-public-api.lsmedia1.com/v1/api/app/competition/{comp_id}/details-w/-5?locale=en"


@dataclass(frozen=True)
class LeagueRule:
    key: str                       # stable id used by the slider's league picker
    name: str
    tier: str                      # "core" or "extra"
    must: tuple[str, ...] = ()     # all must appear in the league label
    any_of: tuple[str, ...] = ()   # at least one must appear (if given)
    never: tuple[str, ...] = ()    # none may appear (as whole words)
    comp_id: Optional[int] = None  # competition ID for standings (lsmedia)
    any_of_country: tuple[str, ...] = ()  # if given, at least one country word must appear


RULES: tuple[LeagueRule, ...] = (
    LeagueRule("uefa_cl", "UEFA Champions League", "core", must=("champions league",),
               never=("afc", "caf", "concacaf", "conmebol", "women", "u19", "u21", "youth"), comp_id=60),
    LeagueRule("uefa_el", "UEFA Europa League", "core", must=("europa league",),
               never=("women", "u19", "u21", "youth"), comp_id=None),
    LeagueRule("uefa_ecl", "UEFA Conference League", "core", must=("conference league",),
               never=("women", "u19", "u21", "youth"), comp_id=None),
    LeagueRule("epl", "England Premier League", "core", must=("premier league",),
               any_of=("england",), never=("2", "3", "russia"), comp_id=65),
    LeagueRule("championship", "England Championship", "core", must=("championship",),
               any_of=("england",), never=("women", "scotland", "scottish", "u19", "u21", "u23"), comp_id=None),
    LeagueRule("la_liga", "Spain La Liga", "core", must=(), any_of=("la liga", "laliga"),
               never=("2", "segunda", "hypermotion"), comp_id=75),
    LeagueRule("la_liga_2", "Spain La Liga 2", "core", must=(), any_of=("laliga 2", "la liga 2", "segunda division", "hypermotion"),
               any_of_country=("spain", "espana"), never=("women", "b"), comp_id=None),
    LeagueRule("serie_a", "Italy Serie A", "core", must=("serie a",), any_of=("italy", "italia"),
               never=("2", "b"), comp_id=77),
    LeagueRule("serie_b", "Italy Serie B", "core", must=("serie b",), any_of=("italy", "italia"),
               never=("women",), comp_id=None),
    LeagueRule("bundesliga", "Germany Bundesliga", "core", must=("bundesliga",), any_of=("germany", "deutschland"),
               never=("2", "3", "austria", "zweite"), comp_id=67),
    LeagueRule("bundesliga_2", "Germany 2. Bundesliga", "core", must=("bundesliga",), any_of=("germany", "deutschland"),
               never=("austria", "women", "3"), comp_id=None),
    LeagueRule("ligue_1", "France Ligue 1", "core", must=("ligue 1",), any_of=("france",), never=("2", "3",), comp_id=68),
    LeagueRule("ligue_2", "France Ligue 2", "core", must=("ligue 2",), any_of=("france",), never=("women",), comp_id=None),
    LeagueRule("eredivisie", "Netherlands Eredivisie", "core", must=("eredivisie",), comp_id=64),
    LeagueRule("liga_portugal", "Portugal Liga Portugal", "core", must=(), any_of=("liga portugal", "primeira liga"),
               never=("2", "3", "4", "segunda", "terceira"), comp_id=79),
    LeagueRule("scottish", "Scotland Premiership", "core", must=("premiership",), any_of=("scotland", "scottish"),
               never=("nifl", "northern ireland"), comp_id=69),
    LeagueRule("saudi", "Saudi Pro League", "core", must=(), any_of=("saudi pro league", "saudi professional league"),
               never=("2", "women"), comp_id=None),
    LeagueRule("super_lig", "Turkey Super Lig", "core", must=(), any_of=("super lig",), never=("2", "3",), comp_id=1136),
    LeagueRule("belgian_pro", "Belgium Pro League", "core", must=(), any_of=("pro league", "jupiler pro league"),
               any_of_country=("belgium", "belgian"), never=("2", "women"), comp_id=None),
    LeagueRule("npfl", "Nigeria NPFL", "core", must=(), any_of=("npfl", "nigeria premier", "nigeria professional"),
               any_of_country=("nigeria",), never=("women",), comp_id=None),
    LeagueRule("v_league", "Vietnam V-League 1", "core", must=(), any_of=("v-league", "v.league", "v league"),
               any_of_country=("vietnam",), never=("2", "women"), comp_id=None),
    LeagueRule("azadegan", "Iran Azadegan League", "core", must=(), any_of=("azadegan",),
               never=("women",), comp_id=None),
    LeagueRule("thai_l1", "Thailand Thai League 1", "core", must=(), any_of=("thai league",),
               any_of_country=("thailand",), never=("2", "3", "women"), comp_id=None),
    # Extras: top-4 check only
    LeagueRule("others", "Croatia HNL", "extra", must=(), any_of=("hnl", "prva liga", "croatia"),
               never=("2", "cup")),
    LeagueRule("others", "Greece Super League", "extra", must=("super league",), any_of=("greece", "greek"),
               never=("2", "switzerland", "swiss")),
    LeagueRule("others", "Russia Premier League", "extra", must=("premier league",), any_of=("russia", "russian"),
               never=("2",)),
    # Cup competitions: only included when the user turns on "include cup fixtures".
    # Cups have no league table, so their teams are matched against the league team lists.
    LeagueRule("cup_europa", "UEFA Europa League", "cup", must=("europa league",), never=("women", "u19", "u21", "youth")),
    LeagueRule("cup_conference", "UEFA Conference League", "cup", must=("conference league",),
               never=("women", "u19", "u21", "youth")),
    LeagueRule("cup_fa", "England FA Cup", "cup", must=("fa cup",), any_of=("england",), never=("women", "trophy")),
    LeagueRule("cup_efl", "England EFL Cup", "cup", any_of=("efl cup", "carabao cup"), any_of_country=("england",),
               never=("women", "trophy")),
    # "Copa de SM La Reina" is the women's cup, so it is deliberately not matched here.
    LeagueRule("cup_copa_rey", "Spain Copa del Rey", "cup", any_of=("copa del rey",),
               never=("women", "reina", "super", "supercopa")),
    LeagueRule("cup_dfb", "Germany DFB-Pokal", "cup", any_of=("dfb pokal", "dfb-pokal"), never=("women", "frauen")),
    LeagueRule("cup_coppa", "Italy Coppa Italia", "cup", any_of=("coppa italia",), never=("women", "super")),
    LeagueRule("cup_coupe", "France Coupe de France", "cup", any_of=("coupe de france",), never=("women", "feminine")),
    LeagueRule("cup_knvb", "Netherlands KNVB Beker", "cup", any_of=("knvb beker", "knvb cup"), never=("women", "vrouwen")),
    LeagueRule("cup_taca", "Portugal Taça de Portugal", "cup", any_of=("taca de portugal", "taca portugal"),
               never=("women", "feminina")),
    LeagueRule("cup_scot", "Scotland Scottish Cup", "cup", any_of=("scottish cup",), never=("women", "league cup")),
    LeagueRule("cup_scot_lc", "Scotland League Cup", "cup", any_of=("scottish league cup",),
               never=("women",)),
    LeagueRule("cup_turkey", "Turkey Cup", "cup", any_of=("turkiye kupasi", "turkish cup", "turkey cup"),
               never=("women", "amateur")),
)


def _norm_label(label: str) -> str:
    """Lowercase, strip accents (Süper → super) and collapse spaces."""
    s = unicodedata.normalize("NFKD", label)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.lower()).strip()


def _has_word(s: str, term: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", s) is not None


# CLAUDE.md: no women's, youth or reserve matches, whatever the league.
_GLOBAL_NEVER = ("women", "womens", "u17", "u19", "u20", "u21", "u23", "youth", "reserve", "reserves",
                 "amateur", "non league", "non-league")


def classify(league: str) -> Optional[LeagueRule]:
    """Return the matching rule for a league label, or None if it's not on the list."""
    s = _norm_label(league or "")
    if not s or any(_has_word(s, t) for t in _GLOBAL_NEVER):
        return None
    for rule in RULES:
        if not all(_has_word(s, t) for t in rule.must):
            continue
        if rule.any_of and not any(_has_word(s, t) for t in rule.any_of):
            continue
        if rule.any_of_country and not any(_has_word(s, t) for t in rule.any_of_country):
            continue
        if any(_has_word(s, t) for t in rule.never):
            continue
        return rule
    return None


def _is_women_team(name: str) -> bool:
    """SportyBet marks women's teams with a trailing ' W' or the word Women/Femenino."""
    n = _norm_label(name)
    return n.endswith(" w") or _has_word(n, "women") or _has_word(n, "femenino") or _has_word(n, "feminine")


def _norm_team(name: str) -> str:
    from app.algorithm.names import normalise
    return normalise(name)


async def _top4(comp_id: int, client: httpx.AsyncClient, cache: dict[int, set[str]]) -> set[str]:
    if comp_id in cache:
        return cache[comp_id]
    names: set[str] = set()
    try:
        resp = await client.get(_COMP_DETAILS.format(comp_id=comp_id), timeout=10)
        resp.raise_for_status()
        tables = resp.json().get("Tables") or []
        for table in tables[:1]:
            for row in table.get("team") or []:
                if isinstance(row, dict) and int(row.get("rnk", 99)) <= 4:
                    names.add(_norm_team(str(row.get("Tnm", ""))))
    except Exception as exc:
        logger.warning("League filter: could not load standings for comp %s: %s", comp_id, exc)
    cache[comp_id] = names
    return names


def _in_set(team: str, names: set[str]) -> bool:
    t = _norm_team(team)
    return any(t == n or (n and (n in t or t in n)) for n in names)


# ── League groups for the picker dropdown ─────────────────────────
LEAGUE_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("European Competitions", ("uefa_cl", "uefa_el", "uefa_ecl")),
    ("Top European Leagues", ("epl", "la_liga", "serie_a", "bundesliga", "ligue_1",
                              "eredivisie", "liga_portugal", "scottish", "super_lig", "belgian_pro")),
    ("Second Tiers", ("championship", "la_liga_2", "serie_b", "bundesliga_2", "ligue_2")),
    ("International & Rest of World", ("saudi", "npfl", "v_league", "azadegan", "thai_l1")),
    ("Others+ (top-4 only)", ("others",)),
)
DEFAULT_LEAGUES = tuple(k for g, keys in LEAGUE_GROUPS[:2] for k in keys) + ("saudi",)
ALL_LEAGUE_KEYS = frozenset(k for _, keys in LEAGUE_GROUPS for k in keys)


@dataclass
class FilterReport:
    kept: int = 0
    excluded_not_selected: int = 0
    excluded_not_listed: int = 0
    excluded_women_team: int = 0
    excluded_extra_not_top4: int = 0
    excluded_extra_no_table: int = 0
    unlisted_examples: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


async def apply_league_filter(
    fixtures: list[Fixture],
    client: httpx.AsyncClient,
    selected: Optional[set[str]] = None,
    include_cups: bool = False,
) -> tuple[list[Fixture], FilterReport]:
    """Keep fixtures from the selected league keys.

    selected=None uses the default: every top European league and the Saudi Pro League.
    Extra leagues ("others") need one team in the top 4 and a table source.
    Cup competitions are kept only when include_cups is True, in addition to the selection.
    """
    chosen = set(selected) if selected is not None else set(DEFAULT_LEAGUES)
    report = FilterReport()
    kept: list[Fixture] = []
    seen_labels = sorted({f.league or "" for f in fixtures})
    logger.info("League filter: league labels seen: %s", seen_labels)

    top4_cache: dict[int, set[str]] = {}
    for f in fixtures:
        rule = classify(f.league)
        if rule is None:
            report.excluded_not_listed += 1
            if f.league and f.league not in report.unlisted_examples and len(report.unlisted_examples) < 5:
                report.unlisted_examples.append(f.league)
            continue
        if rule.tier == "cup":
            if not include_cups:
                report.excluded_not_selected += 1
            elif _is_women_team(f.home_team) or _is_women_team(f.away_team):
                report.excluded_women_team += 1
            else:
                kept.append(f)
            continue
        if rule.key not in chosen:
            report.excluded_not_selected += 1
            continue
        if rule.tier == "core":
            kept.append(f)
            continue
        # Extra league: top-4 check needs a table source
        if rule.comp_id is None:
            report.excluded_extra_no_table += 1
            continue
        top4 = await _top4(rule.comp_id, client, top4_cache)
        if top4 and (_in_set(f.home_team, top4) or _in_set(f.away_team, top4)):
            kept.append(f)
        else:
            report.excluded_extra_not_top4 += 1

    report.kept = len(kept)
    if report.excluded_not_listed:
        ex = ", ".join(report.unlisted_examples) or "no league name"
        report.warnings.append(
            f"Skipped {report.excluded_not_listed} fixtures from leagues not in the picker (e.g. {ex})."
        )
    if report.excluded_women_team:
        report.warnings.append(f"Skipped {report.excluded_women_team} cup fixtures with a women's team.")
    if report.excluded_extra_no_table:
        report.warnings.append(
            f"Skipped {report.excluded_extra_no_table} Others+ fixtures: no standings source yet, so the top-4 rule can't be checked."
        )
    if report.excluded_extra_not_top4:
        report.warnings.append(
            f"Skipped {report.excluded_extra_not_top4} Others+ fixtures with no team in the top 4."
        )
    return kept, report


# ── Timeframes (Lagos time, WAT = UTC+1) ─────────────────────────
TIMEFRAMES = ("weekend", "week", "more")
_WAT = timezone(timedelta(hours=1))


def timeframe_window(
    timeframe: str,
    now: Optional[datetime] = None,
    include_today: bool = False,
) -> tuple[datetime, datetime, str]:
    """Return (start_utc, end_utc, label) for a timeframe option.

      weekend → this/next Friday 00:00 to Sunday 23:59 (or from now if include_today=True)
      week    → now to 7 days from today, 23:59
      more    → now to 14 days from today, 23:59
    Matches that have already kicked off are always dropped.
    """
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"unknown timeframe: {timeframe}")
    now = now or datetime.now(tz=timezone.utc)
    local_now = now.astimezone(_WAT)
    today = local_now.date()
    weekday = today.weekday()  # Mon=0 … Fri=4, Sat=5, Sun=6

    if timeframe == "weekend":
        if weekday >= 4:
            friday = today - timedelta(days=weekday - 4)
        else:
            friday = today + timedelta(days=4 - weekday)
        end_day = friday + timedelta(days=2)
        if include_today:
            start_utc = now
            label = f"Today through {end_day.strftime('%a %d %b')}" if weekday < 4 else "Weekend (Fri–Sun)"
        else:
            start_local = datetime.combine(friday, datetime.min.time(), tzinfo=_WAT)
            start_utc = max(start_local.astimezone(timezone.utc), now)
            label = "Weekend (Fri–Sun)"
    elif timeframe == "week":
        start_utc = now
        end_day = today + timedelta(days=7)
        label = "One week (next 7 days)"
    else:
        start_utc = now
        end_day = today + timedelta(days=14)
        label = "More than one week (next 14 days)"

    end_local = datetime.combine(end_day, datetime.max.time().replace(microsecond=0), tzinfo=_WAT)
    return start_utc, end_local.astimezone(timezone.utc), label


def apply_time_window(fixtures: list[Fixture], start: datetime, end: datetime) -> tuple[list[Fixture], int]:
    """Keep fixtures whose kick-off falls inside [start, end]. Returns (kept, dropped_count)."""
    kept = [f for f in fixtures if f.kick_off_utc is not None and start <= f.kick_off_utc <= end]
    return kept, len(fixtures) - len(kept)
