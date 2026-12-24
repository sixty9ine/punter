from __future__ import annotations
import math
import re
from typing import Optional, TYPE_CHECKING
from app.models import Fixture, MarketSelection, UserPreferences
if TYPE_CHECKING:
    from app.models import FixtureStats
from app.algorithm.probability import RISK_PROFILES, STATS_COVERED_MARKETS, hit_rate_key

MIN_LEG_ODDS = 1.05


def _matches_market_token(selection: MarketSelection, token: str) -> bool:
    """Match a general market_type or a line-specific O/U token (e.g. over_under_1.5)."""
    if selection.market_type == token:
        return True
    if token.startswith("over_under_") and token != "over_under_goals" and selection.market_type == "over_under_goals":
        line = token.split("over_under_", 1)[1]
        return re.search(rf"(?<!\d){re.escape(line)}(?!\d)", selection.selection_name) is not None
    return False


def _expand_market_family(tokens: list[str]) -> set[str]:
    family: set[str] = set(tokens)
    if "double_chance" in family:
        family.update({"double_chance_total", "double_chance_1up"})
    if "result_1up" in family:
        family.add("double_chance_1up")
    if "result" in family:
        family.add("result_1up")
    return family


def score_selection(
    fixture: Fixture,
    selection: MarketSelection,
    prefs: UserPreferences,
    current_odds_product: float = 1.0,
    fixture_stats: "Optional[FixtureStats]" = None,
) -> float:
    """Return a score for adding this selection to the ticket.
    Returns -inf to signal the selection must be excluded.
    """
    # Excluded teams
    for excluded in prefs.excluded_teams:
        exc = excluded.lower()
        if exc in fixture.home_team.lower() or exc in fixture.away_team.lower():
            return -math.inf

    # Excluded specific outcomes (e.g. "Draw", "Under 1.5", "NG", "HT Draw")
    sel_name_l = selection.selection_name.lower()
    for excluded_out in prefs.excluded_outcomes:
        tok = excluded_out.lower().strip()
        if tok and (tok == sel_name_l or tok in sel_name_l):
            return -math.inf

    # Excluded markets: same family rules as preferred markets below
    if prefs.excluded_markets:
        banned = _expand_market_family(prefs.excluded_markets)
        if any(_matches_market_token(selection, tok) for tok in banned):
            return -math.inf

    # Hard market filter: when the user specified preferred markets, only score those
    if prefs.preferred_markets:
        allowed = _expand_market_family(prefs.preferred_markets)
        if not any(_matches_market_token(selection, tok) for tok in allowed):
            return -math.inf

    # Leg odds bounds
    min_leg = max(1.01, prefs.min_leg_odds if prefs.min_leg_odds else MIN_LEG_ODDS)
    if selection.odds < min_leg:
        return -math.inf
    if prefs.max_leg_odds is not None and selection.odds > prefs.max_leg_odds:
        return -math.inf

    # Would adding this leg blow past the odds ceiling?
    new_product = current_odds_product * selection.odds
    if new_product > prefs.max_total_odds * 1.05:
        return -math.inf

    profile = RISK_PROFILES.get(prefs.risk_style, RISK_PROFILES["balanced"])
    score = 0.0

    # Stats gate and score adjusted by risk style.
    if fixture_stats is not None:
        if selection.market_type in STATS_COVERED_MARKETS:
            key = hit_rate_key(selection.market_type, selection.selection_name)
            rate = fixture_stats.hit_rates.get(key) if key else None
            if prefs.risk_style == "safe":
                if key is None or key not in fixture_stats.qualified:
                    return -math.inf
                score += (rate or 0.0) * profile["rate_weight"]
            else:
                if rate is not None:
                    if rate < profile["veto"]:
                        return -math.inf
                    if prefs.risk_style == "balanced" and rate < profile["qualify"] and (key not in fixture_stats.qualified):
                        return -math.inf
                    score += rate * profile["rate_weight"]
                elif prefs.risk_style == "balanced":
                    return -math.inf
                else:
                    # Aggressive allows higher-risk picks when stats history is sparse
                    score += 2.0
        else:
            if prefs.risk_style == "aggressive":
                score += 1.0
            else:
                return -math.inf

    # Risk-weighted odds bonus: aggressive favors higher odds for big-ticket targets.
    score += max(0.0, selection.odds - 1.0) * profile["odds_weight"]

    # Market preference bonus
    if any(_matches_market_token(selection, tok) for tok in prefs.preferred_markets):
        score += 10.0

    # Treat double_chance_total / double_chance_1up as preferred when DC is in preferred_markets
    if selection.market_type in ("double_chance_total", "double_chance_1up") and "double_chance" in prefs.preferred_markets:
        score += 10.0
    if selection.market_type in ("result_1up", "double_chance_1up") and "result_1up" in prefs.preferred_markets:
        score += 10.0

    # Penalise if adding this leg exceeds the ceiling
    if new_product > prefs.max_total_odds:
        score -= 5.0

    return score
