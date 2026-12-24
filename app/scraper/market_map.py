"""SportyBet market name → internal market type strings."""

MARKET_TYPE_MAP: dict[str, str] = {
    # Result
    "1x2": "result",
    "match result": "result",
    "full time result": "result",
    "result": "result",
    "1 x 2": "result",
    "home/draw/away": "result",
    "1x2 - 1up": "result_1up",
    "1x2 - 2up": "result_2up",
    "1x2 - never down": "result_never_down",
    "1x2 & over/under": "result_ou",
    "1x2 & gg/ng": "result_btts",
    "over/under & gg/ng": "over_under_btts",
    "1st h res or match res": "half_full",
    # Double Chance
    "double chance": "double_chance",
    "dc": "double_chance",
    "double chance & total": "double_chance_total",
    "dc & total": "double_chance_total",
    "double chance & total goals": "double_chance_total",
    "double chance - 1up": "double_chance_1up",
    "dc - 1up": "double_chance_1up",
    "double chance & 1up": "double_chance_1up",
    # Goals Over/Under
    "over/under": "over_under_goals",
    "total goals": "over_under_goals",
    "goals over/under": "over_under_goals",
    "match goals": "over_under_goals",
    "goals o/u": "over_under_goals",
    "goal": "over_under_goals",
    "goals": "over_under_goals",
    # BTTS
    "both teams to score": "btts",
    "btts": "btts",
    "gg/ng": "btts",
    "goal/goal": "btts",
    "both teams score": "btts",
    "gg": "btts",
    # 3 in a row (goal sequence market)
    "3 in a row": "three_in_a_row",
    "three in a row": "three_in_a_row",
    "3-in-a-row": "three_in_a_row",
    # SportyBet's name (event page, Main tab). Home/away versions are deliberately not mapped.
    "any team to score 3 or more goals in a row": "three_in_a_row",
    "any team to lead by 3 goals at any time": "lead_by_3",
    # Corners
    "corners": "corners",
    "total corners": "corners",
    "corner kicks": "corners",
    "corners over/under": "corners",
    "corners o/u": "corners",
    # Cards
    "yellow cards": "cards",
    "cards": "cards",
    "total cards": "cards",
    "bookings": "cards",
    "total bookings": "cards",
}

_SELECTION_DISPLAY: dict[str, dict[str, str]] = {
    "result": {
        "1": "Home Win",
        "home": "Home Win",
        "home win": "Home Win",
        "x": "Draw",
        "draw": "Draw",
        "2": "Away Win",
        "away": "Away Win",
        "away win": "Away Win",
    },
    "double_chance": {
        "1x": "1X (Home or Draw)",
        "home or draw": "1X (Home or Draw)",
        "x2": "X2 (Draw or Away)",
        "draw or away": "X2 (Draw or Away)",
        "12": "12 (Home or Away)",
        "home or away": "12 (Home or Away)",
    },
    "btts": {
        "yes": "BTTS Yes",
        "gg": "BTTS Yes",
        "no": "BTTS No",
        "ng": "BTTS No",
    },
}


def normalize_market_type(market_name: str) -> str:
    if not market_name:
        return "unknown"
    key = market_name.lower().strip()
    return MARKET_TYPE_MAP.get(key, key.replace(" ", "_"))


def normalize_selection(market_type: str, selection_name: str) -> str:
    if not selection_name:
        return selection_name
    norms = _SELECTION_DISPLAY.get(market_type, {})
    return norms.get(selection_name.lower().strip(), selection_name)
