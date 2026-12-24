# Hard Filter

A second filter, applied only on request, after the first draft (the 80%+ shortlist from `claude.md`'s method) is compiled and before `rules.md` is used to build tickets. It re-examines each shortlisted event more strictly and can downgrade or drop picks that pass the 80% bar but are weak for other reasons.

## How to apply

Go through every Confirmed and Single-source event in the first draft's Shortlist and re-test it against the 9 checks below. For each event, record:
- **Pass** — holds up, keep as-is.
- **Downgrade** — still usable but weaker than the first draft implied; say why.
- **Drop** — fails the check; remove from the shortlist that feeds ticket-building.

Show the before/after for every event that changes status, not just a final list, so the first draft and the filtered result can be compared.

## The 9 checks

1. **Split by venue.** Judge the home team on its home games only and the away team on its away games only — not a combined "last 10 anywhere" figure. If the first draft's sample was venue-agnostic, re-pull it venue-split before judging.
2. **Split H2H by venue.** Count only meetings played at today's ground. If fewer than 3 such meetings exist, treat the H2H leg as weak evidence — it can support a Downgrade but shouldn't alone keep a pick at full confidence.
3. **Weigh opponent strength.** A perfect record built against weak teams doesn't carry over to a mid-table or top-half opponent. Discount a sample accordingly if today's opponent is clearly stronger than the teams that produced the record.
4. **Check both sides of a result pick.** "Team A win" needs A winning often *and* B losing often, in the same venue split. If either side is only near 50%, skip the pick.
5. **Watch the near-misses.** Look for stats in the 60–79% range that cut against the pick — e.g. the favourite conceding in 7 of 11. Two or more such near-misses means drop or downgrade the pick, even though it cleared 80% itself.
6. **Recent form outweighs older form.** If the last 5 games disagree with the full 10, trust the last 5, or skip the pick if they conflict sharply.
7. **Flag fixture congestion.** Be wary of a team playing its third game in about 8 days, or a game right after a midweek fixture — especially for win picks on the favourite.
8. **Respect strong defences.** If the underdog concedes about 1 goal per game or less, avoid "favourite win," "favourite scores 2+," and high-goal lines against them.
9. **Prefer one-sided picks over results.** Markets like "Team scores," "Over 1.5," or "Under 4.5" are safer than "Team wins" — where a result pick and a one-sided pick both clear the bar, prefer the one-sided pick.

## Output

A revised shortlist (Pass / Downgrade / Drop per event, with the reason for any change) that replaces the first draft's shortlist as the input to `rules.md`'s ticket-building step.
