from __future__ import annotations
import re
import anthropic
from app.models import UserPreferences
from app.config import settings

_EXTRACT_TOOL = {
    "name": "extract_betting_preferences",
    "description": "Extract structured betting preferences from a user's plain-English description.",
    "input_schema": {
        "type": "object",
        "properties": {
            "max_total_odds": {
                "type": "number",
                "description": (
                    "Maximum accumulator total odds (product of all leg odds). "
                    "'max 3 odds' → 3.0. 'max 2-3 odds' → 3.0."
                ),
            },
            "min_total_odds": {
                "type": "number",
                "description": (
                    "Minimum accumulator total odds. 'max 2-3 odds' → min 2.0. "
                    "If not stated, default 2.0."
                ),
            },
            "excluded_teams": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Team names to exclude. Triggered by 'avoid', 'no', 'without', 'exclude'.",
            },
            "preferred_markets": {
                "type": "array",
                "items": {
                    "type": "string",
                    "enum": ["result", "double_chance", "over_under_goals", "btts", "corners", "cards", "result_1up", "double_chance_total", "double_chance_1up", "three_in_a_row"],
                },
                "description": (
                    "Preferred market types. Map: "
                    "'double chance'/'DC' → double_chance; "
                    "'goals'/'over under'/'goal markets' → over_under_goals; "
                    "'corners' → corners; 'BTTS'/'both teams' → btts; "
                    "'result'/'1X2'/'win/loss'/'win'/'match result'/'home win'/'away win' → result; "
                    "'cards' → cards."
                ),
            },
        },
        "required": ["max_total_odds", "min_total_odds", "excluded_teams", "preferred_markets"],
        "additionalProperties": False,
    },
    "strict": True,
}

_SYSTEM = (
    "You extract structured betting preferences from plain English. "
    "ALWAYS call extract_betting_preferences. "
    "Rules: "
    "'max 2-3 odds' → min=2.0, max=3.0 (product of all leg odds in the ticket). "
    "'max 3 odds' (no min given) → min=2.0, max=3.0. "
    "'at least 100 odds' or 'minimum 100 odds' → min=100.0, max=100000.0. "
    "'at least X odds' → min=X, max=100000.0. "
    "No odds range → min=2.0, max=20.0. "
    "Excluded teams come after 'avoid', 'no', 'without', or 'exclude'. "
    "Market mappings: '1up'/'1-up'/'any team to lead' → result_1up; "
    "'double chance 1up'/'dc 1up' → double_chance_1up; "
    "'double chance total'/'dc total' → double_chance_total; "
    "'3 in a row'/'3 goals in a row'/'3 consecutive' → three_in_a_row; "
    "'lead by 3' → result_1up (closest available); "
    "'win'/'Win'/'home win'/'away win'/'match result'/'1X2'/'result' → result."
)


def parse_preferences(text: str) -> UserPreferences:
    if settings.anthropic_api_key:
        try:
            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
            response = client.messages.create(
                model="claude-haiku-5-5",
                max_tokens=512,
                system=_SYSTEM,
                messages=[{"role": "user", "content": text}],
                tools=[_EXTRACT_TOOL],
                tool_choice={"type": "auto"},
                output_config={"effort": "low"},
            )
            for block in response.content:
                if block.type == "tool_use" and block.name == "extract_betting_preferences":
                    d = block.input
                    return UserPreferences(
                        max_total_odds=float(d.get("max_total_odds", 20.0)),
                        min_total_odds=float(d.get("min_total_odds", 2.0)),
                        excluded_teams=list(d.get("excluded_teams", [])),
                        preferred_markets=list(d.get("preferred_markets", [])),
                        raw_text=text,
                    )
        except Exception:
            pass

    return _regex_fallback(text)


def _regex_fallback(text: str) -> UserPreferences:
    t = text.lower()

    odds_range = re.search(r"(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)\s*odds?", t)
    max_only = re.search(r"(?:max(?:imum)?|up\s+to)\s+(\d+(?:\.\d+)?)\s*odds?", t)
    at_least = re.search(r"(?:at\s+least|min(?:imum)?|minimum\s+of)\s+(\d+(?:\.\d+)?)\s*odds?", t)

    if odds_range:
        min_odds, max_odds = float(odds_range.group(1)), float(odds_range.group(2))
    elif at_least:
        min_odds = float(at_least.group(1))
        max_odds = 100_000.0
    elif max_only:
        max_odds = float(max_only.group(1))
        min_odds = 2.0
    else:
        min_odds, max_odds = 2.0, 20.0

    excluded = re.findall(
        r"(?:avoid|exclude|without|no)\s+((?:[A-Z][a-z]*(?:\s+[A-Z][a-z]*)*)+)",
        text,
    )
    excluded_teams = [t.strip() for t in excluded]

    markets: list[str] = []
    if re.search(r"double\s*chance", t):
        markets.append("double_chance")
    if re.search(r"goals?|over.?under|o/u|goal\s+market", t):
        markets.append("over_under_goals")
    if re.search(r"corners?", t):
        markets.append("corners")
    if re.search(r"btts|both\s+teams", t):
        markets.append("btts")
    if re.search(r"\bresult\b|1x2|win.loss|\bwin\b", t):
        markets.append("result")

    if re.search(r"3\s*(?:-|\s)?in\s*(?:-|\s)?a\s*row|three\s*in\s*a\s*row", t):
        markets.append("three_in_a_row")

    return UserPreferences(
        max_total_odds=max_odds,
        min_total_odds=min_odds,
        excluded_teams=excluded_teams,
        preferred_markets=markets or ["double_chance", "over_under_goals"],
        raw_text=text,
    )
