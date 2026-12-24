from __future__ import annotations
import math
from typing import Optional, TYPE_CHECKING
from app.models import Fixture, MarketSelection, UserPreferences
if TYPE_CHECKING:
    from app.models import FixtureStats
from app.algorithm.probability import STATS_COVERED_MARKETS, hit_rate_key

MIN_LEG_ODDS = 1.10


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

    # Excluded markets: same family rules as preferred markets below
    if prefs.excluded_markets:
        banned: set[str] = set(prefs.excluded_markets)
        if "double_chance" in banned:
            banned.update({"double_chance_total", "double_chance_1up"})
        if "result_1up" in banned:
            banned.add("double_chance_1up")
        if "result" in banned:
            banned.add("result_1up")
        if selection.market_type in banned:
            return -math.inf

    # Hard market filter: when the user specified preferred markets, only score those
    if prefs.preferred_markets:
        allowed: set[str] = set(prefs.preferred_markets)
        if "double_chance" in allowed:
            allowed.update({"double_chance_total", "double_chance_1up"})
        if "result_1up" in allowed:
            allowed.add("double_chance_1up")
        if "result" in allowed:
            allowed.add("result_1up")
        if selection.market_type not in allowed:
            return -math.inf

    # Minimum leg price: a leg below 1.10 adds almost nothing to the ticket.
    if selection.odds < MIN_LEG_ODDS:
        return -math.inf

    # Would adding this leg blow past the odds ceiling?
    new_product = current_odds_product * selection.odds
    if new_product > prefs.max_total_odds * 1.05:
        return -math.inf

    score = 0.0

    # Stats gate and score. Covered markets (result, double chance, goals, BTTS) are
    # only eligible when they qualify in the stats (see probability.calculate_hit_rates).
    # A fixture with no analysis therefore can't produce a pick in those markets.
    if fixture_stats is not None:
        if selection.market_type in STATS_COVERED_MARKETS:
            key = hit_rate_key(selection.market_type, selection.selection_name)
            if key is None or key not in fixture_stats.qualified:
                return -math.inf
            score += fixture_stats.hit_rates.get(key, 0.0) * 20.0  # 80% → +16, 100% → +20
        else:
            # No stats model for this market (corners, cards, 1UP, 2UP…): no history
            # analysis, so no pick. Picks come from the stats only.
            return -math.inf

    # Market preference
    if selection.market_type in prefs.preferred_markets:
        score += 10.0

    # No per-line goal bonuses: Over/Under picks compete on hit rate alone.

    # Treat double_chance_total / double_chance_1up as preferred when DC is in preferred_markets
    if selection.market_type in ("double_chance_total", "double_chance_1up") and "double_chance" in prefs.preferred_markets:
        score += 10.0
    # Score 1up variants as preferred when result_1up is in preferred_markets
    if selection.market_type in ("result_1up", "double_chance_1up") and "result_1up" in prefs.preferred_markets:
        score += 10.0

    # Penalise if adding this leg exceeds the ceiling
    if new_product > prefs.max_total_odds:
        score -= 5.0

    return score
