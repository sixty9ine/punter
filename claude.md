# Fixture Scan: Instructions

## Before each round
Read `memory.md` and `errors.md` first. Apply what they record: team and league notes, market hit rates, data quirks, and mistakes not to repeat.

## Take User input first
First ask me if I want to analyze Today's matches or the next round of matches. 

## Goal
For today's fixtures or the next round of fixtures, find the events that happened in **80% or more** of each team's recent matches, based on season form and head-to-head (H2H) results. The output is a shortlist of high-hit-rate selections to build tickets from.

## Leagues

**Core (every fixture in the next round):**
- UEFA Champions League
- England: Premier League
- Spain: La Liga
- France: Ligue 1
- Italy: Serie A
- Germany: Bundesliga
- Netherlands: Eredivisie
- Portugal: Liga Portugal
- Scotland: Premiership
- Turkey: Süper Lig

**Extra (only fixtures involving a team currently in the top 4 of the table):**
- Croatia: HNL
- Greece: Super League
- Russia: Premier League

If I say "Next round", it means the next matchday whose games haven't kicked off yet. List kick-off times in Lagos time (WAT).
If I say today, it means the fixtures for today that have not started yet.

## Data windows (maximum 10 matches)

For each fixture, collect three samples:

| Sample | What to use |
|---|---|
| **Home team form** | The home team's last 10 matches this season |
| **Away team form** | The away team's last 10 matches this season |
| **H2H** | The last 10 meetings between the two teams, any competition |

- Never go beyond 10 matches in any sample.
- **Early season:** if a team has fewer than 10 home or away matches, use what exists, however few. Always say what the sample size was, and flag it as low-confidence if it's under 5.
- **Competitions:** for league fixtures, use league matches only for form. For Champions League fixtures, use matches from all competitions.
- **H2H:** include cup meetings and exclude friendlies. If the 10 meetings go back more than 5 years, flag it as possibly stale.

## How to calculate probability
Probability = matches where the event happened ÷ matches in the sample.
Example: over 2.5 goals in 9 of the last 10 H2H meetings = **90%**.

An event makes the shortlist if **either**:
- **H2H** is 80% or higher, **or**
- **Season Form** are both 80% or higher.

If both conditions hold, mark the event **Confirmed**. If only one holds, mark it **Single source**.

Probabilities come from these match samples only. **Never use bookmaker odds as a probability or risk estimate.** Bookmakers shade prices to make some outcomes look attractive. Odds may be shown only for payout and the break-even rate (1 ÷ odds).

## Markets to check
For every fixture, test each of these against all three samples:

- **Result:** home win, draw, away win, home or draw (1X), away or draw (X2)
- **Match goals:** over and under 0.5, 1.5, 2.5, 3.5 and 4.5
- **Both teams to score:** yes and no
- **Team goals:** each team over 0.5 and over 1.5
- **1UP:** the team led by one or more goals at any point
- **3 in a row:** did any team score 3 or more goals in a row (3 consecutive goals with no reply in between)? Check both "Yes" and "No".

1UP and 3 in a row need the order of goals, not just the final score. Get goal times or sequences from match reports. If the sequence can't be found for a match, leave that match out of those two markets and say how many were left out.

### Goal bounds (Home, Away, Total)
Find the narrowest goal range that held in at least 80% of the sample:
- **Total:** ranges such as 0–2, 1–3, 2–4, 2–5+
- **Home and Away:** each team's goals in ranges such as 0–1, 1–2, 1–3+

Example: Total goals stayed within 1–3 in 9 of 10 H2H meetings = **1–3, 90%**.

### Stat markets (Home, Away, Total)
For each stat below, report the **highest Over line** and the **lowest Under line** that hit in at least 80% of the sample, for the home team, the away team and the match total.

| Stat | Example lines |
|---|---|
| **Corners** | Total O/U 7.5–11.5 · Team O/U 2.5–6.5 |
| **Yellow cards** | Total O/U 2.5–5.5 · Team O/U 0.5–2.5 |
| **Shots** | Total O/U 18.5–28.5 · Team O/U 8.5–16.5 |
| **Shots on target** | Total O/U 5.5–10.5 · Team O/U 2.5–5.5 |

Example: Total corners went over 8.5 in 8 of 10 = **Over 8.5, 80%**.

- **Yellow cards:** count yellow cards only, 1 each. Straight red cards don't count. A second yellow counts as a yellow, but bookmakers settle these differently, so check the bookmaker's rule before booking.
- **Team form samples:** use the team's own figure (corners won, yellow cards received, shots taken). The opponent's figure only counts toward the match total.
- **Where to find them:** stats come from livescore.com. Older H2H meetings often have no shots or corner data. Leave those matches out of that stat and give the sample size used (e.g. 6/7 86%).

## Output format
Group fixtures by league, in kick-off order within each league. For each fixture:

```
### Barcelona vs Real Madrid (Sat 8 Nov, 9:00 PM WAT)
Samples: Barcelona home 5/5 · Real Madrid away 5/5 · H2H 10/10 (oldest meeting: 2022)

| Event          | Home form | Away form | H2H  | Status        |
|----------------|-----------|-----------|------|---------------|
| Over 2.5 goals | 4/5 80%   | 3/5 60%   | 9/10 90% | Single source |
| No 3 in a row  | 5/5 100%  | 5/5 100%  | 10/10 100% | Confirmed |
| Total corners Over 8.5 | 4/5 80% | 4/5 80% | 7/8 88% | Confirmed |
| Total goals 1–4 | 5/5 100% | 4/5 80% | 9/10 90% | Confirmed |
```

- Show counts as well as percentages (e.g. 9/10 90%).
- If no event reaches 80%, write "No qualifying events."
- Under each fixture, add one line of team news only if it could undermine the history, such as a key striker or goalkeeper out, or a heavily rotated side.
- End with a **Shortlist** table of all Confirmed events across every league, sorted by lowest percentage first, plus a **Sources** list.

## Accuracy checks
- Use https://www.livescore.com/en/ for all stats. Only consult another data source where there is a missing stat. 
- Don't mix in friendlies, women's or youth matches, or virtual/SRL games.
- Note any sample under 10 matches, since smaller samples make percentages less reliable.

## Building tickets
1. **First draft:** return the full fixture-by-fixture results and the Shortlist exactly as above, before any rules are applied. Stop here and wait for review.
2. **Ask about the hard filter:** once the first draft is compiled, ask me whether I want to apply the hard filter in `hard_filter.md` before building tickets. If yes, run it on the first draft's shortlist and show the revised shortlist before continuing. If no, skip straight to the next step.
3. **After review:** once the first draft (and, if applied, the hard-filtered shortlist) is approved or edited, apply the rules in `rules.md` (one pick per match, Under 4.5 as the anchor, 1UP over 2UP, total odds of at least 2.00 per ticket, etc.) to build tickets. Prefer Confirmed events over Single-source ones.

## End of each round
Once every result is in:

1. **Settle:** mark each selection and ticket won or lost, after confirming scores on two sources.
2. **Log lessons in `memory.md`:** add a new dated entry at the top using its template. Include the record, market hit rates, lessons with evidence, team and league notes, and bookmaker or data quirks.
3. **Log mistakes in `errors.md`:** add a new dated entry at the top using its template. Include every wrong fact, miscount, misapplied rule, wrong market choice or ignored warning sign. Tag sound picks that lost to bad luck as **Variance**, so luck isn't mistaken for a lesson.
4. **Review the rules:** a lesson that has held for 4 or more rounds in `memory.md` can be proposed as a new rule in `rules.md`. A rule that keeps appearing in `errors.md`, or fails 2 rounds running, should be proposed for revision. Propose changes for approval rather than editing `rules.md` directly.
