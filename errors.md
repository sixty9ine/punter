# Errors: Mistakes and Errors in Judgment

At the end of each round, log every mistake, newest first. A mistake is a wrong fact, a miscount, a misapplied rule, a wrong market choice, or a judgment that ignored evidence we had. Read this file before starting each round so the same mistake isn't repeated.

Log losses to bad luck only when the pick itself was sound (e.g. high xG, no warning signs). Tag those **Variance**, so luck isn't mistaken for a lesson.

## Entry template

```
## Round: <dates>
| # | Type | What happened | Impact | Fix / prevention |
|---|---|---|---|---|
```

**Types:**
- **Data:** a wrong fact, score or time
- **Count:** wrong arithmetic or tally
- **Rule:** a rule misapplied or stretched
- **Market:** the wrong market chosen for the situation
- **Judgment:** a warning sign was ignored
- **Process:** a step was skipped
- **Variance:** a sound pick that lost

---

## Round: 3-4 Nov 2026 (UEFA Champions League Matchday 4)

| # | Type | What happened | Impact | Fix / prevention |
|---|---|---|---|---|
| 1 | Variance | Bodø/Glimt v Lille — Match Over 0.5 goals picked at 100%/100% Single-source, match finished 0-0. | One shortlist leg lost (not bet by the user). | None — the data gave no warning sign. Logged as Variance, not a process fix. |
| 2 | Variance | Man Utd v Roma — "Man Utd fail to win" picked at 90% (winless in 9 across all competitions), Man Utd won 3-2. | One shortlist leg lost (not bet by the user). | None — sound read on the data available. Also never venue-split-verified since it had no one-sided alternative; worth remembering that an un-verified pick carries extra risk even when it's the only option. |
| 3 | Process | Settling the round required discovering, mid-session, that SportyBet booking codes can't be reloaded once matches are finished — tried twice with careful re-entry before realizing it was a site limitation, not a typo. | Wasted several tool calls before the user pointed out the correct `verify_bet` endpoint; that endpoint then turned out to require login anyway. | Recognize "The code is invalid" on an already-settled fixture as a signal to stop retrying and ask the user for the data directly, rather than re-attempting the same load. |

---

## Round: 1 Nov 2026 (today-scope)

| # | Type | What happened | Impact | Fix / prevention |
|---|---|---|---|---|
| 1 | Process | Flagged FC Groningen vs Sparta Rotterdam as needing removal from Ticket C (it went live mid-build) but never actually edited the ticket file to drop it — the leg sat in the file as if still included. | Would have caused confusion settling the ticket; caught and fixed only when checking results. | When a leg is flagged for removal, edit the file in the same turn, not just note it in prose. |
| 2 | Process | Relied on ESPN schedule-by-date pages without cross-checking, which produced a wrong-dated fixture (Dinamo Moscow v Fakel Voronezh showed as 1 Nov on the list but 7 Nov on its own match page) and a double-listed team (CSKA Moscow, Lecce) in the earlier research pass. | Could have led to staking on a match that wasn't actually happening that day. | Treat any ESPN schedule-list entry for a smaller/less-covered league as unconfirmed until cross-checked against the match's own page or a second source (livescore.com where available). |
| 3 | Variance | None — every selection this round won. Logged for completeness: a clean round like this is itself a reason to look harder for a mistake before assuming the process is flawless. | N/A | N/A |

---

## Round: 31 Oct–1 Nov 2026

| # | Type | What happened | Impact | Fix / prevention |
|---|---|---|---|---|
| 1 | Data | Said Chelsea v Man Utd started in about 25 minutes, when it had already started 35 minutes earlier (time-zone slip). | Nearly booked a match that had started | Convert to WAT from a live clock before checking kick-offs |
| 2 | Market | Picked Feyenoord 2UP when 1UP or 1X would have won. Feyenoord score late and drop points at home. | Lost ticket K8055L | Rule 3: only use 2UP for favourites that score early and win big |
| 3 | Judgment | Backed Man City Over 1.5 despite City losing two in a row, a cup meeting with Brighton days earlier, and Brighton having the league's best defence. | Lost ticket PV242Q | Rule 2: run the Over check |
| 4 | Variance | Ajax v AZ Over 1.5 lost 1–0 after an early goal. AZ had 19 shots. | Lost ticket RRXFK8 | Mostly bad luck. Watch Overs in top-of-table games (rule 2) |
| 5 | Count | Said 41 Saturday selections with 36 won, when it was 42 and 37. | Wrong record in the book | Count from the sheet row by row before reporting |
| 6 | Count | Said team Over 0.5 went 7/8, when it was 5/6. Three whole-match Over 0.5 picks had been mixed in. | Wrong market scorecard | Keep team markets and match markets separate |
| 7 | Rule | Stretched rule 3 (1UP over 2UP) to prefer 1UP over double chance for Como and Celtic. | Picks were riskier than the rules called for, until the user caught it | Rule 3 reworded: against double chance, take the higher hit rate |
| 8 | Judgment | Used SportyBet odds as probability estimates (e.g. "draw about 16%"). | Risk was read from shaded prices | Judge risk from match data only. Odds are for payout and break-even only |
| 9 | Process | Booked 58 selections, over SportyBet's 50-selection limit. | The booking had to be redone | Check the selection count before booking |
| 10 | Process | While applying the rules, replaced the user's earlier Liverpool v Arsenal pick ("No team to score 3 in a row") with Under 4.5 without flagging it. | The booking had to be redone | When a rule changes one of the user's own picks, say so before booking |
