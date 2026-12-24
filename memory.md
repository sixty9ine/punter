# Memory: What We've Learned

At the end of each round, add a dated entry with the newest at the top. Record what the results taught us: patterns, team and league tendencies, market hit rates, and bookmaker or data quirks. Mistakes go in `errors.md`, not here.

A lesson that holds across 4 or more rounds can be promoted to a rule in `rules.md`. A rule that fails 2 rounds running should be reviewed.

## Entry template

```
## Round: <dates> (<leagues covered>)
Record: <selections won>/<selections picked> · Tickets: <won>/<placed> · PNL: ₦<amount>

### Market hit rates
| Market | Won / picked | Notes |
|---|---|---|

### Lessons
- <lesson> (evidence: <match, score, data>)

### Team and league notes
- <team or league>: <tendency observed>

### Bookmaker and data notes
- <quirk>
```

---

## Round: 3-4 Nov 2026 (UEFA Champions League Matchday 4, both nights — expanded from "today" at user request)
Record (our shortlist): 40/52 events won (77%) · User's actual tickets: 20/20 selections won, 2/2 tickets won (₦2,000 stake → ₦29,236.13 return on one ticket) · First round to use the new `hard_filter.md` second-pass filter, and first round settled with full goal-by-goal access (user pointed out livescore.com shows the goal sequence on the match page itself, no extra clicks needed).

### Market hit rates
| Market | Won / picked | Notes |
|---|---|---|
| Match Over 0.5 goals | 16/17 | Only loss: Bodø/Glimt 0-0 Lille, despite both teams scoring in every one of their last 10 — Variance, no missed signal |
| Match Over 1.5 goals | 11/11 | |
| Match Over 2.5+ goals / Under 4.5 | 5/5 | |
| Team-specific Over 0.5 goals | 6/9 | Weaker than match-total — team markets fail more often even when the match-total holds (e.g. Shakhtar/Aston Villa/Atlético all failed to score despite the match going Over) |
| Result/double-chance picks (1X, X2, win) | 2/5 | Both losses came from the two fixtures where our shortlist's only options were result-type, not one-sided — direct evidence for rules.md's "prefer one-sided" rule |
| User's 1UP/2UP/3-in-a-row/Double-Chance-1UP picks | 20/20 | Not computed by our own research this round (data gap, see below), but clearly the user's own judgment or a generally safer market class — worth real investment |

### Lessons
- **1UP/2UP/3-in-a-row remain the biggest gap in this project's methodology.** Three straight rounds now where this data was never gathered (flagged each time as "not completed, scale of per-match report pages"), and this round gave direct evidence it matters: the user's "No 3-in-a-row" pick on Bodø/Glimt v Lille won specifically *because* the match finished 0-0 — the exact result that broke our own Match Over 0.5 pick for that fixture. These markets are structurally safer (satisfied by in-game states, not just final score) and deserve the research investment. **livescore.com's match page shows the full goal-by-goal Events/Commentary timeline right on the page (no extra clicks)** — per the user's tip, this removes the main excuse for skipping sequencing data going forward.
- **Team-specific goal markets (e.g. "Aston Villa Over 0.5 scored") are meaningfully less reliable than match-total markets built from the same samples**, even in the same fixture where the match-total pick won. Don't treat a team's own-goals figure as having the same reliability as the match total just because it's drawn from the same sample.
- **A hard-filter Drop or Downgrade is a risk call, not a prediction of loss.** Both this round's Downgrade (Atlético v Bayern) and Drop (Slavia v Arsenal, "Arsenal avoid defeat") would have won anyway — the underlying risk they flagged (Bayern's away scoring isn't automatic; Slavia's home win rate is real) was still genuine and sound reasoning, it just didn't materialize this time. Don't read a correct process + a winning result together as proof the caution was unnecessary.
- **Extreme blowouts happen even to well-supported reads.** Lens 1-9 Como — we'd correctly flagged Como's strong form (4th in Serie A, lost just 2 of 10) but nothing suggested a 9-goal away haul. Worth remembering raw form data doesn't bound the *margin*, only the direction.
- **Booking codes can't be reloaded once matches are settled** — SportyBet's booking-code loader is for pre-match staking only; once games finish it returns "The code is invalid" (sometimes with a more specific "2 or fewer valid selections" message). To review a settled ticket, use `sportybet.com/ng/m/verify_bet` with the code in the "Verify Code" field — but this requires being logged into the account, which we don't do. The user sharing screenshots of their own settled tickets is the reliable path.

### Team and league notes
- Fenerbahçe came back from behind at home to beat Liverpool 3-2 — a real comeback, worth remembering before writing off a home side that concedes first.
- Bayern Munich's away form isn't the automatic 100% their full-season figure implied — venue-split, one real blemish exists (0-0 at Schalke) even in a season this strong.
- Man Utd, despite being winless in 9 across all competitions, beat Roma 3-2 in this round — a reminder that "bad run" data doesn't mean a team can't still win a single match.

### Bookmaker and data notes
- Confirmed again: livescore.com and ESPN both display times 6 hours behind WAT in this environment.
- livescore.com's search UI remains unreliable (~50% of click attempts misfire or land on the wrong element); when it works, team pages and match pages are reliable — the friction is specifically in search/navigation, not the data itself.
- ESPN's ticket/schedule-list anomalies (flagged in the previous round) did not recur as serious issues in the fixtures actually used for the hard-filter deep dives this round.

---

## Round: 1 Nov 2026 (today-scope: EPL, La Liga, Ligue 1, Serie A, Bundesliga, Eredivisie, Liga Portugal, Turkey, Greece)
Record: 14/14 selections · Tickets: 3/3 · First round run under the new "today" scope and the livescore.com-primary methodology.

### Market hit rates
| Market | Won / picked | Notes |
|---|---|---|
| Over 0.5 goals | 11/11 | Every Over 0.5 pick won, including Levadiakos v Aris where Levadiakos themselves hadn't scored all season (Aris did the scoring) |
| Under 4.5 goals | 3/3 | Anchor leg in every ticket, as rules.md prescribes |

### Lessons
- Over 0.5 goals hits very reliably (11/11 this round) but is typically priced so short (often 1.01–1.08) that it contributes almost nothing to total ticket odds — a ticket built mostly from Over 0.5 legs may need many more legs than expected to clear rules.md's 2.00 odds floor. Prefer Under 4.5 or other mid-odds markets as the bulk of a ticket where they qualify, and treat Over 0.5 as a free-ish top-up leg, not the backbone.
- A "team hasn't scored all season" flag (Levadiakos) does not invalidate an Over 0.5 goals pick on the match — that team's opponent can still supply the goal. The flag matters for team-specific goal markets (e.g. "Levadiakos Over 0.5"), not match-total markets.
- ESPN's schedule-by-date pages had real, repeated data-integrity problems this session: CSKA Moscow listed in two simultaneous fixtures, a Dinamo Moscow v Fakel Voronezh match pulled from the "1 Nov" schedule query but dated 7 Nov on its own match page, Lecce listed in two matches the same day (one FT, one future), and Rio Ave's own team pages showing no match at all for a day it demonstrably played. None of these were subtle — always cross-check an ESPN schedule-list anomaly against the specific match page, or against livescore.com, before trusting it.
- livescore.com's league-overview "Results" preview widget is frequently stale/cached and omits today's finished matches even when the homepage live feed and team-specific pages correctly show them as FT. For settling today's results, go to the specific team's page (via the in-site search) or the homepage's live/today feed, not the league overview's "Results" section.
- livescore.com has zero coverage of Russian football (searching "Russia" or any Russian club returns nothing) — confirmed again this round. ESPN is the only fallback, but see the data-integrity note above; Russia picks should stay low-priority/Single-source-only until a better source is found.

### Team and league notes
- Levadiakos (Greece): came into the round with 0 goals scored in 8 league matches (0W-3D-5L) and then won 3-0 away at Aris — a complete form reversal, worth flagging as noise rather than a trend until a second data point confirms it.
- Panathinaikos: league's best defence (4 conceded in 8) heading into their win over AEK Athens.

### Bookmaker and data notes
- sportybet.com/ng displays all times 6 hours behind WAT in this environment (same root cause as the livescore.com/ESPN timezone quirk — the browser's locale defaults to US Eastern). Apply +6h consistently across all three sites.
- sportybet.com's UI (search, match-row clicks) was unreliable for automated browser interaction this session — roughly half of click attempts silently failed or landed on the wrong element. Booking-code generation was not completed as a result; picks were settled and reported without ever placing/booking them on SportyBet.

---

## Round: 31 Oct–1 Nov 2026 (EPL, La Liga, Serie A, Bundesliga, Eredivisie, Liga Portugal, Scotland, Turkey)
Saturday record: 37/42 selections · Tickets: 0/3 (all lost on Saturday legs) · Sunday ticket VL9DRV pending

### Market hit rates (Saturday)
| Market | Won / picked | Notes |
|---|---|---|
| Under 4.5 | 10/10 | Survived two 2–2s and a 3–1 |
| 1UP | 5/5 | Won for Fenerbahçe, who led and then lost 1–2 |
| Match Over 0.5 | 3/3 | |
| Team Over 0.5 | 5/6 | Celta shut out 3–0 away at Rayo |
| Over 1.5 | 6/8 | Both losses came against strong, organised defences |
| Double chance | 3/4 | Fenerbahçe 1X lost when they led and then lost |
| 2UP | 1/2 | Feyenoord only ever led 1–0 |
| Other | 4/4 | Under 3.5, team Over 1.5, win, no 3 in a row |

### Lessons
- Short-priced Overs (1.13–1.15) can lose to one early goal and a well-organised defence. Evidence: Man City 0–1 Brighton (City had 21 shots and 1.92 xG), Ajax 1–0 AZ (AZ had 19 shots).
- 2UP needs a favourite that scores early. Evidence: Feyenoord only led from the 59th minute and drew 1–1, while Barça 2UP won comfortably at 6–1.
- Against a bottom side, double chance beats 1UP. A draw where the favourite never leads is likelier than the favourite leading and then losing.
- How picks are grouped into tickets swings results. The same 20 picks returned −₦7,094 in kick-off order and +₦3,280 in sheet order.
- Under 4.5 is the most reliable market observed so far.

### Team and league notes
- Brighton: best Premier League defence (6 clean sheets). They stopped City's 24-game scoring run.
- Feyenoord: keep dropping points at home despite dominating, with 69% possession and 15 shots against Sittard.
- Liverpool v Arsenal: no team has scored 3 in a row in the last 10 meetings, and 9 of 10 went Under 4.5.
- Braga: lost 3 league games in a row and drew 2–2 at home with Famalicão in the cup on 29 Oct.
- Strasbourg: 16th with four straight league losses, yet priced as favourites at home.

### Bookmaker and data notes
- SportyBet allows at most 50 selections per booking code.
- SportyBet blocks some scripted API paths. Booking works through the page's own `/orders/share` endpoint.
- Sofascore can't be fetched from this environment. Sky Sports, ESPN and VAVEL work.
- Sources disagree. ESPN showed Bayern v Dortmund at 2–1 live, but it finished 2–2. Always confirm on a second source.
- Bookmaker odds include margin and are shaded toward popular picks. Never use them as probability.
