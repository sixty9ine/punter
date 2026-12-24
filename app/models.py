from __future__ import annotations
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator


class UserPreferences(BaseModel):
    max_total_odds: float = 20.0
    min_total_odds: float = 2.0
    excluded_teams: list[str] = Field(default_factory=list)
    preferred_markets: list[str] = Field(default_factory=list)
    excluded_markets: list[str] = Field(default_factory=list)
    raw_text: str = ""


class StructuredPreferences(BaseModel):
    """Preferences sent by the slider UI. Validated before use."""
    min_total_odds: float = Field(ge=2.0)   # no upper cap: users can type any odds
    max_total_odds: float = Field(ge=2.0)
    excluded_teams: list[str] = Field(default_factory=list)
    preferred_markets: list[str] = Field(default_factory=list)
    excluded_markets: list[str] = Field(default_factory=list)
    # League picker keys (see league_filter.LEAGUE_GROUPS). None = default leagues.
    leagues: Optional[list[str]] = None
    # Cup competitions (FA Cup, Copa del Rey, Coupe de France, Europa League…) in the same timeframe.
    include_cups: bool = False
    # Ticket window. None = no time limit.
    timeframe: Optional[Literal["weekend", "week", "more"]] = None

    @model_validator(mode="after")
    def _check(self) -> "StructuredPreferences":
        if self.min_total_odds > self.max_total_odds:
            raise ValueError("min_total_odds must be <= max_total_odds")
        # Exclude wins: a market in both lists is removed from preferred.
        self.preferred_markets = [m for m in self.preferred_markets if m not in self.excluded_markets]
        self.excluded_teams = [t.strip() for t in self.excluded_teams if t.strip()]
        return self

    def to_prefs(self) -> UserPreferences:
        return UserPreferences(
            min_total_odds=self.min_total_odds,
            max_total_odds=self.max_total_odds,
            excluded_teams=self.excluded_teams,
            preferred_markets=self.preferred_markets,
            excluded_markets=self.excluded_markets,
        )


class Fixture(BaseModel):
    event_id: str
    home_team: str
    away_team: str
    kick_off_utc: Optional[datetime] = None
    league: str = ""


class MarketSelection(BaseModel):
    event_id: str
    market_type: str
    market_display_name: str = ""
    selection_name: str
    odds: float
    sportybet_outcome_id: str = ""
    sportybet_market_id: str = ""
    sportybet_specifier: str = ""


class TicketLeg(BaseModel):
    fixture: Fixture
    selection: MarketSelection
    reasoning: str
    analysis_id: Optional[str] = None   # fetch /api/analysis/{id} for the reasoning behind this leg


class Ticket(BaseModel):
    legs: list[TicketLeg]
    total_odds: float
    booking_code: Optional[str] = None
    fallback_text: Optional[str] = None


class GoalEvent(BaseModel):
    minute: float          # 67 = 67'; stoppage time 90+3 = 90.03 (sorts before 91)
    side: str              # "home" or "away": the side whose score went up


class MatchResult(BaseModel):
    home_team: str
    away_team: str
    home_goals: int
    away_goals: int
    date_str: str = ""
    home_id: str = ""      # stats API team IDs (same IDs livescore uses)
    away_id: str = ""
    kickoff: str = ""      # yyyymmddhhmmss from the stats API
    goals: Optional[list[GoalEvent]] = None   # goal order; None = not available


class FixtureStats(BaseModel):
    home_form: list[MatchResult] = Field(default_factory=list)
    away_form: list[MatchResult] = Field(default_factory=list)
    h2h: list[MatchResult] = Field(default_factory=list)
    home_sample_low: bool = False
    away_sample_low: bool = False
    h2h_sample_low: bool = False
    hit_rates: dict[str, float] = Field(default_factory=dict)      # market → most cautious rate
    qualified: list[str] = Field(default_factory=list)              # markets that pass the gate


class CurateRequest(BaseModel):
    # Either prose (parser path, fallback) or structured slider preferences.
    text: str = ""
    preferences: Optional[StructuredPreferences] = None


class CurateResponse(BaseModel):
    preferences: UserPreferences
    tickets: list[Ticket]
    scrape_timestamp: datetime
    warnings: list[str] = Field(default_factory=list)
    fixture_count: int = 0
