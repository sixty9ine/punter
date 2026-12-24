# New punter: slider-based workflow

Exploration folder. The current app takes a plain-English preference string in `frontend/index.html` (`#pref-input`) and turns it into a `UserPreferences` object via `app/parser/preference_parser.py`. This workflow replaces that free-text step with sliders and selectors.

## Inputs

| Input | Control | Range / options | Default | Required |
|---|---|---|---|---|
| Total odds | Dual-handle slider (2.00 – 100.00, linear) plus typed boxes with no upper cap | 2.00 – 100.00 (slider) | 2.00 – 20.00 | Yes |
| Excluded teams | Multi-select chips | team list | none | Optional |
| Preferred markets | Multi-select chips | the 9 market enums | none | Optional |
| Markets to exclude | Multi-select chips | the 9 market enums | none | Optional |

### Decisions

- **Odds scale:** linear, in decimal steps (e.g. 2.05, 2.10). No log scale.
- **Preferred and excluded markets are optional.** Empty lists must not break the app. An empty preferred list means "no preference, use all markets". An empty exclude list means "exclude nothing".
- **Overlapping markets resolve automatically.** If a market is in both lists, it is removed from the preferred list and kept in the exclude list. Exclusion wins because it is the explicit "never" choice.

## Parser

- The Claude parser (`app/parser/preference_parser.py`) stays as a fallback for now.
- Plan: once the slider format works end to end without it, remove the parser.

## Open items

- [ ] Decide whether to remove the Claude parser fallback, after the slider format works without it. Revisit later.

## Backend connection

- The page posts to `POST /api/curate` with body `{"preferences": {...}}`. The request skips the Claude parser.
- The prose body `{"text": "..."}` still works and still uses the parser fallback.
- The server validates the payload (`StructuredPreferences` in `app/models.py`): odds at least 2 with no upper cap, min ≤ max, and a market in both lists is resolved to excluded. Invalid input returns 422 before any scraping starts.
- The page is served at `/slider/` (mounted in `app/main.py`).

## Payload

```json
{
  "preferences": {
    "min_total_odds": 2.0,
    "max_total_odds": 20.0,
    "excluded_teams": [],
    "preferred_markets": [],
    "excluded_markets": []
  }
}
```

- Excluding a market follows the same family rules as preferred markets: excluding `double_chance` also excludes `double_chance_total` and `double_chance_1up`.

## Stats fixes and 3 in a row

- **Home-win form rate:** a form sample now counts a home-role "home win" as the team winning, in any venue, rather than only home wins over all matches. An away-role "away win" counts as the team winning. The "lost" outcome is used for the opposite market in each role.
- **H2H orientation:** results and team goals are read from each team's own side of the past match, not from the venue-home column. This also fixes the team-goals markets (home/away over 0.5 and 1.5).
- **3 in a row:** added to the preferred-markets list only (`preferredOnly` in `app.js`). It's mapped in `market_map.py` as `three_in_a_row`, and the parser recognises it. SportyBet's exact market name is not verified, and the stats code can't compute a hit rate for it because it needs goal sequences. It therefore gets the −5 "no qualifying history" penalty, offset by the +10 preferred bonus.
- Names are normalised in `app/algorithm/names.py`, shared by the scraper and the probability code.

## League filter

`app/algorithm/league_filter.py` keeps only the leagues in CLAUDE.md. It runs in the curate route right after scraping.

- **Core leagues:** every fixture is kept. Labels are matched on country plus competition, e.g. "England: Premier League". Lookalike names are excluded (La Liga 2, Ligue 2, Brazil Serie A, NIFL Premiership, Austria Bundesliga, AFC Champions League).
- **Extra leagues** (Croatia HNL, Greece Super League, Russia Premier League): kept only when one team is in the top 4. They have no competition ID yet, so their fixtures are skipped with a warning. Russia has no livescore coverage per `team_ids.md`.
- **Warnings:** the number of skipped fixtures and examples of skipped league names appear in the ticket warnings.
- The league labels come from SportyBet's `pcUpcomingEvents` (country + competition). The scraper now loads the football page to trigger it, and copies group names onto events.

Verified in a live run: Premier League, Champions League, LaLiga, Bundesliga and Serie A fixtures came through. EFL Cup, Supercoppa and Nations League were skipped.

### Open gaps found during the live run

- **Coverage:** `pcUpcomingEvents` returns 100 events per page (`totalNum` 953). The first page covered only five core leagues. Ligue 1, Eredivisie, Liga Portugal, Scottish Premiership and Süper Lig were missing. Paging or per-league requests are needed.
- **Stats team IDs:** the competition endpoint returns only the top 6 rows of its table, so most teams can't be matched to an ID. Stats still don't run for most fixtures. A full team list source is needed.
- **Team name aliases:** "Man Utd" doesn't match "Manchester United". Aliases are needed.
- Team history parses (Arsenal returns 376 matches, newest first). Whether it includes all competitions is not yet verified.

## League picker and timeframe

- **Select Preferred Leagues…:** Top European leagues (Champions League, Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Premiership, Süper Lig), Saudi Pro League, and Others+ (Croatia HNL, Greece Super League, Russia Premier League, top-4 teams only). By default the Top European and Saudi leagues are checked, and Others+ is not.
- **Timeframe:** Weekend (Friday to Sunday), One week (Friday to next Friday), or More than one week (Friday to the Friday after next). The page shows the Lagos dates the window covers. The anchor is this weekend's Friday if today is Friday to Sunday, otherwise the next Friday. Matches that have already kicked off are dropped.
- **Payload:** `leagues` (league keys) and `timeframe` (`weekend` / `week` / `more`). The server rejects unknown league keys with 422. Both fields are optional, and omitting them keeps the old default leagues with no time limit.
- **Coverage:** the scraper now pages through `pcUpcomingEvents` (100 matches per page) using the browser's request API, which shares the page's cookies. A live run read 1,038 fixtures, against the 54 the first page gave.

### Known gaps

- **Stats:** the team list comes from the competition endpoint, which returns only the top six table rows. In the live run only 8 of 89 picked fixtures could be matched for form and H2H.
- **DC 1UP:** it still doesn't appear on the picked matches. The log doesn't show whether SportyBet offers it on these fixtures.
- **Others+:** the top-4 check needs a standings source, and there isn't one for these three leagues yet, so their fixtures are skipped.
- **Interpretation:** I read "Others+" as the three extra leagues, and "More than one week" as Friday to the Friday after next. Tell me if you meant something else.

## Minimum leg price

There is no leg-count setting. Odds are the only size filter: the builder adds the best-scoring legs that fit under the ceiling until the ticket reaches 80% of it (`TARGET_FRACTION` in `ticket_builder.py`), and needs at least two legs.


- **Minimum leg price 1.10:** any selection below 1.10 is excluded (`MIN_LEG_ODDS` in `scorer.py`).
- **Minimum odds are enforced.** A ticket below the minimum is never returned.
- **No tolerance over the ceiling.** A ticket within the ceiling beats a relaxed one. The relaxed pass (+0.50) is used only when nothing fits inside the ceiling.
- **Fit failures explain themselves.** If the floor can't be met under the ceiling, the warning says so.



## Status

- Slider UI in `index.html`, `style.css` and `app.js`, connected to `/api/curate`.
- Backend changes: `models.py`, `scorer.py`, `ticket_builder.py`, `api/routes.py`, `main.py`.
- Tested: validation rejects bad input; excluded teams and markets are respected; the 10+ flag is passed through; the prose path still works; the page's Build flow renders tickets (browser test with a mocked response).
- Not tested live: the real SportyBet scrape and booking code generation, because they hit external sites. Use the page to run the real flow.
- Open items: whether to remove the Claude parser fallback.
