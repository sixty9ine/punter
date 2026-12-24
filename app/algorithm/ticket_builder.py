from __future__ import annotations
import math
from datetime import datetime, timezone
from typing import Optional
from app.models import Fixture, FixtureStats, MarketSelection, TicketLeg, Ticket, UserPreferences
from app.algorithm.scorer import score_selection

# Aim each ticket at this share of the odds ceiling. Odds are the only size filter:
# legs are added until the ticket reaches the target, and each leg must keep it under the ceiling.
TARGET_FRACTION = 0.8
MIN_LEGS = 2  # a single selection is not a ticket


def build_tickets(
    fixtures: list[Fixture],
    selections: list[MarketSelection],
    prefs: UserPreferences,
    fixture_stats: Optional[dict[str, FixtureStats]] = None,
) -> tuple[list[Ticket], list[str]]:
    warnings: list[str] = []

    if not fixtures or not selections:
        return [], ["No fixtures or selections available."]

    now_utc = datetime.now(tz=timezone.utc)
    fixtures = [
        f for f in fixtures
        if f.kick_off_utc is None or f.kick_off_utc > now_utc
    ]
    if not fixtures:
        return [], ["No upcoming fixtures found — all available matches have already kicked off."]

    # Index selections by event_id
    sel_by_event: dict[str, list[MarketSelection]] = {}
    for s in selections:
        sel_by_event.setdefault(s.event_id, []).append(s)

    # Score every (fixture, selection) pair; keep top 5 per fixture
    scored: dict[str, list[tuple[Fixture, MarketSelection, float]]] = {}
    for fixture in fixtures:
        # With stats enabled, a fixture with no entry counts as "no analysis".
        stats = (fixture_stats.get(fixture.event_id) or FixtureStats()) if fixture_stats is not None else None
        candidates = []
        for sel in sel_by_event.get(fixture.event_id, []):
            sc = score_selection(fixture, sel, prefs, fixture_stats=stats)
            if not math.isinf(sc):
                candidates.append((fixture, sel, sc))
        candidates.sort(key=lambda x: x[2], reverse=True)
        if candidates:
            scored[fixture.event_id] = candidates[:5]

    eligible = [f for f in fixtures if f.event_id in scored]

    if not eligible:
        return [], ["No eligible fixtures after applying your preferences."]

    tickets: list[Ticket] = []

    # First ticket from all eligible fixtures
    t1, relaxed = _build_one(eligible, scored, prefs, prefs.max_total_odds)
    if relaxed:
        warnings.append(
            f"Relaxed max odds to {prefs.max_total_odds + 0.5:.1f} to find a valid combination."
        )
    if t1:
        tickets.append(t1)

    # Second ticket from the fixtures the first one didn't use
    if t1:
        used = {leg.fixture.event_id for leg in t1.legs}
        remaining = [f for f in eligible if f.event_id not in used]
        if remaining:
            t2, _ = _build_one(remaining, scored, prefs, prefs.max_total_odds)
            if t2:
                tickets.append(t2)

    if not tickets:
        return [], [
            f"Could not build a ticket between {prefs.min_total_odds:.2f} and "
            f"{prefs.max_total_odds:.2f} odds with the prices available. "
            "Try a higher ceiling, a lower minimum, or more leagues."
        ]

    return tickets, warnings


def _build_one(
    fixtures: list[Fixture],
    scored: dict[str, list[tuple[Fixture, MarketSelection, float]]],
    prefs: UserPreferences,
    max_odds: float,
) -> tuple[Ticket | None, bool]:
    relaxed = False
    strict: list[tuple[list[tuple[Fixture, MarketSelection, float]], float]] = []
    loose: list[tuple[list[tuple[Fixture, MarketSelection, float]], float]] = []

    for attempt_max in [max_odds, max_odds + 0.5]:
        # Best-scoring fixtures first
        ordered = sorted(
            fixtures,
            key=lambda f: scored[f.event_id][0][2] if f.event_id in scored else -math.inf,
            reverse=True,
        )

        target_odds = max(prefs.min_total_odds, TARGET_FRACTION * attempt_max)
        legs: list[tuple[Fixture, MarketSelection, float]] = []
        running_odds = 1.0

        for fixture in ordered:
            if running_odds >= target_odds:
                break
            for fix, sel, sc in scored.get(fixture.event_id, []):
                projected = running_odds * sel.odds
                if projected <= attempt_max:
                    legs.append((fix, sel, sc))
                    running_odds = projected
                    break

        valid = len(legs) >= MIN_LEGS and prefs.min_total_odds <= running_odds <= attempt_max
        if valid:
            (loose if attempt_max > max_odds else strict).append((legs, running_odds))
        if any(r >= target_odds for _, r in strict):
            break

    # A ticket inside the ceiling always beats a relaxed one. The relaxed pass is only used
    # when nothing fits inside the ceiling.
    pool = strict or loose
    if not pool:
        return None, relaxed
    legs, running_odds = max(pool, key=lambda c: c[1])
    relaxed = not strict

    ticket_legs = [
        TicketLeg(
            fixture=fix,
            selection=sel,
            reasoning=_reason(fix, sel, prefs),
        )
        for fix, sel, _ in legs
    ]

    total = round(math.prod(leg.selection.odds for leg in ticket_legs), 2)
    return Ticket(legs=ticket_legs, total_odds=total), relaxed


def _reason(fixture: Fixture, sel: MarketSelection, prefs: UserPreferences) -> str:
    parts: list[str] = []
    if sel.market_type in prefs.preferred_markets:
        parts.append("preferred market")
    if not parts:
        parts.append("best available")
    display = sel.market_display_name or sel.market_type.replace("_", " ").title()
    return f"{display}: {sel.selection_name} @ {sel.odds} — {', '.join(parts)}"
