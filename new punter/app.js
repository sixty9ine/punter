'use strict';

// ── Config ──────────────────────────────────────────────────────
const ODDS_MIN = 2;
const ODDS_MAX = 100;        // slider scale only; typed odds have no upper cap

// Market enums match app/parser/preference_parser.py
const MARKETS = [
  { key: 'result',              label: 'Result (1X2)' },
  { key: 'double_chance',       label: 'Double chance' },
  { key: 'over_under_goals',    label: 'Over / Under goals' },
  { key: 'btts',                label: 'BTTS' },
  { key: 'corners',             label: 'Corners' },
  { key: 'cards',               label: 'Cards' },
  { key: 'result_1up',          label: 'Result 1UP' },
  { key: 'double_chance_total', label: 'DC total' },
  { key: 'double_chance_1up',   label: 'DC 1UP' },
  { key: 'three_in_a_row',      label: '3 in a row', preferredOnly: true },
  { key: 'lead_by_3',           label: 'Lead by 3', preferredOnly: true },
];

// League picker. Keys match app/algorithm/league_filter.py.
const LEAGUE_GROUPS = [
  { title: 'Top European leagues', leagues: [
    { key: 'uefa_cl',       label: 'UEFA Champions League' },
    { key: 'epl',           label: 'Premier League (England)' },
    { key: 'la_liga',       label: 'La Liga (Spain)' },
    { key: 'serie_a',       label: 'Serie A (Italy)' },
    { key: 'bundesliga',    label: 'Bundesliga (Germany)' },
    { key: 'ligue_1',       label: 'Ligue 1 (France)' },
    { key: 'eredivisie',    label: 'Eredivisie (Netherlands)' },
    { key: 'liga_portugal', label: 'Liga Portugal' },
    { key: 'scottish',      label: 'Premiership (Scotland)' },
    { key: 'super_lig',     label: 'Süper Lig (Turkey)' },
  ]},
  { title: 'Saudi Pro League', leagues: [
    { key: 'saudi', label: 'Saudi Pro League' },
  ]},
  { title: 'Others+', leagues: [
    { key: 'others', label: 'Croatia HNL, Greece Super League, Russia Premier League (top-4 teams only)' },
  ]},
];
const DEFAULT_LEAGUES = ['uefa_cl','epl','la_liga','serie_a','bundesliga','ligue_1','eredivisie',
                         'liga_portugal','scottish','super_lig','saudi'];
const TIMEFRAME_DAYS = { weekend: 2, week: 7, more: 14 };  // days after the Friday

// ── State ───────────────────────────────────────────────────────
const state = {
  minOdds: 2,
  maxOdds: 20,
  excludedTeams: [],
  preferredMarkets: [],
  excludedMarkets: [],
  leagues: new Set(DEFAULT_LEAGUES),
  includeCups: false,
  timeframe: 'weekend',
};

// ── Elements ────────────────────────────────────────────────────
const oddsMinInput  = document.getElementById('odds-min');
const oddsMaxInput  = document.getElementById('odds-max');
const oddsMinNum    = document.getElementById('odds-min-num');
const oddsMaxNum    = document.getElementById('odds-max-num');
const oddsFill      = document.getElementById('odds-fill');
const teamInput     = document.getElementById('team-input');
const teamChips     = document.getElementById('team-chips');
const preferredBox  = document.getElementById('preferred-markets');
const excludedBox   = document.getElementById('excluded-markets');
const overlapNote   = document.getElementById('overlap-note');
const buildBtn      = document.getElementById('build-btn');
const resetBtn      = document.getElementById('reset-btn');
const refreshOddsBtn = document.getElementById('refresh-odds-btn');
const leagueGroups  = document.getElementById('league-groups');
const windowNote    = document.getElementById('window-note');
const statusEl      = document.getElementById('status');
const ticketOut     = document.getElementById('ticket-output');
const progressModal = document.getElementById('progress-modal');
const progressTitle = document.getElementById('progress-title');
const progressMsg   = document.getElementById('progress-message');
const progressBar   = document.getElementById('progress-bar');

const STAGE_PROGRESS = {
  starting:  { title: 'Loading Fixtures & Analyzing Statistics', pct: 8 },
  parsed:    { title: 'Preparing Your Request', pct: 16 },
  scraping:  { title: 'Loading Fixtures', pct: 35 },
  analyzing: { title: 'Analyzing Statistics', pct: 62 },
  building:  { title: 'Building Ticket', pct: 82 },
  booking:   { title: 'Generating Booking Code', pct: 94 },
  done:      { title: 'Ticket Ready', pct: 100 },
};

// ── Odds slider ─────────────────────────────────────────────────
function round2(n) {
  return Math.round(n * 100) / 100;
}

function pct(v) {
  return Math.max(0, Math.min(100, ((v - ODDS_MIN) / (ODDS_MAX - ODDS_MIN)) * 100));
}

function renderOdds() {
  oddsMinInput.value = state.minOdds;
  oddsMaxInput.value = state.maxOdds;
  // Don't overwrite a box the user is typing in.
  if (document.activeElement !== oddsMinNum) oddsMinNum.value = state.minOdds.toFixed(2);
  if (document.activeElement !== oddsMaxNum) oddsMaxNum.value = state.maxOdds.toFixed(2);
  const left = pct(state.minOdds);
  const right = pct(state.maxOdds);
  oddsFill.style.left = `${left}%`;
  oddsFill.style.width = `${right - left}%`;
}

// Odds ceiling snaps to the 0.05 slider step.
function snapOdds(v) {
  return Math.max(ODDS_MIN, Math.round(v * 20) / 20);
}

function onOddsInput(which) {
  let min = parseFloat(oddsMinInput.value);
  let max = parseFloat(oddsMaxInput.value);

  if (which === 'max') {
    state.maxOdds = snapOdds(max);
  } else if (which === 'min') {
    // Dragging the minimum above the ceiling pulls the ceiling up with it.
    if (min > state.maxOdds) state.maxOdds = snapOdds(min);
  }

  // Minimum can never sit above the ceiling.
  state.minOdds = round2(Math.min(min, state.maxOdds));
  state.maxOdds = round2(state.maxOdds);
  oddsMinInput.value = state.minOdds;
  oddsMaxInput.value = state.maxOdds;
  renderOdds();
}

oddsMinInput.addEventListener('input', () => onOddsInput('min'));
oddsMaxInput.addEventListener('input', () => onOddsInput('max'));

// ── Excluded teams ──────────────────────────────────────────────
teamInput.addEventListener('keydown', (e) => {
  if (e.key !== 'Enter') return;
  e.preventDefault();
  const name = teamInput.value.trim();
  teamInput.value = '';
  if (!name) return;
  const exists = state.excludedTeams.some(t => t.toLowerCase() === name.toLowerCase());
  if (!exists) state.excludedTeams.push(name);
  renderTeams();
});

function renderTeams() {
  teamChips.innerHTML = '';
  state.excludedTeams.forEach((name, idx) => {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'chip';
    chip.innerHTML = `${escHtml(name)} <span class="x" aria-label="Remove">×</span>`;
    chip.addEventListener('click', () => {
      state.excludedTeams.splice(idx, 1);
      renderTeams();
    });
    teamChips.appendChild(chip);
  });
}

// ── Markets ─────────────────────────────────────────────────────
// Exclude wins: a market can't be in both lists. Whenever a market is
// excluded, it is removed from the preferred list. Adding a market to
// preferred while it is excluded does nothing.
function togglePreferred(key) {
  clearOverlapNote();
  if (state.excludedMarkets.includes(key)) {
    showOverlapNote(`"${labelFor(key)}" is excluded. Remove it from the exclude list first.`);
    return;
  }
  const i = state.preferredMarkets.indexOf(key);
  if (i >= 0) state.preferredMarkets.splice(i, 1);
  else state.preferredMarkets.push(key);
  renderMarkets();
}

function toggleExcluded(key) {
  clearOverlapNote();
  const i = state.excludedMarkets.indexOf(key);
  if (i >= 0) {
    state.excludedMarkets.splice(i, 1);
  } else {
    state.excludedMarkets.push(key);
    if (state.preferredMarkets.includes(key)) {
      state.preferredMarkets = state.preferredMarkets.filter(m => m !== key);
      showOverlapNote(`"${labelFor(key)}" was in preferred markets. It has been removed because exclude wins.`);
    }
  }
  renderMarkets();
}

function labelFor(key) {
  return (MARKETS.find(m => m.key === key) || {}).label || key;
}

function showOverlapNote(text) {
  overlapNote.textContent = text;
  overlapNote.hidden = false;
}

function clearOverlapNote() {
  overlapNote.textContent = '';
  overlapNote.hidden = true;
}

function renderMarkets() {
  preferredBox.innerHTML = '';
  excludedBox.innerHTML = '';

  MARKETS.forEach(({ key, label, preferredOnly }) => {
    const pref = document.createElement('button');
    pref.type = 'button';
    pref.className = 'chip';
    pref.textContent = label;
    pref.setAttribute('aria-pressed', String(state.preferredMarkets.includes(key)));
    pref.addEventListener('click', () => togglePreferred(key));
    preferredBox.appendChild(pref);

    // Some markets are only offered as preferences.
    if (preferredOnly) return;

    const exc = document.createElement('button');
    exc.type = 'button';
    exc.className = 'chip excluded';
    exc.textContent = label;
    exc.setAttribute('aria-pressed', String(state.excludedMarkets.includes(key)));
    exc.addEventListener('click', () => toggleExcluded(key));
    excludedBox.appendChild(exc);
  });
}

// ── Leagues and timeframe ───────────────────────────────────────
function renderLeagues() {
  leagueGroups.innerHTML = '';
  LEAGUE_GROUPS.forEach(group => {
    const wrap = document.createElement('div');
    wrap.className = 'league-group';
    wrap.innerHTML = `<h3>${escHtml(group.title)}</h3><div class="chips"></div>`;
    const box = wrap.querySelector('.chips');
    group.leagues.forEach(({ key, label }) => {
      const chip = document.createElement('label');
      chip.className = 'chip check';
      const input = document.createElement('input');
      input.type = 'checkbox';
      input.checked = state.leagues.has(key);
      input.addEventListener('change', () => {
        if (input.checked) state.leagues.add(key); else state.leagues.delete(key);
      });
      chip.appendChild(input);
      chip.appendChild(document.createTextNode(' ' + label));
      box.appendChild(chip);
    });
    leagueGroups.appendChild(wrap);
  });
}

document.getElementById('include-cups').addEventListener('change', (e) => {
  state.includeCups = e.target.checked;
});

document.querySelectorAll('#timeframe input[name="timeframe"]').forEach(input => {
  input.addEventListener('change', () => {
    state.timeframe = input.value;
    renderWindowNote();
  });
});

function renderTimeframe() {
  document.querySelectorAll('#timeframe input[name="timeframe"]').forEach(input => {
    input.checked = input.value === state.timeframe;
  });
  renderWindowNote();
}

// Mirrors timeframe_window() in league_filter.py (display only; the server decides).
// Anchor: this weekend's Friday if today is Fri/Sat/Sun, else the next Friday. Lagos = UTC+1.
function timeframeWindow(tf, now = new Date()) {
  const WAT_MS = 3600e3, DAY_MS = 864e5;
  const wat = new Date(now.getTime() + WAT_MS);
  const isoWd = (wat.getUTCDay() + 6) % 7;            // Mon=0 … Sun=6
  const today = Date.UTC(wat.getUTCFullYear(), wat.getUTCMonth(), wat.getUTCDate());
  const friday = isoWd >= 4 ? today - (isoWd - 4) * DAY_MS : today + (4 - isoWd) * DAY_MS;
  const start = new Date(Math.max(friday - WAT_MS, now.getTime()));
  const end = new Date(friday + (TIMEFRAME_DAYS[tf] + 1) * DAY_MS - WAT_MS - 1000);
  return { start, end };
}

function renderWindowNote() {
  const fmt = new Intl.DateTimeFormat('en-NG', {
    weekday: 'short', day: 'numeric', month: 'short',
    hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Africa/Lagos',
  });
  const { start, end } = timeframeWindow(state.timeframe);
  windowNote.textContent = `Matches from ${fmt.format(start)} to ${fmt.format(end)} (Lagos time).`;
}

// ── Payload ─────────────────────────────────────────────────────
// Shape mirrors StructuredPreferences in app/models.py.
function buildPayload() {
  return {
    min_total_odds: state.minOdds,
    max_total_odds: state.maxOdds,
    excluded_teams: [...state.excludedTeams],
    preferred_markets: [...state.preferredMarkets],
    excluded_markets: [...state.excludedMarkets],
    leagues: [...state.leagues],
    include_cups: state.includeCups,
    timeframe: state.timeframe,
  };
}

// ── Actions ─────────────────────────────────────────────────────
buildBtn.addEventListener('click', handleBuild);

// Posts the slider payload to /api/curate and reads the SSE stream.
async function handleBuild() {
  buildBtn.disabled = true;
  resetBtn.disabled = true;
  statusEl.hidden = true;
  ticketOut.innerHTML = '';

  try {
    showProgressModal('starting', 'Starting…');
    const res = await fetch('api/curate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ preferences: buildPayload() }),
    });

    if (!res.ok) {
      let detail = `Server error ${res.status}`;
      try {
        const body = await res.json();
        if (body.detail) {
          detail = Array.isArray(body.detail)
            ? body.detail.map(d => `${(d.loc || []).slice(1).join('.')}: ${d.msg}`).join('; ')
            : String(body.detail);
        }
      } catch {}
      throw new Error(detail);
    }

    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const lines = buf.split('\n');
      buf = lines.pop();

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          handleEvent(JSON.parse(line.slice(6)));
        } catch {}
      }
    }
  } catch (err) {
    hideProgressModal();
    setStatus(`✗ ${err.message}`);
  } finally {
    hideProgressModal();
    buildBtn.disabled = false;
    resetBtn.disabled = false;
  }
}

function handleEvent({ status, message, result }) {
  switch (status) {
    case 'parsed':
    case 'scraping':
    case 'analyzing':
    case 'building':
    case 'booking':
      showProgressModal(status, message);
      break;
    case 'done':
      showProgressModal('done', 'Done!');
      hideProgressModal();
      setStatus('✓ Done');
      renderResult(result);
      break;
    case 'error':
      hideProgressModal();
      setStatus(`✗ ${message}`);
      break;
  }
}

function showProgressModal(stage, message) {
  const info = STAGE_PROGRESS[stage] || STAGE_PROGRESS.starting;
  if (!progressModal || !progressTitle || !progressMsg || !progressBar) {
    setStatus(message || info.title);
    return;
  }
  progressTitle.textContent = info.title;
  progressMsg.textContent = message || 'Please wait…';
  progressBar.style.width = `${info.pct}%`;
  progressModal.hidden = false;
}

function hideProgressModal() {
  if (progressModal) progressModal.hidden = true;
}

function setStatus(text) {
  statusEl.textContent = text;
  statusEl.hidden = false;
}

resetBtn.addEventListener('click', () => {
  state.minOdds = 2;
  state.maxOdds = 20;
  state.excludedTeams = [];
  state.preferredMarkets = [];
  state.excludedMarkets = [];
  state.leagues = new Set(DEFAULT_LEAGUES);
  state.includeCups = false;
  document.getElementById('include-cups').checked = false;
  state.timeframe = 'weekend';

  renderLeagues();
  renderTimeframe();
  clearOverlapNote();

  renderOdds();
  renderTeams();
  renderMarkets();
});

// ── Helpers ─────────────────────────────────────────────────────
function escHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── Ticket rendering (adapted from frontend/app.js) ─────────────
function renderResult(result) {
  if (!result) return;
  const { tickets = [], warnings = [] } = result;

  let html = '<div class="tickets-wrap">';

  if (warnings.length) {
    html += `<div class="warnings-box">${warnings.map(escHtml).join('<br>')}</div>`;
  }

  if (!tickets.length) {
    html += '<div class="empty-state"><p>No tickets could be built.</p></div>';
  }

  tickets.forEach((ticket, idx) => {
    const hasCode = !!ticket.booking_code;
    html += `
    <div class="ticket-card">
      <div class="ticket-header">
        <div>
          <div class="code-label">Ticket ${idx + 1}${hasCode ? ' — Booking Code' : ''}</div>
          ${hasCode
            ? `<div class="booking-code">${escHtml(ticket.booking_code)}</div>`
            : '<div class="no-code-warning">⚠ No booking code — add picks manually</div>'}
        </div>
        <div class="total-odds-badge">${Number(ticket.total_odds).toFixed(2)}x</div>
      </div>
      <table class="legs-table">
        <thead>
          <tr><th>Fixture</th><th>Market</th><th>Pick</th><th>Odds</th><th></th></tr>
        </thead>
        <tbody>${ticket.legs.map(renderLeg).join('')}</tbody>
      </table>
      ${ticket.fallback_text ? renderFallback(ticket.fallback_text) : ''}
    </div>`;
  });

  html += '</div>';
  ticketOut.innerHTML = html;
  wireAnalysis();

  ticketOut.querySelectorAll('[data-copy]').forEach(btn => {
    btn.addEventListener('click', () => {
      navigator.clipboard.writeText(btn.dataset.copy).then(() => {
        const orig = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = orig; }, 1500);
      });
    });
  });
}

function renderLeg(leg) {
  const f = leg.fixture;
  const s = leg.selection;
  const ko = f.kick_off_utc
    ? new Date(f.kick_off_utc).toLocaleTimeString('en-NG', { hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Lagos' })
    : '';
  const copyText = `${f.home_team} vs ${f.away_team} | ${s.market_display_name || s.market_type} | ${s.selection_name} | @${s.odds}`;
  const clickable = leg.analysis_id ? ' leg-row--clickable' : '';
  const dataAttr = leg.analysis_id ? ` data-analysis-id="${escHtml(leg.analysis_id)}"` : '';
  return `
  <tr class="leg-row${clickable}"${dataAttr}>
    <td>
      <div class="fixture-name">${escHtml(f.home_team)} vs ${escHtml(f.away_team)}</div>
      ${f.league ? `<div class="league-name">${escHtml(f.league)}${ko ? ' · ' + ko : ''}</div>` : ''}
    </td>
    <td>${escHtml(s.market_display_name || s.market_type)}</td>
    <td class="pick-name">${escHtml(s.selection_name)}${leg.analysis_id ? ' <span class="why-hint">why? ▾</span>' : ''}</td>
    <td class="odds-val">${s.odds}</td>
    <td><button class="copy-row-btn" data-copy="${escHtml(copyText)}">Copy</button></td>
  </tr>
  <tr><td colspan="5" class="reasoning">${escHtml(leg.reasoning)}</td></tr>
  ${leg.analysis_id ? `<tr class="analysis-row" data-analysis-panel="${escHtml(leg.analysis_id)}" hidden><td colspan="5"></td></tr>` : ''}`;
}

// ── Why this pick (analysis behind a leg) ───────────────────────
const SAMPLE_LABELS = { h2h: 'Head-to-head', home_form: 'Home team form', away_form: 'Away team form' };

function sampleStatus(b) {
  // Same rule as CLAUDE.md: Confirmed = H2H and both forms at 80%+; Single source = one of them.
  const h2h = b.samples.h2h;
  const h2hOk = h2h.used >= 5 && h2h.rate !== null && h2h.rate >= 0.8;
  const formOk = [b.samples.home_form, b.samples.away_form]
    .every(x => x.rate !== null && x.rate >= 0.8);
  if (h2hOk && formOk) return { label: 'Confirmed', cls: 'status-confirmed' };
  if (h2hOk || formOk) return { label: 'Single source', cls: 'status-single' };
  return { label: 'Not qualified', cls: 'status-none' };
}

// 67 → 67'; 90.02 → 90+2' (stoppage time is stored as 90 + extra/100).
function formatMinute(m) {
  const base = Math.floor(m + 1e-9);
  const extra = Math.round((m - base) * 100);
  return extra ? `${base}+${extra}'` : `${base}'`;
}

function renderAnalysis(data) {
  const b = data.breakdown;
  if (!b) {
    return `<div class="analysis-body"><p class="analysis-note">No stats model covers this market, so this pick was made without history analysis.</p></div>`;
  }
  const status = sampleStatus(b);
  const rows = Object.entries(b.samples).map(([key, sm]) => {
    const pct = sm.rate === null ? '—' : `${Math.round(sm.rate * 100)}%`;
    const low = sm.used > 0 && sm.used < 5 ? ' <span class="low-conf">low sample</span>' : '';
    const excluded = sm.excluded_no_goal_data
      ? `<span class="muted"> · ${sm.excluded_no_goal_data} without goal order left out</span>` : '';
    const matches = sm.matches.length ? sm.matches.map(m => {
      const goals = m.goals === null ? '' :
        `<div class="goal-order">${m.goals.map(g => `${formatMinute(g.minute)} ${g.side === 'home' ? 'H' : 'A'}`).join(' · ') || 'no goals'}</div>`;
      return `<li class="${m.hit ? 'hit' : 'miss'}">
        <span class="m-date">${m.date && m.date.length >= 8 ? escHtml(`${m.date.slice(0,4)}-${m.date.slice(4,6)}-${m.date.slice(6,8)}`) : ''}</span>
        ${escHtml(m.home_team)} ${escHtml(m.score)} ${escHtml(m.away_team)}
        <span class="m-mark">${m.hit ? '✓' : '✗'}</span>${goals}</li>`;
    }).join('') : '<li class="muted">No matches in this sample.</li>';
    return `
      <tr><td>${SAMPLE_LABELS[key]}</td><td>${sm.hits}/${sm.used}</td><td>${pct}${low}${excluded}</td></tr>
      <tr class="sample-matches"><td colspan="3"><ul class="match-list">${matches}</ul></td></tr>`;
  }).join('');
  const used = b.rate_used === null || b.rate_used === undefined ? '—' : `${Math.round(b.rate_used * 100)}%`;
  return `
  <div class="analysis-body">
    <div class="analysis-head">
      <span class="${status.cls}">${status.label}</span>
      <span class="muted">Most cautious sample: ${used}</span>
    </div>
    <table class="analysis-table">
      <thead><tr><th>Sample</th><th>Hits</th><th>Rate</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <p class="analysis-note">Form = last matches in all competitions. Each match shows its score, whether the pick happened, and goal order where the market needs it.</p>
  </div>`;
}

async function toggleAnalysis(row) {
  const id = row.dataset.analysisId;
  const panel = ticketOut.querySelector(`tr[data-analysis-panel="${id}"]`);
  if (!panel) return;
  const opening = panel.hidden;
  panel.hidden = !opening;
  row.classList.toggle('leg-row--open', opening);
  if (!opening || panel.dataset.loaded) return;

  const cell = panel.firstElementChild;
  cell.innerHTML = '<div class="analysis-body muted">Loading analysis…</div>';
  try {
    const resp = await fetch(`api/analysis/${encodeURIComponent(id)}`);
    if (!resp.ok) {
      cell.innerHTML = `<div class="analysis-body analysis-error">${escHtml((await resp.json()).detail || 'Could not load analysis.')}</div>`;
      return;
    }
    cell.innerHTML = renderAnalysis(await resp.json());
    panel.dataset.loaded = '1';
  } catch (err) {
    cell.innerHTML = `<div class="analysis-body analysis-error">Could not load analysis: ${escHtml(err.message)}</div>`;
  }
}

function wireAnalysis() {
  ticketOut.querySelectorAll('.leg-row--clickable').forEach(row => {
    row.addEventListener('click', (e) => {
      if (e.target.closest('button')) return;  // Copy button keeps its own action
      toggleAnalysis(row);
    });
  });
}

function renderFallback(text) {
  return `
  <div class="fallback-block">
    <pre>${escHtml(text)}</pre>
    <button class="copy-all-btn" data-copy="${escHtml(text)}">Copy all picks</button>
  </div>`;
}

// ── Init ────────────────────────────────────────────────────────
renderOdds();
renderTeams();
renderMarkets();
renderLeagues();
renderTimeframe();

// ── Theme toggle (synced with footballbettingoddstoday.com via oddbanker_theme) ─
const themeToggleBtn = document.getElementById('theme-toggle');
if (themeToggleBtn) {
  const applyThemeLabel = () => {
    const isDark = document.documentElement.classList.contains('dark');
    const label = isDark ? 'Switch to light theme' : 'Switch to dark theme';
    themeToggleBtn.setAttribute('aria-label', label);
    themeToggleBtn.setAttribute('title', label);
  };
  applyThemeLabel();
  themeToggleBtn.addEventListener('click', () => {
    const isDark = document.documentElement.classList.toggle('dark');
    try {
      localStorage.setItem('oddbanker_theme', isDark ? 'dark' : 'light');
    } catch {}
    applyThemeLabel();
  });
}

// ── Refresh odds (clears the server's cached SportyBet prices) ──
refreshOddsBtn.addEventListener('click', async () => {
  refreshOddsBtn.disabled = true;
  try {
    const resp = await fetch('api/odds/refresh', { method: 'POST' });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    setStatus('Odds cleared. The next Build Ticket fetches fresh prices from SportyBet.');
  } catch (err) {
    setStatus(`Could not clear the odds cache: ${err.message}`);
  } finally {
    refreshOddsBtn.disabled = false;
  }
});

// ── Typed odds (the boxes beside the sliders) ───────────────────
function onOddsTyped() {
  const min = parseFloat(oddsMinNum.value);
  const max = parseFloat(oddsMaxNum.value);
  if (!Number.isFinite(min) || !Number.isFinite(max)) {
    setStatus('Enter both odds as numbers, for example 2.00 and 20.00.');
    renderOdds();
    return;
  }
  if (min < ODDS_MIN || max < ODDS_MIN) {
    setStatus(`Odds must be ${ODDS_MIN.toFixed(2)} or more.`);
    renderOdds();
    return;
  }
  if (min > max) {
    setStatus('The minimum cannot be above the maximum.');
    renderOdds();
    return;
  }
  state.minOdds = round2(min);
  state.maxOdds = round2(max);
  renderOdds();
}

oddsMinNum.addEventListener('change', onOddsTyped);
oddsMaxNum.addEventListener('change', onOddsTyped);
for (const box of [oddsMinNum, oddsMaxNum]) {
  box.addEventListener('keydown', (e) => { if (e.key === 'Enter') box.blur(); });
}
