from __future__ import annotations
import logging
import httpx
from app.models import Ticket

logger = logging.getLogger(__name__)

_SHARE_URL = "https://www.sportybet.com/api/ng/orders/share"
_HEADERS = {
    "Content-Type": "application/json",
    "Origin": "https://www.sportybet.com",
    "Referer": "https://www.sportybet.com/ng/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
}


async def get_booking_code(ticket: Ticket) -> str | None:
    """POST ticket selections to SportyBet's share endpoint and return the booking code.

    No authentication required — SportyBet allows anonymous booking codes.
    """
    selections = []
    for leg in ticket.legs:
        f = leg.fixture
        s = leg.selection

        if not f.event_id or not s.sportybet_market_id or not s.sportybet_outcome_id:
            logger.warning(
                "Skipping leg %s vs %s — missing SportyBet IDs",
                f.home_team,
                f.away_team,
            )
            continue

        selections.append(
            {
                "eventId": f.event_id,
                "marketId": s.sportybet_market_id,
                "specifier": s.sportybet_specifier or None,
                "outcomeId": s.sportybet_outcome_id,
            }
        )

    if not selections:
        logger.warning("No valid selections to book")
        return None

    payload = {"selections": selections}
    logger.info("Booking payload: %s", payload)

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(_SHARE_URL, json=payload, headers=_HEADERS)
            resp.raise_for_status()
            data = resp.json()

        if data.get("bizCode") == 10000:
            code = data.get("data", {}).get("shareCode")
            logger.info("Booking code: %s", code)
            return code

        logger.warning("SportyBet share API returned bizCode %s — full response: %s", data.get("bizCode"), data)
        return None

    except Exception as e:
        logger.warning("Booking code request failed: %s", e)
        return None


def format_fallback(ticket: Ticket) -> str:
    lines = ["Add these to your SportyBet betslip manually:\n"]
    for i, leg in enumerate(ticket.legs, 1):
        f = leg.fixture
        s = leg.selection
        lines.append(
            f"{i}. {f.home_team} vs {f.away_team}\n"
            f"   Market: {s.market_display_name or s.market_type}\n"
            f"   Pick:   {s.selection_name}\n"
            f"   Odds:   {s.odds}"
        )
    lines.append(f"\nTotal odds: {ticket.total_odds:.2f}")
    return "\n".join(lines)
