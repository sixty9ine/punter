"""Append-only log of every ticket the app generates.

One JSON object per line in data/ticket_history.jsonl. Each record is one ticket.
Settlement fields (result, settled_at) are written as null and filled in later,
once the matches have finished.
"""
from __future__ import annotations
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.models import Ticket, UserPreferences

logger = logging.getLogger(__name__)

HISTORY_PATH = Path(__file__).resolve().parent.parent / "data" / "ticket_history.jsonl"


def _ticket_record(
    ticket: Ticket,
    prefs: UserPreferences,
    batch_id: str,
    generated_at: datetime,
    fixture_count: int,
) -> dict:
    return {
        "ticket_id": str(uuid.uuid4()),
        "batch_id": batch_id,
        "generated_at": generated_at.isoformat(),
        "booking_code": ticket.booking_code,
        "total_odds": ticket.total_odds,
        "leg_count": len(ticket.legs),
        "fixture_count": fixture_count,
        "preferences": prefs.model_dump(mode="json"),
        "legs": [
            {
                "event_id": leg.fixture.event_id,
                "home_team": leg.fixture.home_team,
                "away_team": leg.fixture.away_team,
                "league": leg.fixture.league,
                "kick_off_utc": leg.fixture.kick_off_utc.isoformat() if leg.fixture.kick_off_utc else None,
                "market_type": leg.selection.market_type,
                "selection": leg.selection.selection_name,
                "odds": leg.selection.odds,
                "reasoning": leg.reasoning,
                "sportybet_market_id": leg.selection.sportybet_market_id,
                "sportybet_outcome_id": leg.selection.sportybet_outcome_id,
                "sportybet_specifier": leg.selection.sportybet_specifier,
                "result": None,
            }
            for leg in ticket.legs
        ],
        "result": None,
        "settled_at": None,
    }


def log_tickets(
    tickets: list[Ticket],
    prefs: UserPreferences,
    fixture_count: int,
    path: Optional[Path] = None,
) -> int:
    """Append one record per ticket. Returns the number written. Never raises."""
    if not tickets:
        return 0
    target = path or HISTORY_PATH
    generated_at = datetime.now(tz=timezone.utc)
    batch_id = str(uuid.uuid4())
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as fh:
            for ticket in tickets:
                record = _ticket_record(ticket, prefs, batch_id, generated_at, fixture_count)
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return len(tickets)
    except Exception:
        logger.exception("Could not write ticket history to %s", target)
        return 0
