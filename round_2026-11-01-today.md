# Fixture Scan — First Draft
Scope: **Today's fixtures** (Sat/Sun 1 Nov 2026) that had not kicked off at time of research. All times Lagos (WAT).

## Data-quality notice
- **Methodology change this round:** form samples are no longer venue-split — each team's last 10 **league** matches this season, any venue (per the updated `claude.md`). 2UP has been removed from the markets list; only 1UP and 3-in-a-row need goal sequencing.
- **livescore.com is now the primary source** and worked well — no CAPTCHA wall, and it carries results, team form, H2H, and match stats all on one site. One major exception: **livescore.com carries no Russian football at all** (searching "Russia" or Russian team names returns nothing) — ESPN was used instead for the Russia section.
- **Timezone quirk, confirmed this session:** this browser environment displays times on both livescore.com and ESPN 6 hours behind WAT (it defaults to US Eastern Time regardless of the match's real location). All kick-off times below have already been corrected (+6h). Worth logging to `memory.md` as a standing environment quirk.
- **Matches that kicked off during research were dropped from scope** (today = not yet started): Falkirk vs Celtic (Scotland), Getafe vs Sevilla (La Liga), Strasbourg vs Auxerre (Ligue 1), Telstar vs Utrecht and Excelsior vs Twente (Eredivisie), Başakşehir vs Samsunspor and Trabzonspor vs Gaziantep (Turkey), Union Berlin vs FC Cologne (Bundesliga), Frosinone vs Torino and Lazio vs Cagliari (Serie A — these two actually went live mid-research).
- **1UP, 3-in-a-row, and all four stat markets (corners/cards/shots/shots-on-target) were only completed for a couple of fixtures** (Liverpool–Arsenal, Kasımpaşa–Beşiktaş, FC Groningen–Sparta got partial 3-in-a-row checks) — full stats/sequencing for every fixture would need per-match stat pages at a scale this pass didn't budget for. Same standing gap as the "next round" report.
- **Data flag:** ESPN's Russian Premier League schedule shows CSKA Moscow listed in two fixtures today (a finished 0-0 vs Gazovik Orenburg, and the not-yet-started CSKA vs Krasnodar) — looks like a schedule mix-up on ESPN's end. Treat CSKA vs Krasnodar as unconfirmed until double-checked.
- Several H2H samples are flagged **stale (>5 years)** below — per claude.md's rule, included but flagged, not excluded.

---

## England: Premier League

### Liverpool vs Arsenal (Sun 1 Nov, 5:30 PM WAT)
Samples: Liverpool 8/8 league matches · Arsenal 8/8 · H2H 9/10 (1 friendly excluded; oldest 9 Oct 2022, not stale)
| Event | Liverpool | Arsenal | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 7/8 88% | 8/8 100% | 8/9 89% | **Confirmed** |
| Match Under 4.5 goals | 8/8 100% | 8/8 100% | 8/9 89% | **Confirmed** |
| Total goals 0–4 | 8/8 100% | 8/8 100% | 8/9 89% | **Confirmed** |
| Liverpool goals 0–2 | 8/8 100% | 7/8 88%* | 9/9 100% | **Confirmed** |
| Liverpool Over 0.5 goals (scored) | 7/8 88% | 3/8 38%† | 8/9 89% | Single source (H2H) |
| No 3 in a row | 7/8 88% | 6/8 75% | 7/7 100% (2 excl.) | Single source (H2H) |
*proxy: Arsenal's own-goals-conceded pattern · †proxy: Arsenal's concede rate.
Checked, did not qualify: Over 1.5/2.5/3.5, BTTS, Arsenal Over 0.5, all Result markets (22–78%, neither path cleared 80%). No team-news flag — both sides look full-strength.

---

## Spain: La Liga

### Racing Santander vs Real Madrid (Sat 1 Nov, 4:15 PM WAT)
Samples: Racing Santander 10/10 league matches · Real Madrid 9/9 · H2H 10/10 (Racing's last top-flight spell before this season ended ~2012 — **flagged likely stale**)
| Event | Racing Santander | Real Madrid | H2H | Status |
|---|---|---|---|---|
| Over 0.5 goals | 10/10 100% | 9/9 100% | 9/10 90% | **Confirmed** |
| Real Madrid Over 0.5 goals (scored) | 8/10 80%* | 8/9 89% | 9/10 90% | **Confirmed** |
| Under 4.5 goals | 6/10 60% | 5/9 56% | 9/10 90% | Single source (H2H) |
| X2 (Real Madrid avoid defeat) | 7/10 70%* | 7/9 78%* | 10/10 100% | Single source (H2H) |
| Real Madrid win | 5/10 50%* | 7/9 78% | 9/10 90% | Single source (H2H) |
*proxy figure. No team-news flag.

### Elche vs Valencia (Sat 1 Nov, 6:30 PM WAT)
Samples: Elche 9/9 · Valencia 9/9 · H2H not retrieved this pass
**No qualifying events** — closest was Valencia Over 0.5 goals 89% vs Elche 78%, neither path clears 80%. Team news: Valencia are 19th, 1W-2D-6L in their last 9 league games, failing to score in 5 of them.

### Athletic Club vs Real Sociedad (Sun 1 Nov, 9:00 PM WAT)
Samples: Athletic Club 9/9 · Real Sociedad 7/7 (2 Europa League games excluded) · H2H 9/10 (1 friendly excluded; spans 2022–2026, not stale)
| Event | Athletic Club | Real Sociedad | H2H | Status |
|---|---|---|---|---|
| Over 0.5 goals | 7/9 78% | 6/7 86% | 8/9 89% | Single source (H2H) |
| Under 4.5 goals | 9/9 100% | 3/7 43% | 8/9 89% | Single source (H2H) |
No team-news flag.

---

## France: Ligue 1

### Lyon vs Angers (Sat 1 Nov, 5:15 PM WAT)
Samples: Lyon (season) 8/10 · Angers (season) 8/10 · H2H 10/10 (oldest 22 Nov 2020 — **6 years, flagged stale**)
| Event | Lyon | Angers | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 7/8 88% | 6/8 75% | 9/10 90% | Single source (H2H) |
| Match Over 1.5 goals | 7/8 88% | 6/8 75% | 8/10 80% | Single source (H2H) |
| Match Under 4.5 goals | 8/8 100% | 6/8 75% | 8/10 80% | Single source (H2H) |
| BTTS — No | 4/8 50% | 4/8 50% | 8/10 80% | Single source (H2H) |
| Lyon win | 4/8 50% | n/a | 8/10 80% | Single source (H2H) |
Goal bounds (H2H): Lyon goals 0–3 in 9/10 (90%); Angers goals 0–1 in 8/10 (80%).

### Paris FC vs AS Monaco (Sat 1 Nov, 5:15 PM WAT)
Samples: Paris FC 8/8 · Monaco 8/8 · H2H **2/2 only** (first two meetings ever between these clubs; 1 friendly excluded) — low-confidence
| Event | Paris FC | Monaco | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 6/8 75% | 8/8 100% | 2/2 100% (low-confidence) | Single source (H2H) |
| Paris FC win | 4/8 50% | n/a | 2/2 100% (low-confidence) | Single source (H2H) |
No other market clears 80% on both current-form sides (closest: Monaco Under 4.5 100% vs Paris FC 75%).

### Marseille vs Toulouse (Sat 1 Nov, 8:45 PM WAT)
Samples: Marseille 8/8 · Toulouse 8/8 · H2H 10/10 (oldest 8 Feb 2020 — **~6.7 years, flagged stale**; includes 1 Coupe de France AET match)
| Event | Marseille | Toulouse | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 8/8 100% | 7/8 88% | 9/10 90% | **Confirmed** |
| Marseille avoid defeat (1X) | 4/8 50% | n/a | 10/10 100% | Single source (H2H) |
Marseille are unbeaten in the last 10 meetings with Toulouse (6W-4D-0L) — strong H2H signal even though current-season form alone doesn't back it (50%).

---

## Italy: Serie A

### Lecce vs Genoa (Sat 1 Nov, 6:00 PM WAT)
Samples: Lecce 9/9 · Genoa 9/9 · H2H 10/10 (oldest ~Aug 2019, incl. 2 Coppa Italia legs — **>7 years, flagged stale**)
| Event | Lecce | Genoa | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 8/9 89% | 9/9 100% | 8/10 80% | **Confirmed** |
| Under 4.5 goals | 7/9 78% | 8/9 89% | 9/10 90% | Single source (H2H) |

### Juventus vs Napoli (Sat 1 Nov, 8:45 PM WAT)
Samples: Juventus 8/8 · Napoli 9/9 · H2H 10/10 (oldest 11 Sep 2021 — **~5.1 years, borderline stale, flagged**)
| Event | Juventus | Napoli | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 8/8 100% | 9/9 100% | 9/10 90% | **Confirmed** |
| Napoli avoid defeat (X2) | n/a | 6/9 67% | 8/10 80% | Single source (H2H) |
Napoli have lost only 1 of the last 10 meetings — but Juventus's own current home form (4W-2D-2L) is mediocre, so the historical dominance may be softening.

### Frosinone vs Torino, Lazio vs Cagliari — excluded
Both kicked off while researching (Frosinone-Torino 0-0 HT; Lazio-Cagliari 1-1 at 47') — dropped per "today = not yet started."

---

## Germany: Bundesliga

### Eintracht Frankfurt vs Hamburger SV (Sun 1 Nov, 5:30 PM WAT)
Samples: Frankfurt 7/7 · Hamburg 7/7 · H2H: only 3 of the "last 10" are non-stale (27 Oct 2026 DFB Cup, 2 May 2026, 20 Dec 2025) — the rest go back to Hamburg's pre-2018 top-flight spell, **flagged stale (>5 years)** and excluded; remaining sample (n=3) too thin to use.
| Event | Frankfurt | Hamburg | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 7/7 100% | 7/7 100% | n/a (sample too small) | Single source (form) |
Checked, did not qualify: Over 1.5 (71%/71%), BTTS (57%/29%), No 3-in-a-row (both <80% on thin resolved samples), all Result markets.
**Team news (significant):** Hamburg have failed to score in 4 of their last 7 league games and lost 3 of those by 5, 5, and 2 goals — a real newly-promoted-side warning sign.

### Union Berlin vs FC Cologne — excluded
Already live (1-0, 40') by the time of research.

---

## Netherlands: Eredivisie

### FC Groningen vs Sparta Rotterdam (Sun 1 Nov, 4:45 PM WAT)
Samples: Groningen 9/9 · Sparta 9/9 · H2H 10/10 (oldest 2 May 2021 — **right at the 5-year line, flagged possibly stale**)
| Event | Groningen | Sparta | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 9/9 100% | 9/9 100% | 10/10 100% | **Confirmed** |
| Match Over 1.5 goals | 9/9 100% | 9/9 100% | 8/10 80% | **Confirmed** |
| Match Over 2.5 goals | 8/9 89% | 9/9 100% | 5/10 50% | Single source (form) |
| BTTS — Yes | 8/9 89% | 8/9 89% | 5/10 50% | Single source (form) |
| Under 4.5 goals | 4/9 44% | 5/9 56% | 8/10 80% | Single source (H2H) |
| No 3 in a row | 3/4 75% (5 excl.) | 3/4 75% (5 excl.) | 8/9 89% (1 excl.) | Single source (H2H) |
| Sparta win | 2/9 22%* | 2/9 22% | 8/10 80% | Single source (H2H) |
| Sparta avoid defeat (X2) | 3/9 33%* | 5/9 56% | 9/10 90% | Single source (H2H) |
**Caution flag:** Sparta's H2H dominance (8 of last 10) is wildly out of step with their current form (2W-3D-4L in last 9, same mediocre record as Groningen). Treat the two H2H-only rows above (Sparta win / X2) as exactly the kind of stale-signal-vs-current-form mismatch past rounds have been burned by — weight them low.

---

## Turkey: Süper Lig

### Kasımpaşa vs Beşiktaş (Sun 1 Nov, 5:00 PM WAT)
Samples: Kasımpaşa 9/9 league matches · Beşiktaş 7/7 · H2H 10/10 (oldest 3 Dec 2021, not stale)
| Event | Kasımpaşa | Beşiktaş | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 8/9 89% | 7/7 100% | 10/10 100% | **Confirmed** |
| No 3 in a row | 7/7 100% (2 excl.) | 4/5 80% (2 excl.) | 6/7 86% (3 excl.) | **Confirmed** |
| Match Over 1.5 goals | 6/9 67% | 7/7 100% | 10/10 100% | Single source (H2H) |
| BTTS — Yes | 6/9 67% | 4/7 57% | 9/10 90% | Single source (H2H) |
| Kasımpaşa Over 0.5 goals | 8/9 89% | n/a | 10/10 100% | Single source (H2H) |
| Beşiktaş Over 0.5 goals | n/a | 6/7 86% | 9/10 90% | Single source (H2H) |
Team news: Beşiktaş are unbeaten in 5/7 league games and scored 6 in their last away league outing; Kasımpaşa are mid-table and unbeaten in 4 of last 5.

### Başakşehir vs Samsunspor, Trabzonspor vs Gaziantep — excluded
Both already live by the time of research.

---

## Portugal: Liga Portugal

### Arouca vs Nacional (Sat 1 Nov, 4:30 PM WAT)
Samples: Arouca 9/9 · Nacional 9/9 · H2H not retrieved this pass
| Event | Arouca | Nacional | Status |
|---|---|---|---|
| Over 0.5 goals | 8/9 89% | 9/9 100% | Single source |
Team news: Nacional have lost 6 of their last 9 league games.

### Académico Viseu vs Rio Ave (Sat 1 Nov, 7:00 PM WAT)
Samples: Viseu 9/9 · Rio Ave 9/9 · H2H not retrieved this pass
| Event | Viseu | Rio Ave | Status |
|---|---|---|---|
| Over 0.5 goals | 9/9 100% | 9/9 100% | Single source |
| Under 4.5 goals | 9/9 100% | 8/9 89% | Single source |
Team news: Rio Ave have scored in only 2 of their last 9 league games — a major attacking drought.

### Marítimo vs Santa Clara (Sat 1 Nov, 7:00 PM WAT)
Samples: Marítimo 8/8 · Santa Clara 9/9 · H2H not retrieved this pass
| Event | Marítimo | Santa Clara | Status |
|---|---|---|---|
| Over 0.5 goals | 8/8 100% | 8/9 89% | Single source |
| Under 4.5 goals | 7/8 88% | 9/9 100% | Single source |
Team news: Marítimo have won just 1 of their last 8 league games.

### SC Braga vs Famalicão (Sat 1 Nov, 9:30 PM WAT)
Samples: Braga 8/8 · Famalicão 9/9 · H2H not retrieved this pass
| Event | Braga | Famalicão | Status |
|---|---|---|---|
| Over 0.5 goals | 7/8 88% | 8/9 89% | Single source |
| Under 4.5 goals | 8/8 100% | 8/9 89% | Single source |
Team news: Braga (usually a top side) are 3W-1D-4L in their last 8 league games — a real slump worth flagging given their reputation.

---

## Greece: Super League (top-4 fixtures only)
Top 4 as of 1 Nov: 1 Olympiacos, 2 Panathinaikos, 3 AEK Athens, 4 Aris. Excluded (neither side top-4): Panetolikos vs OFI Crete, PAOK vs Asteras Tripolis.

### Levadiakos vs Aris (Sat 1 Nov, 4:00 PM WAT)
Samples: Levadiakos 8/8 · Aris 8/8 · H2H 10/10 (oldest 21 Aug 2022, not stale)
| Event | Levadiakos | Aris | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 7/8 88% | 7/8 88% | 10/10 100% | **Confirmed** |
| Match Over 1.5 goals | 4/8 50% | 7/8 88% | 9/10 90% | Single source (H2H) |
| Under 4.5 goals | 8/8 100% | 5/8 63% | 9/10 90% | Single source (H2H) |
| Aris avoid defeat (X2) | n/a | 6/8 75% | 9/10 90% | Single source (H2H) |
| Aris Over 0.5 goals | n/a | 5/8 63% | 10/10 100% | Single source (H2H) |
**Significant team news:** Levadiakos have failed to score in all 8 of their league matches this season (0W-3D-5L, 0 goals) — a historic drought. Treat any market assuming Levadiakos contribute goals with extreme caution.

### Panathinaikos vs AEK Athens (Sat 1 Nov, 6:30 PM WAT)
Samples: Panathinaikos 8/8 · AEK Athens 7/7 · H2H 10/10 (oldest 3 Apr 2024, not stale)
| Event | Panathinaikos | AEK Athens | H2H | Status |
|---|---|---|---|---|
| Match Over 0.5 goals | 8/8 100% | 7/7 100% | 9/10 90% | **Confirmed** |
| Total goals 1–5 | 7/8 88% | 7/7 100% | 9/10 90% | **Confirmed** |
| Match Over 1.5 goals | 5/8 63% | 7/7 100% | 8/10 80% | Single source (H2H) |
| Under 4.5 goals | 7/8 88% | 5/7 71% | 9/10 90% | Single source (H2H) |
| AEK Over 0.5 goals | n/a | 7/7 100% | 8/10 80% | Single source (H2H) |
Team news: AEK Athens are unbeaten in all 7 league matches (5W-2D); Panathinaikos have the league's best defence (4 conceded in 8) but lost their one game to Olympiacos.

## Croatia: HNL
No fixtures today for the top-4 filter — the only candidate (Rijeka vs Varaždin) had already kicked off; the other today fixture doesn't involve a top-4 side.

## Russia: Premier League (top-4 fixtures only)
Top 4 as of 1 Nov: 1 Dynamo Moscow, 2 Zenit, 3 CSKA Moscow, 4 Krasnodar. livescore.com has no Russian coverage — **all data below via ESPN instead**; H2H and stats/sequencing were not attempted (not reliably gettable this pass), so everything is Single-source-at-best, current-form only.

### Dinamo Moscow vs Fakel Voronezh (Sun 1 Nov, 12:00 PM WAT)
Samples: Dinamo Moscow 10/10 · Fakel Voronezh 10/10
| Event | Dinamo | Fakel | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 9/10 90% | Single source (form) |
| Under 4.5 goals | 10/10 100% | 9/10 90% | Single source (form) |
| Total goals 1–4 | 10/10 100% | 8/10 80% | Single source (form) |
| Dinamo avoid defeat (1X) | 8/10 80% | 9/10 90%* | Single source (form) |
Team news: Fakel (16th) have scored in only 3 of their last 10 league games; Dinamo (1st) have won 8 of their last 10.

### Zenit St Petersburg vs Krylia Sovetov (Sun 1 Nov, 4:00 PM WAT)
Samples: Zenit 10/10 · Krylia Sovetov 10/10
| Event | Zenit | Krylia | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 10/10 100% | Single source (form) |
| Match Over 1.5 goals | 10/10 100% | 10/10 100% | Single source (form) |
| Total goals 2–5 | 9/10 90% | 9/10 90% | Single source (form) |
| Zenit Over 0.5 goals | 9/10 90% | 8/10 80%* | Single source (form) |

### CSKA Moscow vs Krasnodar (Sun 1 Nov, 5:30 PM WAT) — ⚠ verify this fixture is genuinely still upcoming, see data flag above
Samples: CSKA Moscow 10/10 · Krasnodar 10/10
| Event | CSKA | Krasnodar | Status |
|---|---|---|---|
| Match Over 0.5 goals | 9/10 90% | 9/10 90% | Single source (form) |
| Under 4.5 goals | 9/10 90% | 8/10 80% | Single source (form) |
| Total goals 1–5 | 9/10 90% | 8/10 80% | Single source (form) |
Team news: Krasnodar have won just 3 of their last 10 but are unbeaten in 8 of 10 (many draws); CSKA are unbeaten in 9 of their last 10.

---

## Shortlist — Confirmed events only (sorted lowest % first)
Percentage shown is the lowest of the three samples behind each line.

| % | Fixture | Event |
|---|---|---|
| 80% | Kasımpaşa v Beşiktaş | No 3 in a row |
| 80% | FC Groningen v Sparta Rotterdam | Match Over 1.5 goals |
| 80% | Racing Santander v Real Madrid | Real Madrid Over 0.5 goals |
| 80% | Lecce v Genoa | Match Over 0.5 goals |
| 87.5% | Levadiakos v Aris | Match Over 0.5 goals |
| 87.5% | Panathinaikos v AEK Athens | Total goals 1–5 |
| 88% | Liverpool v Arsenal | Match Over 0.5 goals |
| 88% | Liverpool v Arsenal | Liverpool goals 0–2 |
| 88% | Marseille v Toulouse | Match Over 0.5 goals |
| 89% | Liverpool v Arsenal | Match Under 4.5 goals / Total goals 0–4 |
| 89% | Kasımpaşa v Beşiktaş | Match Over 0.5 goals |
| 90% | Panathinaikos v AEK Athens | Match Over 0.5 goals |
| 90% | Racing Santander v Real Madrid | Over 0.5 goals |
| 90% | Juventus v Napoli | Match Over 0.5 goals |
| 100% | FC Groningen v Sparta Rotterdam | Match Over 0.5 goals |

## Secondary reference — Single-source shortlist (not Confirmed)
Mostly H2H-only (current-season form didn't back it) or form-only (H2H unavailable/not attempted — all of Russia, all of Liga Portugal, Frankfurt-Hamburg). See each fixture's table above for full detail; notable ones to flag:
- **FC Groningen v Sparta Rotterdam — "Sparta win" / "X2"**: H2H-only and explicitly flagged as contradicted by Sparta's actual current form. Weight low.
- **Racing Santander v Real Madrid H2H**: likely stale (Racing's prior top-flight run predates 2012).
- **Paris FC v Monaco H2H**: only 2 meetings ever exist — low-confidence regardless of the 100% figure.
- Liga Portugal fixtures (Arouca-Nacional, Viseu-Rio Ave, Marítimo-Santa Clara, Braga-Famalicão) and all 3 Russia fixtures: Single source via current form only, H2H not retrieved — treat as directional, not confirmed.

## Sources
- livescore.com — league pages, team Results pages (filtered to league competition), match H2H tabs: used for England, Spain, France, Italy, Germany, Netherlands, Turkey, Portugal, Greece.
- ESPN (`espn.com/soccer/...`, league id `rus.1`) — used for Russia only, since livescore.com carries no Russian football.

---

## Stop here
This is the first draft. Per claude.md, waiting for review before applying `rules.md` and building tickets.
