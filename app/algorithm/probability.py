from __future__ import annotations
import re
from typing import Optional
from app.models import MatchResult
from app.algorithm.names import normalise


MIN_H2H_SAMPLE = 5   # fewer H2H meetings than this can't qualify a market on its own
QUALIFY = 0.80       # default CLAUDE.md gate: H2H >= 80%, or both team forms >= 80%
VETO = 0.60          # default reject threshold if any available sample is below this

# Risk profile thresholds (used by scorer & ticket_builder).
RISK_PROFILES: dict[str, dict[str, float]] = {
    "safe":       {"qualify": 0.80, "veto": 0.60, "odds_weight": 0.0, "rate_weight": 20.0},
    "balanced":   {"qualify": 0.70, "veto": 0.45, "odds_weight": 2.0, "rate_weight": 18.0},
    "aggressive": {"qualify": 0.50, "veto": 0.25, "odds_weight": 6.5, "rate_weight": 12.0},
}

MARKETS = [
    "result_home_win", "result_draw", "result_away_win",
    "dc_1x", "dc_x2", "dc_12",
    "over_0.5", "over_1.5", "over_2.5", "over_3.5", "over_4.5",
    "under_0.5", "under_1.5", "under_2.5", "under_3.5", "under_4.5",
    "btts_yes", "btts_no",
    "dnb_home", "dnb_away",
    "odd_even_odd", "odd_even_even",
    "ht_home_win", "ht_draw", "ht_away_win",
    "hcp_home_p1", "hcp_away_p1", "hcp_home_m1", "hcp_away_m1",
    "hcp_home_p2", "hcp_away_p2", "hcp_home_m2", "hcp_away_m2",
    "home_over_0.5", "home_over_1.5",
    "away_over_0.5", "away_over_1.5",
    "three_in_a_row_yes", "three_in_a_row_no",
    "lead_by_3_yes", "lead_by_3_no",
    "both_halves_u15_yes", "both_halves_u15_no",
    "result_1up_home", "result_1up_away",
    "result_2up_home", "result_2up_away",
    "dc_1up_1x", "dc_1up_x2", "dc_1up_12",
]

# Markets that need goal order (MatchResult.goals). A match without goal order is left
# out of these markets' samples, not counted as a miss.
GOAL_SEQUENCE_MARKETS = frozenset({
    "three_in_a_row_yes", "three_in_a_row_no",
    "lead_by_3_yes", "lead_by_3_no",
    "both_halves_u15_yes", "both_halves_u15_no",
    "ht_home_win", "ht_draw", "ht_away_win",
    "result_1up_home", "result_1up_away",
    "result_2up_home", "result_2up_away",
    "dc_1up_1x", "dc_1up_x2", "dc_1up_12",
})


def calculate_hit_rates(
    home_form: list[MatchResult],
    away_form: list[MatchResult],
    h2h: list[MatchResult],
    home_team: str,
    away_team: str,
) -> tuple[dict[str, float], list[str]]:
    """Return (rates, qualified).

    rates: market → the most cautious rate across its samples (lowest of H2H,
           home form, away form). Computed for every market that has data.
    qualified: markets that pass the gate (H2H >= 80% with enough meetings, or
           both forms >= 80%) and have no sample below the veto level.
    """
    rates: dict[str, float] = {}
    qualified: list[str] = []

    for market in MARKETS:
        h2h_list = _usable(h2h, market)
        home_list = _usable(home_form, market)
        away_list = _usable(away_form, market)
        h2h_rate = (
            _rate_h2h(h2h_list, market, home_team, away_team)
            if len(h2h_list) >= MIN_H2H_SAMPLE else None
        )
        home_rate = _rate_form(home_list, market, home_team, "home") if home_list else None
        away_rate = _rate_form(away_list, market, away_team, "away") if away_list else None

        samples = [r for r in (h2h_rate, home_rate, away_rate) if r is not None]
        if not samples:
            continue
        rates[market] = min(samples)

        gate = (
            (h2h_rate is not None and h2h_rate >= QUALIFY)
            or (home_rate is not None and away_rate is not None
                and home_rate >= QUALIFY and away_rate >= QUALIFY)
        )
        veto = any(r < VETO for r in samples)
        if gate and not veto:
            qualified.append(market)

    return rates, qualified


def _usable(matches: list[MatchResult], market: str) -> list[MatchResult]:
    """Matches that can evaluate this market (goal-order markets need goal order; DNB pushes draws)."""
    if market in GOAL_SEQUENCE_MARKETS:
        return [m for m in matches if m.goals is not None]
    if market in ("dnb_home", "dnb_away"):
        return [m for m in matches if m.home_goals != m.away_goals]
    return matches


# Markets the stats model can evaluate.
STATS_COVERED_MARKETS = frozenset({
    "result", "double_chance", "over_under_goals", "btts",
    "draw_no_bet", "odd_even", "ht_result", "handicap",
    "three_in_a_row", "lead_by_3", "both_halves_u15",
    "result_1up", "result_2up", "double_chance_1up",
})


def hit_rate_key(market_type: str, selection_name: str) -> str | None:
    """Map a (market_type, selection_name) pair to a key in calculate_hit_rates output."""
    name_l = selection_name.lower().strip()

    if market_type in ("over_under_goals", "goals"):
        threshold = _extract_threshold(name_l)
        if threshold is None:
            return None
        if "under" in name_l:
            return f"under_{threshold}"
        if "over" in name_l:
            return f"over_{threshold}"
        return None

    if market_type == "result":
        if name_l in ("1", "home win", "home"):
            return "result_home_win"
        if name_l in ("x", "draw"):
            return "result_draw"
        if name_l in ("2", "away win", "away"):
            return "result_away_win"
        return None

    if market_type == "double_chance":
        if "1x" in name_l or "home or draw" in name_l:
            return "dc_1x"
        if "x2" in name_l or "draw or away" in name_l:
            return "dc_x2"
        if name_l.startswith("12") or "home or away" in name_l:
            return "dc_12"
        return None

    if market_type == "double_chance_1up":
        if "1x" in name_l or "home or draw" in name_l:
            return "dc_1up_1x"
        if "x2" in name_l or "draw or away" in name_l:
            return "dc_1up_x2"
        if name_l.startswith("12") or "home or away" in name_l:
            return "dc_1up_12"
        return None

    if market_type == "btts":
        if name_l in ("yes", "gg", "btts yes"):
            return "btts_yes"
        if name_l in ("no", "ng", "btts no"):
            return "btts_no"
        return None

    if market_type == "draw_no_bet":
        if name_l in ("1", "home", "home (dnb)", "dnb home"):
            return "dnb_home"
        if name_l in ("2", "away", "away (dnb)", "dnb away"):
            return "dnb_away"
        return None

    if market_type == "odd_even":
        if "odd" in name_l:
            return "odd_even_odd"
        if "even" in name_l:
            return "odd_even_even"
        return None

    if market_type == "ht_result":
        if name_l in ("1", "home", "ht home", "ht 1"):
            return "ht_home_win"
        if name_l in ("x", "draw", "ht draw", "ht x"):
            return "ht_draw"
        if name_l in ("2", "away", "ht away", "ht 2"):
            return "ht_away_win"
        return None

    if market_type == "handicap":
        m = re.search(r"(home|away|^1|^2)\s*\(?([+-]\d+)\)?", name_l)
        if not m:
            return None
        side = "home" if m.group(1) in ("home", "1") else "away"
        val = int(m.group(2))
        if abs(val) not in (1, 2):
            return None
        tag = f"p{val}" if val > 0 else f"m{abs(val)}"
        return f"hcp_{side}_{tag}"

    if market_type in ("three_in_a_row", "lead_by_3", "both_halves_u15"):
        if name_l in ("yes", "no"):
            return f"{market_type}_{name_l}"
        return None

    if market_type in ("result_1up", "result_2up"):
        if name_l in ("home", "away"):
            return f"{market_type}_{name_l}"
        return None

    return None


def get_selection_hit_rate(
    market_type: str,
    selection_name: str,
    hit_rates: dict[str, float],
) -> float | None:
    key = hit_rate_key(market_type, selection_name)
    return hit_rates.get(key) if key else None


def _extract_threshold(text: str) -> str | None:
    """Return the goal line for .5 lines only.

    Whole-number lines (Under 3, Over 2) can push on an exact total, so they are
    not the same bet as the .5 line and are not mapped to it.
    """
    import re
    m = re.search(r"(\d+\.5)", text)
    return m.group(1) if m else None


def _rate_h2h(
    matches: list[MatchResult],
    market: str,
    home_team: str,
    away_team: str,
) -> float | None:
    if not matches:
        return None
    hits = sum(1 for m in matches if _match_fires(m, market, home_team, away_team, "h2h"))
    return hits / len(matches)


def _rate_form(
    matches: list[MatchResult],
    market: str,
    team_name: str,
    role: str,
) -> float | None:
    if not matches:
        return None
    hits = sum(1 for m in matches if _match_fires(m, market, team_name, "", role))
    return hits / len(matches)


def _side(m: MatchResult, team: str) -> str | None:
    """Which side the team was on in this match: 'home', 'away', or None."""
    t = normalise(team)
    if normalise(m.home_team) == t:
        return "home"
    if normalise(m.away_team) == t:
        return "away"
    return None


def _goals_for(m: MatchResult, team: str) -> int | None:
    side = _side(m, team)
    if side is None:
        return None
    return m.home_goals if side == "home" else m.away_goals


def _outcome(m: MatchResult, team: str) -> str | None:
    """'won', 'lost' or 'draw' from the team's own perspective, or None if not in match."""
    scored = _goals_for(m, team)
    if scored is None:
        return None
    conceded = m.away_goals if _side(m, team) == "home" else m.home_goals
    if scored > conceded:
        return "won"
    if scored < conceded:
        return "lost"
    return "draw"


def _result_event(
    m: MatchResult,
    market: str,
    primary_team: str,
    secondary_team: str,
    context: str,
) -> bool:
    """Home-win / away-win event for one match (see _match_fires for the context rules)."""
    if context == "h2h":
        team = primary_team if market == "result_home_win" else secondary_team
        return _outcome(m, team) == "won"
    # Form sample: home-role wants a win for home_win, away-role wants a win for away_win.
    want_win = (market == "result_home_win") == (context == "home")
    outcome = _outcome(m, primary_team)
    if outcome is None:
        return False
    return outcome == "won" if want_win else outcome == "lost"


def _match_fires(
    m: MatchResult,
    market: str,
    primary_team: str,
    secondary_team: str,
    context: str,
) -> bool:
    """Does this market's event happen in this match?

    context 'h2h': primary_team is the fixture's home team, secondary_team the away team.
    context 'home' / 'away': form sample of that team (any venue, per claude.md).
      In a form sample, 'home win' means the team won and 'away win' means the team
      lost, so the sample measures the outcome the fixture needs.
    """
    total = m.home_goals + m.away_goals

    if market in ("result_home_win", "result_away_win"):
        return _result_event(m, market, primary_team, secondary_team, context)

    if market == "result_draw":
        return m.home_goals == m.away_goals

    if market in ("dc_1x", "dc_x2", "dc_12"):
        home_ev = _result_event(m, "result_home_win", primary_team, secondary_team, context)
        away_ev = _result_event(m, "result_away_win", primary_team, secondary_team, context)
        draw = m.home_goals == m.away_goals
        if market == "dc_1x":
            return home_ev or draw
        if market == "dc_x2":
            return away_ev or draw
        return home_ev or away_ev

    if market.startswith("over_"):
        threshold = float(market.split("_", 1)[1])
        return total > threshold

    if market.startswith("under_"):
        threshold = float(market.split("_", 1)[1])
        return total < threshold

    if market == "btts_yes":
        return m.home_goals >= 1 and m.away_goals >= 1

    if market == "btts_no":
        return m.home_goals == 0 or m.away_goals == 0

    if market in ("dnb_home", "dnb_away"):
        res_market = "result_home_win" if market == "dnb_home" else "result_away_win"
        return _result_event(m, res_market, primary_team, secondary_team, context)

    if market == "odd_even_odd":
        return total % 2 == 1

    if market == "odd_even_even":
        return total % 2 == 0

    if market in ("ht_home_win", "ht_draw", "ht_away_win"):
        return _ht_event(m, market, primary_team, secondary_team, context)

    if market.startswith("hcp_"):
        return _hcp_event(m, market, primary_team, secondary_team, context)

    if market in ("both_halves_u15_yes", "both_halves_u15_no"):
        fired = _both_halves_u15(m.goals or [])
        return fired if market.endswith("_yes") else not fired

    if market in ("dc_1up_1x", "dc_1up_x2", "dc_1up_12"):
        home_1up = _up_event(m, "result_1up_home", primary_team, secondary_team, context)
        away_1up = _up_event(m, "result_1up_away", primary_team, secondary_team, context)
        draw = m.home_goals == m.away_goals
        if market == "dc_1up_1x":
            return home_1up or draw
        if market == "dc_1up_x2":
            return away_1up or draw
        return home_1up or away_1up

    if market.startswith(("result_1up_", "result_2up_")):
        return _up_event(m, market, primary_team, secondary_team, context)

    if market in ("three_in_a_row_yes", "three_in_a_row_no"):
        fired = _three_in_a_row(m.goals or [])
        return fired if market.endswith("_yes") else not fired

    if market in ("lead_by_3_yes", "lead_by_3_no"):
        fired = _lead_by_3(m.goals or [])
        return fired if market.endswith("_yes") else not fired

    if market in ("home_over_0.5", "home_over_1.5", "away_over_0.5", "away_over_1.5"):
        # Team goals come from the team's own side, not the venue-home column.
        is_home_market = market.startswith("home_")
        team = primary_team if (context != "h2h" or is_home_market) else secondary_team
        goals = _goals_for(m, team)
        if goals is None:
            return False
        threshold = 1 if market.endswith("0.5") else 2
        return goals >= threshold

    return False


def _three_in_a_row(goals: list) -> bool:
    """3 or more consecutive goals by one side with no goal from the other side in between."""
    run = 0
    prev = None
    for g in goals:
        run = run + 1 if g.side == prev else 1
        prev = g.side
        if run >= 3:
            return True
    return False


def _lead_by_3(goals: list) -> bool:
    """Either side led by 3 or more goals at any point in the match."""
    home = away = 0
    for g in goals:
        if g.side == "home":
            home += 1
        else:
            away += 1
        if abs(home - away) >= 3:
            return True
    return False


def market_breakdown(
    stats,
    market_type: str,
    selection_name: str,
    home_team: str,
    away_team: str,
) -> Optional[dict]:
    """Per-sample detail for one selection: which matches were used and whether each hit.

    Used by the coupon's "why this pick" view. Mirrors the rules in calculate_hit_rates,
    so the counts shown are the ones that produced the qualification.
    """
    key = hit_rate_key(market_type, selection_name)
    if key is None:
        return None

    samples = {
        "h2h": (stats.h2h, "h2h", home_team, away_team),
        "home_form": (stats.home_form, "home", home_team, ""),
        "away_form": (stats.away_form, "away", away_team, ""),
    }
    out: dict[str, dict] = {}
    for name, (matches, context, primary, secondary) in samples.items():
        usable = _usable(matches, key)
        excluded = len(matches) - len(usable)
        rows = []
        hits = 0
        for m in usable:
            hit = _match_fires(m, key, primary, secondary, context)
            hits += hit
            rows.append({
                "date": (m.kickoff or m.date_str)[:8],
                "home_team": m.home_team,
                "away_team": m.away_team,
                "score": f"{m.home_goals}-{m.away_goals}",
                "hit": hit,
                "goals": None if m.goals is None else [
                    {"minute": g.minute, "side": g.side} for g in m.goals
                ],
            })
        out[name] = {
            "used": len(usable),
            "hits": hits,
            "rate": round(hits / len(usable), 4) if usable else None,
            "excluded_no_goal_data": excluded if key in GOAL_SEQUENCE_MARKETS else 0,
            "matches": rows,
        }
    return {
        "market_key": key,
        "rate_used": stats.hit_rates.get(key),
        "qualified": key in stats.qualified,
        "samples": out,
    }


def _up_event(m: MatchResult, market: str, primary_team: str, secondary_team: str, context: str) -> bool:
    """1UP / 2UP for the fixture side named in the market (home or away).

    The side settles won if it leads by the margin at any point, or wins the match. The
    lead is read from the goal order, so it settles early. A form sample uses the same
    role logic as the result markets: the opponent's side is used when the form owner's
    role is the other side of the fixture.
    """
    margin = 1 if "_1up_" in market else 2
    fixture_side = "home" if market.endswith("_home") else "away"
    if context == "h2h":
        team = primary_team if fixture_side == "home" else secondary_team
        side = _side(m, team)
    else:
        owner = _side(m, primary_team)
        if owner is None:
            return False
        side = owner if context == fixture_side else ("away" if owner == "home" else "home")
    if side is None:
        return False
    return _side_led_or_won(m, side, margin)


def _side_led_or_won(m: MatchResult, side: str, margin: int) -> bool:
    if (m.home_goals > m.away_goals) if side == "home" else (m.away_goals > m.home_goals):
        return True
    diff = 0
    for g in m.goals or []:
        diff += 1 if g.side == side else -1
        if diff >= margin:
            return True
    return False


def _half_scores(goals: list) -> tuple[int, int, int, int]:
    """Return (h1, a1, h2, a2). Stoppage time 45+N is stored as 45.0N (< 46)."""
    h1 = a1 = h2 = a2 = 0
    for g in goals:
        if g.minute < 46:
            if g.side == "home":
                h1 += 1
            else:
                a1 += 1
        else:
            if g.side == "home":
                h2 += 1
            else:
                a2 += 1
    return h1, a1, h2, a2


def _both_halves_u15(goals: list) -> bool:
    h1, a1, h2, a2 = _half_scores(goals)
    return (h1 + a1) < 2 and (h2 + a2) < 2


def _ht_event(m: MatchResult, market: str, primary_team: str, secondary_team: str, context: str) -> bool:
    h1, a1, _, _ = _half_scores(m.goals or [])
    if market == "ht_draw":
        return h1 == a1
    if context == "h2h":
        team = primary_team if market == "ht_home_win" else secondary_team
        side = _side(m, team)
        if side is None:
            return False
        return (h1 > a1) if side == "home" else (a1 > h1)
    owner = _side(m, primary_team)
    if owner is None:
        return False
    want_win = (market == "ht_home_win") == (context == "home")
    if h1 == a1:
        return False
    owner_won = (h1 > a1) if owner == "home" else (a1 > h1)
    return owner_won if want_win else not owner_won


def _hcp_event(m: MatchResult, market: str, primary_team: str, secondary_team: str, context: str) -> bool:
    # hcp_home_p1 → home side, +1; hcp_away_m2 → away side, -2
    parts = market.split("_")
    fixture_side = parts[1]
    raw = parts[2]
    hcp = int(raw[1:]) if raw.startswith("p") else -int(raw[1:])
    if context == "h2h":
        team = primary_team if fixture_side == "home" else secondary_team
        side = _side(m, team)
    else:
        owner = _side(m, primary_team)
        if owner is None:
            return False
        side = owner if context == fixture_side else ("away" if owner == "home" else "home")
    if side is None:
        return False
    gf = m.home_goals if side == "home" else m.away_goals
    ga = m.away_goals if side == "home" else m.home_goals
    return (gf + hcp) > ga
