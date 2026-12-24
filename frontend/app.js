'use strict';

const prefInput  = document.getElementById('pref-input');
const submitBtn  = document.getElementById('submit-btn');
const messages   = document.getElementById('messages');
const ticketOut  = document.getElementById('ticket-output');

// ── Submit handler ──────────────────────────────────────────────
submitBtn.addEventListener('click', handleSubmit);
prefInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSubmit();
});

async function handleSubmit() {
  const text = prefInput.value.trim();
  if (!text) return;

  submitBtn.disabled = true;
  prefInput.disabled = true;

  addMsg('user', text);
  prefInput.value = '';

  let statusEl = addMsg('status', 'Starting…');
  ticketOut.innerHTML = '';

  try {
    const res = await fetch('/api/curate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });

    if (!res.ok) {
      throw new Error(`Server error ${res.status}`);
    }

    const reader = res.body.getReader();
    const dec    = new TextDecoder();
    let   buf    = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buf += dec.decode(value, { stream: true });
      const lines = buf.split('\n');
      buf = lines.pop(); // keep incomplete line

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const event = JSON.parse(line.slice(6));
          handleEvent(event, statusEl);
          if (event.status === 'done' || event.status === 'error') {
            statusEl = null;
          }
        } catch {}
      }
    }
  } catch (err) {
    setStatus(statusEl, `Error: ${err.message}`);
  } finally {
    submitBtn.disabled = false;
    prefInput.disabled = false;
    prefInput.focus();
  }
}

// ── Event handler ───────────────────────────────────────────────
function handleEvent(event, statusEl) {
  const { status, message, result } = event;

  switch (status) {
    case 'parsing':
    case 'scraping':
    case 'building':
    case 'booking':
    case 'parsed':
      setStatus(statusEl, message);
      break;

    case 'done':
      setStatus(statusEl, '✓ Done');
      renderResult(result);
      break;

    case 'error':
      setStatus(statusEl, `✗ ${message}`);
      break;
  }
}

// ── Chat helpers ────────────────────────────────────────────────
function addMsg(role, text) {
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.innerHTML = `<div class="bubble">${escHtml(text)}</div>`;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

function setStatus(el, text) {
  if (!el) return;
  el.querySelector('.bubble').textContent = text;
  messages.scrollTop = messages.scrollHeight;
}

function escHtml(s) {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── Ticket rendering ─────────────────────────────────────────────
function renderResult(result) {
  if (!result) return;

  const { tickets = [], warnings = [], preferences, fixture_count } = result;

  let html = `<div class="tickets-wrap">`;

  if (warnings.length) {
    html += `<div class="warnings-box">
      ${warnings.map(w => escHtml(w)).join('<br>')}
    </div>`;
  }

  if (!tickets.length) {
    html += `<div class="empty-state"><p>No tickets could be built.</p></div>`;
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
            : `<div class="no-code-warning">⚠ No booking code — add picks manually</div>`}
        </div>
        <div class="total-odds-badge">${ticket.total_odds.toFixed(2)}x</div>
      </div>

      <table class="legs-table">
        <thead>
          <tr>
            <th>Fixture</th>
            <th>Market</th>
            <th>Pick</th>
            <th>Odds</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          ${ticket.legs.map(leg => renderLeg(leg)).join('')}
        </tbody>
      </table>

      ${ticket.fallback_text ? renderFallback(ticket.fallback_text, idx) : ''}
    </div>`;
  });

  html += `</div>`;
  ticketOut.innerHTML = html;

  // Wire copy buttons
  document.querySelectorAll('[data-copy]').forEach(btn => {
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
  return `
  <tr>
    <td>
      <div class="fixture-name">${escHtml(f.home_team)} vs ${escHtml(f.away_team)}</div>
      ${f.league ? `<div class="league-name">${escHtml(f.league)}${ko ? ' · ' + ko : ''}</div>` : ''}
    </td>
    <td>${escHtml(s.market_display_name || s.market_type)}</td>
    <td class="pick-name">${escHtml(s.selection_name)}</td>
    <td class="odds-val">${s.odds}</td>
    <td>
      <button class="copy-row-btn" data-copy="${escHtml(copyText)}">Copy</button>
    </td>
  </tr>
  <tr>
    <td colspan="5" class="reasoning">${escHtml(leg.reasoning)}</td>
  </tr>`;
}

function renderFallback(text, idx) {
  return `
  <div class="fallback-block">
    <pre>${escHtml(text)}</pre>
    <button class="copy-all-btn" data-copy="${escHtml(text)}">Copy all picks</button>
  </div>`;
}
