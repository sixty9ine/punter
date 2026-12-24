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
        "avg_leg_odds": ticket.avg_leg_odds,
        "risk_style": ticket.risk_style,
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


def recent_codes(limit: int = 10, path: Optional[Path] = None) -> list[dict]:
    """Return the most recent generated tickets that have a booking_code, newest first."""
    target = path or HISTORY_PATH
    if not target.exists():
        return []
    items: list[dict] = []
    try:
        lines = target.read_text(encoding="utf-8").splitlines()
    except Exception:
        logger.exception("Could not read ticket history from %s", target)
        return []
    for line in reversed(lines):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        code = rec.get("booking_code")
        if not code:
            continue
        items.append({
            "ticket_id": rec.get("ticket_id"),
            "booking_code": code,
            "generated_at": rec.get("generated_at"),
            "total_odds": rec.get("total_odds"),
            "avg_leg_odds": rec.get("avg_leg_odds"),
            "risk_style": rec.get("risk_style") or (rec.get("preferences") or {}).get("risk_style"),
            "leg_count": rec.get("leg_count", len(rec.get("legs") or [])),
            "result": rec.get("result"),
            "legs": [
                {
                    "home_team": l.get("home_team"),
                    "away_team": l.get("away_team"),
                    "league": l.get("league"),
                    "kick_off_utc": l.get("kick_off_utc"),
                    "market_type": l.get("market_type"),
                    "selection": l.get("selection"),
                    "odds": l.get("odds"),
                }
                for l in (rec.get("legs") or [])
            ],
        })
        if len(items) >= limit:
            break
    return items
