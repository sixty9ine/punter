# Fixture Scan — PARTIAL First Draft
Scope: next round, Sat 7 - Sun 8 Nov 2026. **This is an incomplete draft**, compiled at your request from whatever the background research agents had gathered before being stopped (most hit this session's 5-hour rate limit repeatedly; two were killed mid-retry). All times Lagos (WAT). Live-status spot-checked against livescore.com at compile time — **one fixture (Gaziantep v Kasımpaşa) had already been played and was dropped**; the rest were still pre-kickoff at last check, but re-verify anything close to kickoff before acting on it.

## Coverage summary
| League | Status |
|---|---|
| Turkey: Süper Lig | **Complete** (8 of 9 fixtures — 1 dropped, already played) |
| England: Premier League | Partial — form data only, **no H2H retrieved**, so nothing reaches Confirmed |
| Scotland: Premiership | Partial — thin/low-confidence samples, 2 of 6 fixtures have no usable data |
| Germany: Bundesliga | Partial — 6 of 8 fixtures usable (form only, no H2H); 2 fixtures missing data entirely |
| Netherlands: Eredivisie | **Not covered** — research never started |
| Spain: La Liga | **Not covered** — agent was gathering H2H when cut off, no results delivered |
| Portugal: Liga Portugal | **Not covered** — not reached |
| France: Ligue 1 | **Not covered** — agent reported "done" but results were never delivered before being cut off |
| Italy: Serie A | **Not covered** — not reached |
| Croatia / Greece / Russia (extras) | Fixture lists and current top-4 tables only confirmed — **no form/H2H analysis** |

**Why so incomplete:** livescore.com's search/navigation UI consumed most of each agent's budget before it could get to the actual research (a known, worsening issue flagged in `memory.md` across several rounds now). H2H in particular was barely reached anywhere. This draft reflects what's real and verified, not a guess at what the rest would show.

---

## Turkey: Süper Lig — Round 11 (complete, 8 fixtures)
H2H could not be reliably retrieved for any fixture this round (web-search aggregators gave conflicting, unverifiable match-by-match records — discarded per the accuracy rule). Everything below is **Single source** via current-season form only.

### Eyüpspor vs Kocaelispor (Sat 7 Nov, 11:30 AM WAT)
Samples: Eyüpspor 10/10 league · Kocaelispor 9/9 league
| Event | Eyüpspor | Kocaelispor | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 8/9 89% | Single source |
| Match Under 4.5 goals | 8/10 80% | 9/9 100% | Single source |

### Samsunspor vs Konyaspor (Sat 7 Nov, 2:00 PM WAT)
Samples: Samsunspor 10/10 · Konyaspor 10/10
| Event | Samsunspor | Konyaspor | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 8/10 80% | Single source |

### Galatasaray vs Amed Sportif (Sat 7 Nov, 5:00 PM WAT)
Samples: Galatasaray 6/6 league (low-confidence, heavy CL overlap) · Amed SFK 10/10
| Event | Galatasaray | Amed SFK | Status |
|---|---|---|---|
| Match Over 0.5 goals | 6/6 100% (low-confidence) | 10/10 100% | Single source |
Team news: Galatasaray were thrashed 1-4 at home by Barcelona in their last CL game — defensive vulnerability worth watching.

### Göztepe vs İstanbul Başakşehir (Sat 7 Nov, 5:00 PM WAT)
Samples: Göztepe 10/10 · Başakşehir 9/9
| Event | Göztepe | Başakşehir | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 8/9 89% | Single source |
| Match Over 1.5 goals | 9/10 90% | 8/9 89% | Single source |

### Çaykur Rizespor vs Erzurum BB (Sun 8 Nov, 11:30 AM WAT)
Samples: Rizespor 9/9 · Erzurum BB 10/10
| Event | Rizespor | Erzurum BB | Status |
|---|---|---|---|
| Match Over 0.5 goals | 8/9 89% | 9/10 90% | Single source |
| Match Under 4.5 goals | 8/9 89% | 10/10 100% | Single source |

### Çorum FK vs Fenerbahçe (Sun 8 Nov, 2:00 PM WAT)
Samples: Çorum FK 10/10 · Fenerbahçe 4/4 (low-confidence, heavy CL/friendly overlap)
| Event | Çorum FK | Fenerbahçe | Status |
|---|---|---|---|
| Match Over 0.5 goals | 10/10 100% | 4/4 100% (low-confidence) | Single source |
| Match Over 1.5 goals | 9/10 90% | 4/4 100% (low-confidence) | Single source |
| Match Under 4.5 goals | 8/10 80% | 4/4 100% (low-confidence) | Single source |

### Alanyaspor vs Trabzonspor (Sun 8 Nov, 4:30 PM WAT)
Samples: Alanyaspor 9/9 · Trabzonspor 4/4 (low-confidence, heavy Conference League overlap)
| Event | Alanyaspor | Trabzonspor | Status |
|---|---|---|---|
| Match Over 0.5 goals | 8/9 89% | 4/4 100% (low-confidence) | Single source |

### Beşiktaş vs Gençlerbirliği (Sun 8 Nov, 7:00 PM WAT)
Samples: Beşiktaş 5/5 (heavy UEL overlap) · Gençlerbirliği 10/10
| Event | Beşiktaş | Gençlerbirliği | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 10/10 100% | Single source |
| Match Over 1.5 goals | 5/5 100% | 8/10 80% | Single source |
| Match Under 4.5 goals | 4/5 80% | 8/10 80% | Single source |

**Dropped — already played:** Gaziantep FK vs Kasımpaşa (was Fri 6 Nov 6:00 PM WAT; finished **0-2 to Kasımpaşa** before this draft was compiled).

---

## England: Premier League — Matchweek 10 (partial, no H2H)
**No H2H was retrieved for any fixture** — everything below is Single source via current-season form only (last 5 league matches per team; several sides are at n=4, flagged).

### Leeds United vs Tottenham Hotspur (Sat 7 Nov, 1:30 PM WAT)
Samples: Leeds 5/5 · Tottenham 5/5
| Event | Leeds | Tottenham | Status |
|---|---|---|---|
| Match Under 4.5 goals | 5/5 100% | 4/5 80% | Single source |
No qualifying Over market — Leeds have had two 0-0s in their last 5.

### Arsenal vs Hull City (Sat 7 Nov, 4:00 PM WAT)
Samples: Arsenal 5/5 · Hull 4/4 (low-confidence)
| Event | Arsenal | Hull | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 4/4 100% (low-confidence) | Single source |
| Match Under 4.5 goals | 5/5 100% | 4/4 100% (low-confidence) | Single source |
Team news: Arsenal are unbeaten in their last 4 (1 loss in 5), off a 0-1 away win at Liverpool.

### Fulham vs Newcastle United (Sat 7 Nov, 4:00 PM WAT)
Samples: Fulham 5/5 · Newcastle 5/5
| Event | Fulham | Newcastle | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 5/5 100% | Single source |
| Match Under 4.5 goals | 5/5 100% | 4/5 80% | Single source |

### Nottingham Forest vs Manchester City (Sat 7 Nov, 6:30 PM WAT)
Samples: Forest 5/5 · Man City 5/5
| Event | Forest | Man City | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 5/5 100% | Single source |
Team news: Forest have scored in only 2 of their last 5 — a real goal shortage.

### Brighton vs Brentford (Sun 8 Nov, 3:00 PM WAT)
Samples: Brighton 5/5 · Brentford 4/4 (low-confidence)
| Event | Brighton | Brentford | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 4/4 100% (low-confidence) | Single source |
| Match Over 1.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |
| Match Under 4.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |

### Crystal Palace vs Liverpool (Sun 8 Nov, 3:00 PM WAT)
Samples: Crystal Palace 5/5 · Liverpool 4/4 (low-confidence)
| Event | Crystal Palace | Liverpool | Status |
|---|---|---|---|
| Match Over 0.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |
| Match Under 4.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |
Team news: Crystal Palace have scored just once in their last 5.

### Ipswich Town vs AFC Bournemouth (Sun 8 Nov, 3:00 PM WAT)
Samples: Ipswich 5/5 · Bournemouth 5/5
| Event | Ipswich | Bournemouth | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 5/5 100% | Single source |
| Match Over 1.5 goals | 4/5 80% | 4/5 80% | Single source |
| Match Under 4.5 goals | 4/5 80% | 4/5 80% | Single source |

### Sunderland vs Chelsea (Sun 8 Nov, 3:00 PM WAT)
Samples: Sunderland 5/5 · Chelsea 4/4 (low-confidence)
| Event | Sunderland | Chelsea | Status |
|---|---|---|---|
| Match Over 0.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |
| Match Over 1.5 goals | 4/5 80% | 4/4 100% (low-confidence) | Single source |

### Manchester United vs Aston Villa (Sun 8 Nov, 5:30 PM WAT)
Samples: Man Utd 5/5 · Aston Villa 5/5
| Event | Man Utd | Aston Villa | Status |
|---|---|---|---|
| Match Over 0.5 goals | 5/5 100% | 5/5 100% | Single source |
| Match Over 1.5 goals | 5/5 100% | 4/5 80% | Single source |
| Match Under 4.5 goals | 5/5 100% | 4/5 80% | Single source |
Team news: Man Utd have gone 2-2, 1-1, 1-1 in three of their last five — a run of tight scorelines.

**Dropped from this list — already played at compile time:** Everton vs Coventry City (was Fri 6 Nov).

---

## Scotland: Premiership (partial, thin samples)

### Dundee United vs Motherwell (Sat 7 Nov, 4:00 PM WAT)
Samples: Dundee United 2/2 (low-confidence) · Motherwell 2/2 (low-confidence)
| Event | Dundee United | Motherwell | Status |
|---|---|---|---|
| Match Over 0.5 goals | 2/2 100% (low-confidence) | 2/2 100% (low-confidence) | Single source |

### St Johnstone vs Dundee FC — No qualifying events
Data-quality note: ESPN's schedule abbreviates both Dundee United and Dundee FC as "DUN," which caused disambiguation problems this pass. St Johnstone alone: 3/3 Over 0.5 (100%), but no usable, confidently-attributed Dundee FC sample to pair it with.

### Aberdeen vs Hibernian (Sat 7 Nov, 6:45 PM WAT)
Samples: Aberdeen 2/2 (low-confidence) · Hibernian 2/2 (low-confidence)
| Event | Aberdeen | Hibernian | Status |
|---|---|---|---|
| Match Over 0.5 goals | 2/2 100% (low-confidence) | 2/2 100% (low-confidence) | Single source |

### St Mirren vs Rangers (Sat 7 Nov, 9:00 PM WAT)
Samples: St Mirren 3/3 (low-confidence) · Rangers 2/2 (low-confidence)
| Event | St Mirren | Rangers | Status |
|---|---|---|---|
| Match Over 0.5 goals | 3/3 100% (low-confidence) | 2/2 100% (low-confidence) | Single source |

### Hearts vs Falkirk — No qualifying events
Hearts' only clearly-attributed match this pass was a 2-2 draw (n=1, too thin); their 31 Oct fixture was postponed. Falkirk alone: 3/3 Over 0.5 (100%) — no usable Hearts sample to pair it with.

### Celtic vs Kilmarnock (Sun 8 Nov, 5:00 PM WAT)
Samples: Celtic 3/3 (low-confidence) · Kilmarnock 3/3 (low-confidence)
| Event | Celtic | Kilmarnock | Status |
|---|---|---|---|
| Match Over 0.5 goals | 3/3 100% (low-confidence) | 3/3 100% (low-confidence) | Single source |
| Match Over 1.5 goals | 3/3 100% (low-confidence) | 3/3 100% (low-confidence) | Single source |

---

## Germany: Bundesliga — Matchday 9 (partial, no H2H)
**No H2H retrieved anywhere this round.**

### Borussia Dortmund vs SV Elversberg (Sat 7 Nov, 3:30 PM WAT)
Samples: Dortmund 8/8 league (5W-3D) · Elversberg 8/8 league (4W-1D-3L)
| Event | Dortmund | Elversberg | Status |
|---|---|---|---|
| Match Over 0.5 goals | 7/8 87.5% | 7/8 87.5% | Single source |

### RB Leipzig vs FC Augsburg (Sat 7 Nov, 3:30 PM WAT)
Samples: Leipzig 7/7 league · Augsburg 8/8 league
| Event | Leipzig | Augsburg | Status |
|---|---|---|---|
| Match Over 0.5 goals | 7/7 100% | 8/8 100% | Single source |
| Match Over 1.5 goals | 7/7 100% | 8/8 100% | Single source |
Team note: both sides concede heavily (Leipzig Under 4.5 only 43%, Augsburg 50%) — expect a high-scoring, two-way match.

### VfB Stuttgart vs Werder Bremen (Sat 7 Nov, 6:30 PM WAT)
Samples: Stuttgart 4/4 (low-confidence) · Bremen 7/7 league
| Event | Stuttgart | Bremen | Status |
|---|---|---|---|
| Match Over 0.5 goals | 4/4 100% (low-confidence) | 7/7 100% | Single source |

### SC Freiburg vs Union Berlin (Sun 8 Nov, 5:30 PM WAT)
Samples: Freiburg 4/4 (low-confidence) · Union Berlin 4/4 (low-confidence)
| Event | Freiburg | Union Berlin | Status |
|---|---|---|---|
| Match Under 4.5 goals | 4/4 100% (low-confidence) | 4/4 100% (low-confidence) | Single source |
Team note: Union Berlin (16th) are very low-scoring — totals of 2, 2, 0, 1 in their last 4.

### Paderborn vs Eintracht Frankfurt, Hoffenheim vs Schalke 04 — No qualifying events
- **Paderborn vs Frankfurt** (Sat 7 Nov, 3:30 PM WAT) — Paderborn Over 0.5 (75%) and Frankfurt Under 4.5 (71%) both narrowly miss 80%.
- **Hoffenheim vs Schalke** (Sun 8 Nov, 7:30 PM WAT) — Schalke are genuinely low-scoring right now (goalless in 3 of 7), blocking Over 0.5; Hoffenheim's Under 4.5 (75%) also narrowly misses.

### 1. FC Köln vs Bayer Leverkusen — DATA MISSING
Köln's results could not be retrieved this pass (ESPN team ID unresolved). Leverkusen alone: 5/5 Over 0.5 (100%), Under 4.5 only 60%. No fixture-level read possible without Köln's side — **not usable, needs a follow-up pull.**

### Mainz 05 vs Bayern Munich — DATA INCOMPLETE
Mainz: 2W-1D-5L/8 league (Over 0.5 87.5%, Under 4.5 37.5%). **Bayern's league-only form was not re-pulled** — only their all-competitions Champions-League-round form was on hand (~100% Over 0.5/1.5), which may not hold league-only. **Not usable as-is.**

---

## Netherlands: Eredivisie, Spain: La Liga, Portugal: Liga Portugal, France: Ligue 1, Italy: Serie A
**Not covered this round.** Research agents either never reached these leagues or were cut off by rate limits before delivering results. No fixture lists, no form data, nothing fabricated here — this is a genuine gap, not a "no qualifying events" finding.

## Croatia: HNL, Greece: Super League, Russia: Premier League (extras)
Fixture lists and current top-4 tables were confirmed, but no form/H2H research was done. For the record, the qualifying (top-4-involving) fixtures are:

**Croatia** (top 4: Hajduk Split, Dinamo Zagreb, Osijek, NK Varaždin):
- Osijek vs Hajduk Split — Sun 8 Nov, 3:00 PM WAT
- NK Varaždin vs Dinamo Zagreb — Sun 8 Nov, 6:00 PM WAT

**Greece** (top 4, updated: Panathinaikos, Olympiacos, PAOK, AEK Athens):
- AEK Athens vs Levadiakos — Sun 8 Nov, 4:00 PM WAT
- Iraklis vs Panathinaikos — Sun 8 Nov, 4:30 PM WAT
- Olympiacos vs PAOK — Sun 8 Nov, 8:00 PM WAT

**Russia** (top 4: Zenit St Petersburg, Dynamo Moscow, CSKA Moscow, Spartak Moscow — livescore.com has zero Russian coverage, ESPN only):
- Dinamo Moscow vs Fakel Voronezh — Sat 7 Nov, 12:00 PM WAT
- Akron Tolyatti vs Spartak Moscow — Sat 7 Nov, 2:15 PM WAT
- CSKA Moscow vs Krasnodar — Sat 7 Nov, 5:30 PM WAT
- Rostov vs Zenit St Petersburg — Sat 7 Nov, 4:30 PM WAT

---

## Shortlist
**No Confirmed events this draft** — H2H was essentially unreachable across every league this round (search-UI friction ate the research budget before H2H could be attempted almost anywhere). Every event above is **Single source**, several explicitly low-confidence (n<5). Treat this shortlist as directional, not as reliable as previous rounds' hard-filtered output.

## Sources
livescore.com (fixture lists, kickoff times, form data where reachable) · ESPN team Results pages (`espn.com/soccer/team/results/_/id/{id}/{slug}`, used as fallback throughout) · WebSearch (H2H attempts for Turkey — discarded as unverifiable).

---
## What would close the gaps
If you want full coverage, the clear next step is fresh, narrower research passes on just the missing pieces (Eredivisie, La Liga, Liga Portugal, Ligue 1, Serie A, H2H for everything above, Köln's data, Bayern's league form, Croatia/Greece/Russia analysis) — ideally with smaller per-agent scope (2-3 fixtures, not a whole league) so a single rate-limit hit doesn't stall an entire league's coverage.
