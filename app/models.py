from __future__ import annotations
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator


class UserPreferences(BaseModel):
    max_total_odds: float = 20.0
    min_total_odds: float = 1.01
    min_legs: int = 2
    max_legs: int = 10
    min_leg_odds: float = 1.05
    max_leg_odds: Optional[float] = None
    risk_style: Literal["safe", "balanced", "aggressive"] = "balanced"
    max_coupons: int = 5
    excluded_teams: list[str] = Field(default_factory=list)
    preferred_markets: list[str] = Field(default_factory=list)
    excluded_markets: list[str] = Field(default_factory=list)
    excluded_outcomes: list[str] = Field(default_factory=list)
    raw_text: str = ""


class StructuredPreferences(BaseModel):
    """Preferences sent by the coupon builder UI. Validated before use."""
    min_total_odds: float = Field(ge=1.01)   # no 2-odds floor, no upper cap
    max_total_odds: float = Field(ge=1.01)
    min_legs: int = Field(default=2, ge=1, le=20)
    max_legs: int = Field(default=10, ge=1, le=20)
    min_leg_odds: float = Field(default=1.05, ge=1.01)
    max_leg_odds: Optional[float] = Field(default=None, ge=1.01)
    risk_style: Literal["safe", "balanced", "aggressive"] = "balanced"
    max_coupons: int = Field(default=5, ge=1, le=10)
    excluded_teams: list[str] = Field(default_factory=list)
    preferred_markets: list[str] = Field(default_factory=list)
    excluded_markets: list[str] = Field(default_factory=list)
    excluded_outcomes: list[str] = Field(default_factory=list)
    # League picker keys (see league_filter.LEAGUE_GROUPS). None = default leagues.
    leagues: Optional[list[str]] = None
    # Cup competitions (FA Cup, Copa del Rey, Coupe de France, Europa League…) in the same timeframe.
    include_cups: bool = False
    # Ticket window. None = no time limit.
    timeframe: Optional[Literal["weekend", "week", "more"]] = None
    # Start the timeframe window from today/now instead of waiting until Friday.
    include_today: bool = False

    @model_validator(mode="after")
    def _check(self) -> "StructuredPreferences":
        if self.min_total_odds > self.max_total_odds:
            raise ValueError("min_total_odds must be <= max_total_odds")
        if self.min_legs > self.max_legs:
            raise ValueError("min_legs must be <= max_legs")
        if self.max_leg_odds is not None and self.min_leg_odds > self.max_leg_odds:
            raise ValueError("min_leg_odds must be <= max_leg_odds")
        # Exclude wins: a market in both lists is removed from preferred.
        self.preferred_markets = [m for m in self.preferred_markets if m not in self.excluded_markets]
        self.excluded_teams = [t.strip() for t in self.excluded_teams if t.strip()]
        self.excluded_outcomes = [o.strip() for o in self.excluded_outcomes if o.strip()]
        return self

    def to_prefs(self) -> UserPreferences:
        return UserPreferences(
            min_total_odds=self.min_total_odds,
            max_total_odds=self.max_total_odds,
            min_legs=self.min_legs,
            max_legs=self.max_legs,
            min_leg_odds=self.min_leg_odds,
            max_leg_odds=self.max_leg_odds,
            risk_style=self.risk_style,
            max_coupons=self.max_coupons,
            excluded_teams=self.excluded_teams,
            preferred_markets=self.preferred_markets,
            excluded_markets=self.excluded_markets,
            excluded_outcomes=self.excluded_outcomes,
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
    avg_leg_odds: float = 0.0
    risk_style: str = "balanced"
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
    fixtures: list[Fixture] = Field(default_factory=list)
