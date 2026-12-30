'use strict';

// ── Config ──────────────────────────────────────────────────────
const MARKETS = [
  { key: 'result',            label: '1X2' },
  { key: 'double_chance',     label: 'DC' },
  { key: 'over_under_0.5',    label: 'O/U 0.5' },
  { key: 'over_under_1.5',    label: 'O/U 1.5' },
  { key: 'over_under_2.5',    label: 'O/U 2.5' },
  { key: 'over_under_3.5',    label: 'O/U 3.5' },
  { key: 'btts',              label: 'GG/NG' },
  { key: 'draw_no_bet',       label: 'DNB' },
  { key: 'odd_even',          label: 'O/E' },
  { key: 'ht_result',         label: 'HT 1X2' },
  { key: 'handicap',          label: 'HCP' },
  { key: 'result_1up',        label: '1UP' },
  { key: 'result_2up',        label: '2UP' },
  { key: 'double_chance_1up', label: 'DC 1UP' },
  { key: 'three_in_a_row',    label: '3+ Goals Row' },
  { key: 'lead_by_3',         label: 'Lead 3+ Row' },
  { key: 'both_halves_u15',   label: 'BH U1.5' },
];

const LEAGUE_GROUPS = [
  { title: 'European Competitions', leagues: [
    { key: 'uefa_cl',  label: 'UCL · Champions League' },
    { key: 'uefa_el',  label: 'UEL · Europa League' },
    { key: 'uefa_ecl', label: 'UECL · Conference League' },
  ]},
  { title: 'Top European Leagues', leagues: [
    { key: 'epl',           label: 'EPL · Premier League' },
    { key: 'la_liga',       label: 'LAL · La Liga' },
    { key: 'serie_a',       label: 'SEA · Serie A' },
    { key: 'bundesliga',    label: 'BUN · Bundesliga' },
    { key: 'ligue_1',       label: 'L1 · Ligue 1' },
    { key: 'eredivisie',    label: 'ERE · Eredivisie' },
    { key: 'liga_portugal', label: 'POR · Liga Portugal' },
    { key: 'scottish',      label: 'SCO · Premiership' },
    { key: 'super_lig',     label: 'TUR · Süper Lig' },
    { key: 'belgian_pro',   label: 'BEL · Pro League' },
  ]},
  { title: 'Second Tiers', leagues: [
    { key: 'championship', label: 'EFL · Championship' },
    { key: 'la_liga_2',    label: 'LAL2 · La Liga 2' },
    { key: 'serie_b',      label: 'SEB · Serie B' },
    { key: 'bundesliga_2', label: 'BUN2 · 2. Bundesliga' },
    { key: 'ligue_2',      label: 'L2 · Ligue 2' },
  ]},
  { title: 'International & Rest of World', leagues: [
    { key: 'saudi',    label: 'KSA · Saudi Pro League' },
    { key: 'npfl',     label: 'NPFL · Nigeria NPFL' },
    { key: 'v_league', label: 'V-LE · V-League 1' },
    { key: 'azadegan', label: 'AZAD · Azadegan League' },
    { key: 'thai_l1',  label: 'THAI · Thai League 1' },
  ]},
  { title: 'Others+ (top-4 only)', leagues: [
    { key: 'others', label: 'CRO / GRE / RUS (top-4 only)' },
  ]},
];

const DEFAULT_LEAGUES = [
  'uefa_cl', 'uefa_el', 'uefa_ecl',
  'epl', 'la_liga', 'serie_a', 'bundesliga', 'ligue_1',
  'eredivisie', 'liga_portugal', 'scottish', 'super_lig', 'belgian_pro',
  'saudi',
];
const ALL_LEAGUES = LEAGUE_GROUPS.flatMap(g => g.leagues);
const TIMEFRAME_DAYS = { weekend: 2, week: 7, more: 14 };
const SAVED_SLIPS_KEY = 'oddbanker_saved_slips_v1';

// ── State ───────────────────────────────────────────────────────
const state = {
  oddsMode: 'range',
  minOdds: 5,
  maxOdds: 12,
  minLegs: 3,
  maxLegs: 8,
  riskStyle: 'balanced',
  minLegOdds: 1.05,
  maxLegOdds: 4.5,
  timeframe: 'weekend',
  includeToday: false,
  includeCups: false,
  leagues: new Set(DEFAULT_LEAGUES),
  preferredMarkets: [],
  excludedMarkets: [],
  excludedTeams: [],
  excludedOutcomes: [],
  tickets: [],
  fixtures: [],
  loadedCouponIdx: null,
  slip: { ref: '', legs: [], lockedKeys: new Set() },
  stake: 1000,
  includeBonus: true,
  savedSlips: loadSavedSlips(),
};

const STAGE_PROGRESS = {
  starting:  { title: 'Loading Fixtures & Analyzing Statistics', pct: 8 },
  parsed:    { title: 'Preparing Your Request', pct: 16 },
  scraping:  { title: 'Loading Fixtures', pct: 35 },
  analyzing: { title: 'Analyzing Statistics', pct: 62 },
  building:  { title: 'Building Coupons', pct: 82 },
  booking:   { title: 'Generating Booking Code(s)', pct: 94 },
  done:      { title: 'Coupons Ready', pct: 100 },
};

// ── Elements ────────────────────────────────────────────────────
const liveBannerText     = document.getElementById('live-banner-text');
const refreshOddsBtn     = document.getElementById('refresh-odds-btn');
const resetBtn           = document.getElementById('reset-btn');
const buildBtn           = document.getElementById('build-btn');
const oddsMinNum         = document.getElementById('odds-min-num');
const oddsMaxNum         = document.getElementById('odds-max-num');
const oddsMaxWrap        = document.getElementById('odds-max-wrap');
const minLegsNum         = document.getElementById('min-legs-num');
const maxLegsNum         = document.getElementById('max-legs-num');
const riskStyleSel       = document.getElementById('risk-style');
const minLegOddsInput    = document.getElementById('min-leg-odds');
const maxLegOddsInput    = document.getElementById('max-leg-odds');
const timeframeSel       = document.getElementById('timeframe-select');
const includeTodayChk    = document.getElementById('include-today');
const includeCupsChk     = document.getElementById('include-cups');
const windowNote         = document.getElementById('window-note');

const leagueDropdownBtn  = document.getElementById('league-dropdown-btn');
const leagueDropdownLbl  = document.getElementById('league-dropdown-label');
const leagueDropdownMenu = document.getElementById('league-dropdown-menu');
const leagueSearch       = document.getElementById('league-search');
const leagueGroupsEl     = document.getElementById('league-groups');
const selectedLeaguePills = document.getElementById('selected-league-pills');

const preferredBox       = document.getElementById('preferred-markets');
const excludedBox        = document.getElementById('excluded-markets');
const overlapNote        = document.getElementById('overlap-note');
const teamInput          = document.getElementById('team-input');
const teamChips          = document.getElementById('team-chips');
const outcomeInput       = document.getElementById('outcome-input');
const outcomeChips       = document.getElementById('outcome-chips');

const statusEl           = document.getElementById('status');
const ticketOut          = document.getElementById('ticket-output');
const explorerSearch     = document.getElementById('explorer-search');
const explorerOut        = document.getElementById('explorer-output');
const savedOut           = document.getElementById('saved-output');

const countCoupons       = document.getElementById('count-coupons');
const countExplorer      = document.getElementById('count-explorer');
const countSaved         = document.getElementById('count-saved');

const slipPanel          = document.getElementById('booking-slip-panel');
const slipRefEl          = document.getElementById('slip-ref');
const slipCountBadge     = document.getElementById('slip-count-badge');
const slipLegsEl         = document.getElementById('slip-legs');
const slipSelCount       = document.getElementById('slip-selections-count');
const slipTotalOdds      = document.getElementById('slip-total-odds');
const stakeInput         = document.getElementById('stake-input');
const bonusToggle        = document.getElementById('bonus-toggle');
const bonusPctLabel      = document.getElementById('bonus-pct-label');
const slipBonusVal       = document.getElementById('slip-bonus-val');
const slipReturnVal      = document.getElementById('slip-return-val');
const copySlipBtn        = document.getElementById('copy-slip-btn');
const saveSlipBtn        = document.getElementById('save-slip-btn');
const exportCsvBtn       = document.getElementById('export-csv-btn');
const clearSlipBtn       = document.getElementById('clear-slip-btn');
const slipCloseBtn       = document.getElementById('slip-close-btn');
const mobileSlipFab      = document.getElementById('mobile-slip-fab');
const mobileSlipBackdrop = document.getElementById('mobile-slip-backdrop');
const fabSlipCount       = document.getElementById('fab-slip-count');
const fabSlipOdds        = document.getElementById('fab-slip-odds');

const progressModal      = document.getElementById('progress-modal');
const progressTitle      = document.getElementById('progress-title');
const progressMsg        = document.getElementById('progress-message');
const progressBar        = document.getElementById('progress-bar');

// ── Helpers ─────────────────────────────────────────────────────
function escHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function legKey(leg) {
  return `${leg.fixture.event_id}|${leg.selection.market_type}|${leg.selection.selection_name}`;
}

function marketLabelFor(key) {
  return (MARKETS.find(m => m.key === key) || {}).label || key;
}

function leagueLabelFor(key) {
  return (ALL_LEAGUES.find(l => l.key === key) || {}).label || key;
}

function fmtMoney(n) {
  return '₦' + Number(n || 0).toLocaleString('en-NG', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function setStatus(text) {
  statusEl.textContent = text;
  statusEl.hidden = false;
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

// ── Odds & Strategy Controls ────────────────────────────────────
document.querySelectorAll('[data-odds-mode]').forEach(btn => {
  btn.addEventListener('click', () => {
    state.oddsMode = btn.dataset.oddsMode;
    document.querySelectorAll('[data-odds-mode]').forEach(b => b.classList.toggle('active', b === btn));
    if (state.oddsMode === 'fixed') {
      oddsMaxWrap.hidden = true;
      state.maxOdds = state.minOdds;
    } else {
      oddsMaxWrap.hidden = false;
      if (state.maxOdds < state.minOdds) state.maxOdds = state.minOdds + 5;
    }
    syncRuleInputs();
  });
});

document.querySelectorAll('#odds-presets .preset-pill').forEach(btn => {
  btn.addEventListener('click', () => {
    const min = parseFloat(btn.dataset.min);
    const max = parseFloat(btn.dataset.max);
    state.oddsMode = 'range';
    document.querySelectorAll('[data-odds-mode]').forEach(b => b.classList.toggle('active', b.dataset.oddsMode === 'range'));
    oddsMaxWrap.hidden = false;
    state.minOdds = min;
    state.maxOdds = max;
    document.querySelectorAll('#odds-presets .preset-pill').forEach(p => p.classList.toggle('active', p === btn));
    syncRuleInputs();
  });
});

function syncRuleInputs() {
  oddsMinNum.value = state.minOdds;
  oddsMaxNum.value = state.maxOdds;
  minLegsNum.value = state.minLegs;
  maxLegsNum.value = state.maxLegs;
  riskStyleSel.value = state.riskStyle;
  minLegOddsInput.value = state.minLegOdds;
  maxLegOddsInput.value = state.maxLegOdds ?? '';
  timeframeSel.value = state.timeframe;
  includeTodayChk.checked = state.includeToday;
  includeCupsChk.checked = state.includeCups;
  renderWindowNote();
}

oddsMinNum.addEventListener('change', () => {
  const v = parseFloat(oddsMinNum.value);
  if (!Number.isFinite(v) || v < 1.01) { oddsMinNum.value = state.minOdds; return; }
  state.minOdds = v;
  if (state.oddsMode === 'fixed') state.maxOdds = v;
  else if (state.maxOdds < v) state.maxOdds = v;
  oddsMaxNum.value = state.maxOdds;
  document.querySelectorAll('#odds-presets .preset-pill').forEach(p => p.classList.remove('active'));
});

oddsMaxNum.addEventListener('change', () => {
  const v = parseFloat(oddsMaxNum.value);
  if (!Number.isFinite(v) || v < 1.01) { oddsMaxNum.value = state.maxOdds; return; }
  state.maxOdds = Math.max(v, state.minOdds);
  oddsMaxNum.value = state.maxOdds;
  document.querySelectorAll('#odds-presets .preset-pill').forEach(p => p.classList.remove('active'));
});

minLegsNum.addEventListener('change', () => {
  const v = Math.max(1, Math.min(20, parseInt(minLegsNum.value, 10) || 1));
  state.minLegs = v;
  if (state.maxLegs < v) state.maxLegs = v;
  syncRuleInputs();
});
maxLegsNum.addEventListener('change', () => {
  const v = Math.max(state.minLegs, Math.min(20, parseInt(maxLegsNum.value, 10) || state.minLegs));
  state.maxLegs = v;
  syncRuleInputs();
});
riskStyleSel.addEventListener('change', () => { state.riskStyle = riskStyleSel.value; });
minLegOddsInput.addEventListener('change', () => {
  const v = parseFloat(minLegOddsInput.value);
  state.minLegOdds = Number.isFinite(v) && v >= 1.01 ? v : 1.05;
  minLegOddsInput.value = state.minLegOdds;
});
maxLegOddsInput.addEventListener('change', () => {
  const raw = maxLegOddsInput.value.trim();
  if (!raw) { state.maxLegOdds = null; return; }
  const v = parseFloat(raw);
  state.maxLegOdds = Number.isFinite(v) && v >= 1.01 ? v : null;
});
timeframeSel.addEventListener('change', () => {
  state.timeframe = timeframeSel.value;
  renderWindowNote();
});
includeTodayChk.addEventListener('change', () => {
  state.includeToday = includeTodayChk.checked;
  renderWindowNote();
});
includeCupsChk.addEventListener('change', () => {
  state.includeCups = includeCupsChk.checked;
});

function timeframeWindow(tf, now = new Date(), includeToday = state.includeToday) {
  const WAT_MS = 3600e3, DAY_MS = 864e5;
  const wat = new Date(now.getTime() + WAT_MS);
  const isoWd = (wat.getUTCDay() + 6) % 7;
  const today = Date.UTC(wat.getUTCFullYear(), wat.getUTCMonth(), wat.getUTCDate());
  if (tf === 'weekend') {
    const friday = isoWd >= 4 ? today - (isoWd - 4) * DAY_MS : today + (4 - isoWd) * DAY_MS;
    const start = includeToday ? now : new Date(Math.max(friday - WAT_MS, now.getTime()));
    const end = new Date(friday + (TIMEFRAME_DAYS.weekend + 1) * DAY_MS - WAT_MS - 1000);
    return { start, end };
  }
  const end = new Date(today + (TIMEFRAME_DAYS[tf] + 1) * DAY_MS - WAT_MS - 1000);
  return { start: now, end };
}

function renderWindowNote() {
  const fmt = new Intl.DateTimeFormat('en-NG', {
    weekday: 'short', day: 'numeric', month: 'short',
    hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Africa/Lagos',
  });
  const { start, end } = timeframeWindow(state.timeframe);
  windowNote.textContent = `Window: ${fmt.format(start)} – ${fmt.format(end)} (Lagos).`;
}

// ── Competitions Dropdown ───────────────────────────────────────
leagueDropdownBtn.addEventListener('click', () => {
  const opening = leagueDropdownMenu.hidden;
  leagueDropdownMenu.hidden = !opening;
  leagueDropdownBtn.setAttribute('aria-expanded', String(opening));
});
leagueSearch.addEventListener('input', renderLeagueDropdown);

document.getElementById('leagues-all-btn').addEventListener('click', () => {
  state.leagues = new Set(ALL_LEAGUES.map(l => l.key));
  renderLeagueDropdown();
});
document.getElementById('leagues-clear-btn').addEventListener('click', () => {
  state.leagues.clear();
  renderLeagueDropdown();
});

function renderLeagueDropdown() {
  const q = leagueSearch.value.trim().toLowerCase();
  leagueGroupsEl.innerHTML = '';
  LEAGUE_GROUPS.forEach(group => {
    const matches = group.leagues.filter(l => !q || l.label.toLowerCase().includes(q) || group.title.toLowerCase().includes(q));
    if (!matches.length) return;
    const wrap = document.createElement('div');
    const title = document.createElement('div');
    title.className = 'league-group-title';
    title.textContent = group.title;
    wrap.appendChild(title);
    matches.forEach(({ key, label }) => {
      const opt = document.createElement('label');
      opt.className = 'league-option';
      const input = document.createElement('input');
      input.type = 'checkbox';
      input.checked = state.leagues.has(key);
      input.addEventListener('change', () => {
        if (input.checked) state.leagues.add(key); else state.leagues.delete(key);
        renderLeagueSummary();
      });
      opt.appendChild(input);
      opt.appendChild(document.createTextNode(label));
      wrap.appendChild(opt);
    });
    leagueGroupsEl.appendChild(wrap);
  });
  renderLeagueSummary();
}

function renderLeagueSummary() {
  const n = state.leagues.size;
  if (n === 0) leagueDropdownLbl.textContent = 'Default competitions (none pinned)';
  else if (n === ALL_LEAGUES.length) leagueDropdownLbl.textContent = `All competitions (${n})`;
  else leagueDropdownLbl.textContent = `${n} competition${n === 1 ? '' : 's'} selected`;

  selectedLeaguePills.innerHTML = '';
  [...state.leagues].forEach(key => {
    const pill = document.createElement('button');
    pill.type = 'button';
    pill.className = 'chip';
    const shortName = leagueLabelFor(key).split('·')[0].trim();
    pill.innerHTML = `${escHtml(shortName)} <span class="x" aria-label="Remove">×</span>`;
    pill.addEventListener('click', () => {
      state.leagues.delete(key);
      renderLeagueDropdown();
    });
    selectedLeaguePills.appendChild(pill);
  });
}

// ── Markets & Exclusions ────────────────────────────────────────
document.getElementById('markets-all-btn').addEventListener('click', () => {
  state.preferredMarkets = MARKETS.map(m => m.key).filter(k => !state.excludedMarkets.includes(k));
  renderMarkets();
});
document.getElementById('markets-clear-btn').addEventListener('click', () => {
  state.preferredMarkets = [];
  renderMarkets();
});
document.getElementById('exclusions-clear-btn').addEventListener('click', () => {
  state.excludedTeams = [];
  state.excludedMarkets = [];
  state.excludedOutcomes = [];
  clearOverlapNote();
  renderTeams();
  renderOutcomes();
  renderMarkets();
});

function showOverlapNote(text) { overlapNote.textContent = text; overlapNote.hidden = false; }
function clearOverlapNote() { overlapNote.textContent = ''; overlapNote.hidden = true; }

function togglePreferred(key) {
  clearOverlapNote();
  if (state.excludedMarkets.includes(key)) {
    showOverlapNote(`"${marketLabelFor(key)}" is excluded. Remove it from exclusions first.`);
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
  if (i >= 0) state.excludedMarkets.splice(i, 1);
  else {
    state.excludedMarkets.push(key);
    if (state.preferredMarkets.includes(key)) {
      state.preferredMarkets = state.preferredMarkets.filter(m => m !== key);
      showOverlapNote(`"${marketLabelFor(key)}" removed from preferred because exclude wins.`);
    }
  }
  renderMarkets();
}

function renderMarkets() {
  preferredBox.innerHTML = '';
  excludedBox.innerHTML = '';
  MARKETS.forEach(({ key, label }) => {
    const pref = document.createElement('button');
    pref.type = 'button';
    pref.className = 'chip';
    pref.textContent = label;
    pref.setAttribute('aria-pressed', String(state.preferredMarkets.includes(key)));
    pref.addEventListener('click', () => togglePreferred(key));
    preferredBox.appendChild(pref);

    const exc = document.createElement('button');
    exc.type = 'button';
    exc.className = 'chip excluded';
    exc.textContent = `✕ ${label}`;
    exc.setAttribute('aria-pressed', String(state.excludedMarkets.includes(key)));
    exc.addEventListener('click', () => toggleExcluded(key));
    excludedBox.appendChild(exc);
  });
}

function wireTagInput(inputEl, list, renderFn) {
  inputEl.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    const val = inputEl.value.trim();
    inputEl.value = '';
    if (!val) return;
    if (!list.some(item => item.toLowerCase() === val.toLowerCase())) list.push(val);
    renderFn();
  });
}
wireTagInput(teamInput, state.excludedTeams, renderTeams);
wireTagInput(outcomeInput, state.excludedOutcomes, renderOutcomes);

function renderTagList(container, list, renderFn) {
  container.innerHTML = '';
  list.forEach((name, idx) => {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'chip';
    chip.innerHTML = `${escHtml(name)} <span class="x" aria-label="Remove">×</span>`;
    chip.addEventListener('click', () => { list.splice(idx, 1); renderFn(); });
    container.appendChild(chip);
  });
}
function renderTeams() { renderTagList(teamChips, state.excludedTeams, renderTeams); }
function renderOutcomes() { renderTagList(outcomeChips, state.excludedOutcomes, renderOutcomes); }

// ── Tabs ────────────────────────────────────────────────────────
function switchTab(name) {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    const active = btn.dataset.tab === name;
    btn.classList.toggle('active', active);
    btn.setAttribute('aria-selected', String(active));
  });
  document.querySelectorAll('.tab-panel').forEach(panel => {
    panel.hidden = panel.id !== `tab-${name}`;
  });
}
document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => switchTab(btn.dataset.tab));
});

// ── Build Payload & Submit ──────────────────────────────────────
function buildPayload() {
  return {
    min_total_odds: state.minOdds,
    max_total_odds: state.oddsMode === 'fixed' ? state.minOdds : state.maxOdds,
    min_legs: state.minLegs,
    max_legs: state.maxLegs,
    min_leg_odds: state.minLegOdds,
    max_leg_odds: state.maxLegOdds,
    risk_style: state.riskStyle,
    max_coupons: 5,
    excluded_teams: [...state.excludedTeams],
    preferred_markets: [...state.preferredMarkets],
    excluded_markets: [...state.excludedMarkets],
    excluded_outcomes: [...state.excludedOutcomes],
    leagues: state.leagues.size ? [...state.leagues] : null,
    include_cups: state.includeCups,
    timeframe: state.timeframe,
    include_today: state.includeToday,
  };
}

buildBtn.addEventListener('click', handleBuild);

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
        try { handleEvent(JSON.parse(line.slice(6))); } catch {}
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
      renderResult(result);
      switchTab('coupons');
      break;
    case 'error':
      hideProgressModal();
      setStatus(`✗ ${message}`);
      break;
  }
}

// ── Render Coupons ──────────────────────────────────────────────
function renderResult(result) {
  if (!result) return;
  const { tickets = [], warnings = [], fixture_count = 0, fixtures = [] } = result;
  state.tickets = tickets;
  if (fixtures.length) {
    state.fixtures = fixtures;
    renderExplorer();
  }
  countCoupons.textContent = String(tickets.length);
  countExplorer.textContent = String(state.fixtures.length || fixture_count);
  liveBannerText.innerHTML = `<strong>Live Data Active:</strong> ${fixture_count} fixtures analysed from SportyBet odds &amp; historical form. Verify on sportybet.com before placing. 18+`;

  let html = '<div class="tickets-wrap">';
  if (warnings.length) {
    html += `<div class="warnings-box">${warnings.map(escHtml).join('<br>')}</div>`;
  }
  if (!tickets.length) {
    html += '<div class="empty-state"><p><strong>No coupons could be built.</strong></p><p class="muted">Try adjusting Risk Style, odds range, or competitions.</p></div>';
  }

  tickets.forEach((ticket, idx) => {
    const code = ticket.booking_code || '';
    const risk = (ticket.risk_style || state.riskStyle || 'balanced').toLowerCase();
    const avgOdd = ticket.avg_leg_odds ? Number(ticket.avg_leg_odds).toFixed(2)
      : (ticket.legs.length ? Math.pow(Number(ticket.total_odds), 1 / ticket.legs.length).toFixed(2) : '0.00');
    const inTarget = Number(ticket.total_odds) >= state.minOdds && Number(ticket.total_odds) <= state.maxOdds;
    const isLoaded = state.loadedCouponIdx === idx;

    html += `
    <article class="coupon-card">
      <div class="coupon-header">
        <div class="coupon-title-group">
          <span class="coupon-name">Coupon ${idx + 1}</span>
          <span class="risk-badge risk-${escHtml(risk)}">${escHtml(risk)}</span>
          ${inTarget ? '<span class="target-badge">IN TARGET</span>' : ''}
        </div>
        <div class="coupon-odds-meta">
          <div class="coupon-meta-sub">${ticket.legs.length} leg${ticket.legs.length === 1 ? '' : 's'}<br>avg ${avgOdd}</div>
          <div class="coupon-total-odds">${Number(ticket.total_odds).toFixed(2)}</div>
        </div>
      </div>

      <div class="coupon-legs">
        ${ticket.legs.map((leg, lIdx) => renderLegRow(leg, idx, lIdx)).join('')}
      </div>

      <div class="coupon-footer">
        <div class="ref-text">${code ? `Ref: <strong>${escHtml(code)}</strong>` : 'No booking code · Add manually'}</div>
        <div class="coupon-actions">
          <button type="button" class="secondary-btn" data-save-coupon="${idx}">Save</button>
          <button type="button" class="load-btn${isLoaded ? ' loaded' : ''}" data-load-coupon="${idx}">${isLoaded ? 'Loaded ✓' : 'Load into Slip'}</button>
        </div>
      </div>
    </article>`;
  });

  html += '</div>';
  ticketOut.innerHTML = html;

  ticketOut.querySelectorAll('[data-stats-toggle]').forEach(btn => {
    btn.addEventListener('click', () => toggleStatsPanel(btn));
  });
  ticketOut.querySelectorAll('[data-load-coupon]').forEach(btn => {
    btn.addEventListener('click', () => loadCouponIntoSlip(Number(btn.dataset.loadCoupon)));
  });
  ticketOut.querySelectorAll('[data-save-coupon]').forEach(btn => {
    btn.addEventListener('click', () => {
      const idx = Number(btn.dataset.saveCoupon);
      const t = state.tickets[idx];
      if (!t) return;
      saveSlipRecord(t.booking_code || `Coupon ${idx + 1}`, t.legs);
      btn.textContent = 'Saved ✓';
      setTimeout(() => { btn.textContent = 'Save'; }, 1400);
    });
  });

  // Auto-load the first coupon if slip is empty
  if (tickets.length && !state.slip.legs.length) {
    loadCouponIntoSlip(0);
  }
}

function renderLegRow(leg, couponIdx, legIdx) {
  const f = leg.fixture;
  const s = leg.selection;
  const ko = f.kick_off_utc
    ? new Date(f.kick_off_utc).toLocaleString('en-NG', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Lagos' })
    : '';
  const mTag = s.market_display_name || s.market_type.replace(/_/g, ' ');
  const panelId = `stats-${couponIdx}-${legIdx}`;

  return `
  <div class="coupon-leg-row">
    <div class="leg-main">
      <div class="fixture-name">${escHtml(f.home_team)} vs ${escHtml(f.away_team)}</div>
      <div class="league-name">${escHtml(f.league || '')}${ko ? ` · ${ko}` : ''}</div>
    </div>
    <div class="leg-pick-wrap">
      <span class="market-pill"><span class="market-tag">${escHtml(mTag)}</span> ${escHtml(s.selection_name)}</span>
      ${leg.analysis_id ? `<button type="button" class="stats-btn" data-stats-toggle="${escHtml(panelId)}" data-analysis-id="${escHtml(leg.analysis_id)}" aria-expanded="false">Stats ▾</button>` : ''}
    </div>
    <div class="leg-odds">${Number(s.odds).toFixed(2)}</div>
  </div>
  ${leg.analysis_id ? `<div class="analysis-panel" id="${escHtml(panelId)}" hidden></div>` : ''}`;
}

// ── Stats Breakdown ─────────────────────────────────────────────
const SAMPLE_LABELS = { h2h: 'Head-to-head', home_form: 'Home team form', away_form: 'Away team form' };

function sampleStatus(b) {
  const h2h = b.samples.h2h;
  const h2hOk = h2h.used >= 5 && h2h.rate !== null && h2h.rate >= 0.8;
  const formOk = [b.samples.home_form, b.samples.away_form].every(x => x.rate !== null && x.rate >= 0.8);
  if (h2hOk && formOk) return { label: 'Confirmed', cls: 'status-confirmed' };
  if (h2hOk || formOk) return { label: 'Single source', cls: 'status-single' };
  return { label: 'Risk profile', cls: 'status-none' };
}

function formatMinute(m) {
  const base = Math.floor(m + 1e-9);
  const extra = Math.round((m - base) * 100);
  return extra ? `${base}+${extra}'` : `${base}'`;
}

function renderAnalysis(data) {
  const b = data.breakdown;
  if (!b) {
    return '<p class="analysis-note">No historical stats model covers this market yet — selected using live odds and risk profile.</p>';
  }
  const status = sampleStatus(b);
  const rows = Object.entries(b.samples).map(([key, sm]) => {
    const pct = sm.rate === null ? '—' : `${Math.round(sm.rate * 100)}%`;
    const low = sm.used > 0 && sm.used < 5 ? ' <span class="low-conf">low sample</span>' : '';
    const matches = sm.matches.length ? sm.matches.map(m => {
      const goals = m.goals === null ? '' :
        `<div class="goal-order">${m.goals.map(g => `${formatMinute(g.minute)} ${g.side === 'home' ? 'H' : 'A'}`).join(' · ') || 'no goals'}</div>`;
      return `<li class="${m.hit ? 'hit' : 'miss'}">
        <span class="m-date">${m.date && m.date.length >= 8 ? escHtml(`${m.date.slice(0,4)}-${m.date.slice(4,6)}-${m.date.slice(6,8)}`) : ''}</span>
        ${escHtml(m.home_team)} ${escHtml(m.score)} ${escHtml(m.away_team)}
        <span class="m-mark">${m.hit ? '✓' : '✗'}</span>${goals}</li>`;
    }).join('') : '<li class="muted">No matches in this sample.</li>';
    return `
      <tr><td>${SAMPLE_LABELS[key]}</td><td>${sm.hits}/${sm.used}</td><td>${pct}${low}</td></tr>
      <tr class="sample-matches"><td colspan="3"><ul class="match-list">${matches}</ul></td></tr>`;
  }).join('');
  const used = b.rate_used === null || b.rate_used === undefined ? '—' : `${Math.round(b.rate_used * 100)}%`;
  return `
    <div class="analysis-head">
      <span class="${status.cls}">${status.label}</span>
      <span class="muted">Most cautious sample: ${used}</span>
    </div>
    <table class="analysis-table">
      <thead><tr><th>Sample</th><th>Hits</th><th>Rate</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <p class="analysis-note">Form = recent matches across all competitions. Goal order is shown where the market needs it.</p>`;
}

async function toggleStatsPanel(btn) {
  const panel = document.getElementById(btn.dataset.statsToggle);
  if (!panel) return;
  const opening = panel.hidden;
  panel.hidden = !opening;
  btn.setAttribute('aria-expanded', String(opening));
  btn.textContent = opening ? 'Stats ▴' : 'Stats ▾';
  if (!opening || panel.dataset.loaded) return;

  panel.innerHTML = '<div class="muted">Loading stats breakdown…</div>';
  try {
    const resp = await fetch(`api/analysis/${encodeURIComponent(btn.dataset.analysisId)}`);
    if (!resp.ok) throw new Error((await resp.json()).detail || 'Could not load stats.');
    panel.innerHTML = renderAnalysis(await resp.json());
    panel.dataset.loaded = '1';
  } catch (err) {
    panel.innerHTML = `<div class="analysis-error">${escHtml(err.message)}</div>`;
  }
}

// ── Match Explorer ──────────────────────────────────────────────
explorerSearch.addEventListener('input', renderExplorer);

function renderExplorer() {
  const q = explorerSearch.value.trim().toLowerCase();
  const list = state.fixtures.filter(f =>
    !q ||
    f.home_team.toLowerCase().includes(q) ||
    f.away_team.toLowerCase().includes(q) ||
    (f.league || '').toLowerCase().includes(q)
  );
  countExplorer.textContent = String(state.fixtures.length);
  if (!list.length) {
    explorerOut.innerHTML = `<div class="empty-state"><p><strong>No matching fixtures</strong></p><p class="muted">${state.fixtures.length ? 'Try another search term.' : 'Generate coupons once to populate upcoming fixtures.'}</p></div>`;
    return;
  }
  explorerOut.innerHTML = `<div class="explorer-list">${list.slice(0, 120).map(f => {
    const ko = f.kick_off_utc
      ? new Date(f.kick_off_utc).toLocaleString('en-NG', { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Lagos' })
      : '';
    return `<div class="fixture-card">
      <div class="fixture-card-teams">${escHtml(f.home_team)} vs ${escHtml(f.away_team)}</div>
      <div class="fixture-card-meta">${escHtml(f.league || 'Football')}${ko ? ` · ${ko}` : ''}</div>
    </div>`;
  }).join('')}</div>`;
}

// ── Booking Slip ────────────────────────────────────────────────
function loadCouponIntoSlip(idx) {
  const ticket = state.tickets[idx];
  if (!ticket) return;
  state.loadedCouponIdx = idx;
  state.slip.ref = ticket.booking_code || `Coupon #${idx + 1}`;
  const locked = state.slip.legs.filter(l => state.slip.lockedKeys.has(legKey(l)));
  const merged = [...locked];
  ticket.legs.forEach(leg => {
    if (!merged.some(m => legKey(m) === legKey(leg))) merged.push(leg);
  });
  state.slip.legs = merged;
  renderSlip();
  // Update loaded button state inside generated coupons
  ticketOut.querySelectorAll('[data-load-coupon]').forEach(btn => {
    const active = Number(btn.dataset.loadCoupon) === idx;
    btn.classList.toggle('loaded', active);
    btn.textContent = active ? 'Loaded ✓' : 'Load into Slip';
  });
}

function bonusPctFor(n) {
  if (n < 3) return 0;
  if (n === 3) return 3;
  if (n === 4) return 5;
  if (n === 5) return 10;
  return Math.min(100, 10 + (n - 5) * 5);
}

function renderSlip() {
  const legs = state.slip.legs;
  const count = legs.length;
  const totalOdds = count ? legs.reduce((acc, l) => acc * Number(l.selection.odds), 1) : 1;
  const pct = bonusPctFor(count);
  const baseReturn = count ? state.stake * totalOdds : 0;
  const bonusAmt = state.includeBonus && count >= 3 ? baseReturn * (pct / 100) : 0;
  const potential = baseReturn + bonusAmt;

  slipRefEl.textContent = state.slip.ref ? `Ref: ${state.slip.ref}` : 'No coupon loaded';
  slipCountBadge.textContent = String(count);
  slipSelCount.textContent = String(count);
  slipTotalOdds.textContent = totalOdds.toFixed(2);
  bonusPctLabel.textContent = `${pct}%`;
  slipBonusVal.textContent = fmtMoney(bonusAmt);
  slipReturnVal.textContent = fmtMoney(potential);
  fabSlipCount.textContent = String(count);
  fabSlipOdds.textContent = `${totalOdds.toFixed(2)}x`;

  if (!count) {
    slipLegsEl.innerHTML = '<div class="slip-empty">Click <strong>Load into Slip</strong> on any generated coupon to review, stake, and export selections.</div>';
    return;
  }

  slipLegsEl.innerHTML = legs.map((leg, i) => {
    const key = legKey(leg);
    const locked = state.slip.lockedKeys.has(key);
    const mTag = leg.selection.market_display_name || leg.selection.market_type.replace(/_/g, ' ');
    return `<div class="slip-leg">
      <div class="slip-leg-top">
        <div class="slip-leg-pick">${escHtml(leg.selection.selection_name)}</div>
        <div class="slip-leg-controls">
          <button type="button" class="icon-mini-btn${locked ? ' locked' : ''}" data-lock-leg="${i}" title="${locked ? 'Unlock' : 'Lock selection'}">${locked ? '🔒' : '🔓'}</button>
          <button type="button" class="icon-mini-btn" data-remove-leg="${i}" title="Remove selection">×</button>
        </div>
      </div>
      <div class="slip-leg-match">${escHtml(leg.fixture.home_team)} vs ${escHtml(leg.fixture.away_team)}</div>
      <div class="slip-leg-bottom">
        <span>${escHtml(mTag)} · ${escHtml(leg.fixture.league || '')}</span>
        <span class="slip-leg-odds">${Number(leg.selection.odds).toFixed(2)}</span>
      </div>
    </div>`;
  }).join('');

  slipLegsEl.querySelectorAll('[data-lock-leg]').forEach(btn => {
    btn.addEventListener('click', () => {
      const k = legKey(state.slip.legs[Number(btn.dataset.lockLeg)]);
      if (state.slip.lockedKeys.has(k)) state.slip.lockedKeys.delete(k);
      else state.slip.lockedKeys.add(k);
      renderSlip();
    });
  });
  slipLegsEl.querySelectorAll('[data-remove-leg]').forEach(btn => {
    btn.addEventListener('click', () => {
      const [removed] = state.slip.legs.splice(Number(btn.dataset.removeLeg), 1);
      if (removed) state.slip.lockedKeys.delete(legKey(removed));
      renderSlip();
    });
  });
}

stakeInput.addEventListener('input', () => {
  const v = parseFloat(stakeInput.value);
  state.stake = Number.isFinite(v) && v >= 0 ? v : 0;
  document.querySelectorAll('.stake-presets .preset-pill').forEach(p => {
    p.classList.toggle('active', Number(p.dataset.stake) === state.stake);
  });
  renderSlip();
});
document.querySelectorAll('.stake-presets .preset-pill').forEach(btn => {
  btn.addEventListener('click', () => {
    state.stake = Number(btn.dataset.stake);
    stakeInput.value = state.stake;
    document.querySelectorAll('.stake-presets .preset-pill').forEach(p => p.classList.toggle('active', p === btn));
    renderSlip();
  });
});
bonusToggle.addEventListener('change', () => {
  state.includeBonus = bonusToggle.checked;
  renderSlip();
});

copySlipBtn.addEventListener('click', () => {
  if (!state.slip.legs.length) return;
  const lines = state.slip.legs.map(l =>
    `${l.fixture.home_team} vs ${l.fixture.away_team} | ${l.selection.market_display_name || l.selection.market_type} | ${l.selection.selection_name} | @${l.selection.odds}`
  );
  const total = state.slip.legs.reduce((a, l) => a * Number(l.selection.odds), 1).toFixed(2);
  const text = `Booking Slip (${state.slip.ref || 'Custom'}) — Total Odds: ${total}\n` + lines.join('\n');
  navigator.clipboard.writeText(text).then(() => {
    copySlipBtn.textContent = 'Copied Checklist ✓';
    setTimeout(() => { copySlipBtn.textContent = 'Copy Slip Checklist'; }, 1500);
  });
});

saveSlipBtn.addEventListener('click', () => {
  if (!state.slip.legs.length) return;
  saveSlipRecord(state.slip.ref || 'Custom Slip', state.slip.legs);
  saveSlipBtn.textContent = 'Saved ✓';
  setTimeout(() => { saveSlipBtn.textContent = 'Save Slip'; }, 1400);
});

exportCsvBtn.addEventListener('click', () => {
  if (!state.slip.legs.length) return;
  const rows = [['Home', 'Away', 'League', 'Market', 'Selection', 'Odds']];
  state.slip.legs.forEach(l => {
    rows.push([
      l.fixture.home_team, l.fixture.away_team, l.fixture.league || '',
      l.selection.market_display_name || l.selection.market_type,
      l.selection.selection_name, l.selection.odds,
    ]);
  });
  const csv = rows.map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(',')).join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `sportybet-slip-${(state.slip.ref || 'coupon').replace(/\W+/g, '-')}.csv`;
  a.click();
  URL.revokeObjectURL(url);
});

clearSlipBtn.addEventListener('click', () => {
  state.slip.legs = [];
  state.slip.ref = '';
  state.slip.lockedKeys.clear();
  state.loadedCouponIdx = null;
  renderSlip();
});

// Mobile slip drawer
function setMobileSlipOpen(open) {
  slipPanel.classList.toggle('open', open);
  mobileSlipBackdrop.hidden = !open;
  mobileSlipFab.setAttribute('aria-expanded', String(open));
}
mobileSlipFab.addEventListener('click', () => setMobileSlipOpen(true));
slipCloseBtn.addEventListener('click', () => setMobileSlipOpen(false));
mobileSlipBackdrop.addEventListener('click', () => setMobileSlipOpen(false));

// ── Saved Slips (localStorage) ──────────────────────────────────
function loadSavedSlips() {
  try { return JSON.parse(localStorage.getItem(SAVED_SLIPS_KEY) || '[]'); }
  catch { return []; }
}
function persistSavedSlips() {
  try { localStorage.setItem(SAVED_SLIPS_KEY, JSON.stringify(state.savedSlips)); } catch {}
}
function saveSlipRecord(label, legs) {
  const totalOdds = legs.reduce((a, l) => a * Number(l.selection.odds), 1);
  state.savedSlips.unshift({
    id: Date.now(),
    label,
    totalOdds: Number(totalOdds.toFixed(2)),
    savedAt: new Date().toLocaleString('en-NG'),
    legs,
  });
  state.savedSlips = state.savedSlips.slice(0, 30);
  persistSavedSlips();
  renderSavedSlips();
}
function renderSavedSlips() {
  countSaved.textContent = String(state.savedSlips.length);
  if (!state.savedSlips.length) {
    savedOut.innerHTML = '<div class="empty-state"><p><strong>No saved slips yet</strong></p><p class="muted">Save any coupon or booking slip to keep it in this browser.</p></div>';
    return;
  }
  savedOut.innerHTML = `<div class="tickets-wrap">${state.savedSlips.map(s => `
    <div class="saved-card">
      <div>
        <div class="saved-title">${escHtml(s.label)} · ${s.legs.length} legs · <span class="odds-accent">${Number(s.totalOdds).toFixed(2)}</span></div>
        <div class="saved-meta">Saved ${escHtml(s.savedAt)}</div>
      </div>
      <div class="coupon-actions">
        <button type="button" class="secondary-btn" data-del-saved="${s.id}">Delete</button>
        <button type="button" class="load-btn" data-load-saved="${s.id}">Load</button>
      </div>
    </div>`).join('')}</div>`;
  savedOut.querySelectorAll('[data-load-saved]').forEach(btn => {
    btn.addEventListener('click', () => {
      const rec = state.savedSlips.find(x => x.id === Number(btn.dataset.loadSaved));
      if (!rec) return;
      state.slip.ref = rec.label;
      state.slip.legs = [...rec.legs];
      renderSlip();
      if (window.innerWidth <= 1080) setMobileSlipOpen(true);
    });
  });
  savedOut.querySelectorAll('[data-del-saved]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.savedSlips = state.savedSlips.filter(x => x.id !== Number(btn.dataset.delSaved));
      persistSavedSlips();
      renderSavedSlips();
    });
  });
}

// ── Reset & Refresh Odds ────────────────────────────────────────
resetBtn.addEventListener('click', () => {
  state.oddsMode = 'range';
  state.minOdds = 5;
  state.maxOdds = 12;
  state.minLegs = 3;
  state.maxLegs = 8;
  state.riskStyle = 'balanced';
  state.minLegOdds = 1.05;
  state.maxLegOdds = 4.5;
  state.timeframe = 'weekend';
  state.includeToday = false;
  state.includeCups = false;
  state.leagues = new Set(DEFAULT_LEAGUES);
  state.preferredMarkets = [];
  state.excludedMarkets = [];
  state.excludedTeams = [];
  state.excludedOutcomes = [];
  oddsMaxWrap.hidden = false;
  clearOverlapNote();
  syncRuleInputs();
  renderLeagueDropdown();
  renderMarkets();
  renderTeams();
  renderOutcomes();
});

refreshOddsBtn.addEventListener('click', async () => {
  refreshOddsBtn.disabled = true;
  try {
    const resp = await fetch('api/odds/refresh', { method: 'POST' });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    setStatus('Odds cache cleared. The next Generate Coupons fetches fresh SportyBet prices.');
  } catch (err) {
    setStatus(`Could not clear odds cache: ${err.message}`);
  } finally {
    refreshOddsBtn.disabled = false;
  }
});

// ── Theme toggle (synced with site via oddbanker_theme) ─────────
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
    try { localStorage.setItem('oddbanker_theme', isDark ? 'dark' : 'light'); } catch {}
    applyThemeLabel();
  });
}

// ── Preload cached fixtures for Match Explorer (non-blocking) ───
fetch('api/fixtures').then(r => r.ok ? r.json() : null).then(data => {
  if (data && Array.isArray(data.fixtures) && data.fixtures.length) {
    state.fixtures = data.fixtures;
    renderExplorer();
    liveBannerText.innerHTML = `<strong>Live Data Active:</strong> ${data.fixture_count} cached SportyBet fixtures ready. Verify on sportybet.com before placing. 18+`;
  }
}).catch(() => {});

// ── Init ────────────────────────────────────────────────────────
syncRuleInputs();
renderLeagueDropdown();
renderMarkets();
renderTeams();
renderOutcomes();
renderSavedSlips();
renderSlip();
