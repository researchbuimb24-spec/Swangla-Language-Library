"""Accessible, responsive Community Pilot Research Portal (10 core workflows)."""

from __future__ import annotations

_PORTAL_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Swangla / Pattani Community Pilot Portal</title>
  <style>
    :root { --bg:#f7f6f2; --card:#fff; --ink:#1f2937; --muted:#5b6472; --accent:#1b5e4a; --border:#dcd9d0; --warn:#8a4b08; --err:#991b1b; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background:var(--bg); color:var(--ink); line-height:1.5; }
    header { background:var(--accent); color:#fff; padding:1rem 1.25rem; }
    header h1 { margin:0; font-size:1.25rem; }
    header p { margin:0.25rem 0 0; font-size:0.875rem; opacity:0.9; }
    nav { display:flex; flex-wrap:wrap; gap:0.4rem; padding:0.75rem 1.25rem; background:#fff; border-bottom:1px solid var(--border); }
    nav button { background:var(--bg); border:1px solid var(--border); border-radius:6px; padding:0.4rem 0.7rem; cursor:pointer; color:var(--ink); font-size:0.85rem; }
    nav button.active, nav button:hover { background:var(--accent); color:#fff; border-color:var(--accent); }
    main { max-width:1100px; margin:1.25rem auto; padding:0 1rem 3rem; }
    section { display:none; background:var(--card); border:1px solid var(--border); border-radius:8px; padding:1.25rem; margin-bottom:1rem; }
    section.active { display:block; }
    h2 { margin-top:0; font-size:1.15rem; border-bottom:1px solid var(--border); padding-bottom:0.4rem; }
    .badge { display:inline-block; padding:0.15rem 0.5rem; border-radius:999px; font-size:0.75rem; background:#e6efe9; color:var(--accent); font-weight:600; }
    .badge.warn { background:#fef3c7; color:var(--warn); }
    .msg { color:var(--err); font-size:0.85rem; min-height:1.2rem; }
    input, select, textarea { width:100%; max-width:460px; padding:0.45rem; margin:0.25rem 0 0.75rem; border:1px solid var(--border); border-radius:6px; font:inherit; }
    button.primary { background:var(--accent); color:#fff; border:none; border-radius:6px; padding:0.5rem 0.9rem; cursor:pointer; margin-right:0.4rem; }
    pre { background:#f3f4f6; padding:0.75rem; border-radius:6px; overflow:auto; font-size:0.82rem; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.75rem; }
    .stat { border:1px solid var(--border); border-radius:6px; padding:0.75rem; background:var(--bg); }
    .stat .val { font-size:1.5rem; font-weight:700; color:var(--accent); }
    label { font-size:0.875rem; font-weight:600; display:block; }
    @media (max-width:600px) { header h1 { font-size:1.05rem; } }
  </style>
</head>
<body>
  <header>
    <h1>Swangla / Pattani Community Pilot Portal</h1>
    <p>Pattani (<code>patt1248</code>, ISO 639-3: <code>lae</code>) — Local/proxy research pilot. Historical data only; zero fabricated community records.</p>
  </header>
  <nav aria-label="Pilot workflows">
    <button data-tab="login" class="active">1. Login</button>
    <button data-tab="dashboard">2. Research Stats</button>
    <button data-tab="dictionary">Dictionary Explorer</button>
    <button data-tab="submit-word">3. Vocab Submission</button>
    <button data-tab="submit-sentence">4. Sentence Submission</button>
    <button data-tab="submit-audio">5. Audio Metadata</button>
    <button data-tab="mine">6. My Submissions</button>
    <button data-tab="reviews">7. Reviewer Dashboard</button>
    <button data-tab="promote">8. Promotion</button>
    <button data-tab="dialects">Dialect Comparison</button>
  </nav>
  <main>
    <section id="login" class="active">
      <h2>Researcher / Contributor Login</h2>
      <label for="l-user">Username</label><input id="l-user" autocomplete="username">
      <label for="l-pass">Password</label><input id="l-pass" type="password" autocomplete="current-password">
      <button class="primary" onclick="doLogin()">Sign In</button>
      <button class="primary" onclick="doLogout()">Sign Out</button>
      <div class="msg" id="l-msg"></div>
      <pre id="l-out">Not signed in.</pre>
    </section>

    <section id="dashboard">
      <h2>Research Dashboard &amp; Statistics</h2>
      <div class="grid" id="dash-stats"><div class="stat">Loading verified stats…</div></div>
      <p><span class="badge warn">Pilot Notice</span> Community-verified count stays 0 until verified with consenting native speakers.</p>
      <p>Village Research &amp; Cultural Archive counts (8 copyright-safe manifests, 0 documents) and Data-Quality Reports are available via the API (<code>/api/villages/stats</code>, <code>/api/archive</code>, <code>/api/reports/quality</code>).</p>
    </section>

    <section id="dictionary">
      <h2>Dictionary Explorer</h2>
      <label for="dict-q">Search headword or English gloss</label><input id="dict-q" placeholder="e.g., water, Idi, Ṭirā">
      <label for="dict-var">Variety filter</label>
      <select id="dict-var"><option value="">All varieties (kept distinct)</option><option value="general_manchati_pattani">General Manchati / Pattani</option><option value="chamba_lahuli">Chamba-Lahuli</option></select>
      <button class="primary" onclick="searchDict()">Search</button>
      <pre id="dict-out"></pre>
    </section>

    <section id="submit-word">
      <h2>Vocabulary Submission</h2>
      <p><span class="badge warn">Auth Required</span> Sign in on tab 1 before submitting.</p>
      <label for="w-spell">Original spelling *</label><input id="w-spell" required>
      <label for="w-rom">Roman transliteration (optional)</label><input id="w-rom">
      <label for="w-var">Variety *</label>
      <select id="w-var"><option value="swangla_specific">swangla_specific</option><option value="general_manchati_pattani">general_manchati_pattani</option><option value="chamba_lahuli">chamba_lahuli</option></select>
      <label for="w-en">English meaning (optional)</label><input id="w-en">
      <label for="w-hi">Hindi meaning (optional)</label><input id="w-hi">
      <label for="w-pos">Part of speech (optional)</label><input id="w-pos">
      <label for="w-vil">Village (optional)</label><input id="w-vil">
      <label for="w-src">Source note (optional)</label><input id="w-src">
      <label><input id="w-consent" type="checkbox" style="width:auto"> Speaker consent granted *</label>
      <label><input id="w-attr" type="checkbox" style="width:auto"> Allow public name attribution (unchecked = anonymous)</label>
      <button class="primary" onclick="submitWord()">Submit Word</button>
      <div class="msg" id="w-msg"></div>
      <pre id="w-out"></pre>
    </section>

    <section id="submit-sentence">
      <h2>Sentence Collection &amp; Submission</h2>
      <p><span class="badge warn">Auth Required</span> Sign in on tab 1 before submitting.</p>
      <label for="s-text">Native-language sentence *</label><textarea id="s-text" rows="2"></textarea>
      <label for="s-rom">Roman transliteration (optional)</label><input id="s-rom">
      <label for="s-var">Variety *</label>
      <select id="s-var"><option value="swangla_specific">swangla_specific</option><option value="general_manchati_pattani">general_manchati_pattani</option><option value="chamba_lahuli">chamba_lahuli</option></select>
      <label for="s-en">English translation (optional)</label><input id="s-en">
      <label for="s-hi">Hindi translation (optional)</label><input id="s-hi">
      <label for="s-vil">Village (optional)</label><input id="s-vil">
      <label for="s-src">Source note (optional)</label><input id="s-src">
      <label><input id="s-consent" type="checkbox" style="width:auto"> Speaker consent granted *</label>
      <label><input id="s-attr" type="checkbox" style="width:auto"> Allow public name attribution</label>
      <button class="primary" onclick="submitSentence()">Submit Sentence</button>
      <div class="msg" id="s-msg"></div>
      <pre id="s-out"></pre>
    </section>

    <section id="submit-audio">
      <h2>Audio Collection &amp; Metadata Submission</h2>
      <p><span class="badge warn">No ASR / No Scoring</span> No trained ASR or pronunciation scoring model exists.</p>
      <label for="a-tid">Target entry/sentence ID *</label><input id="a-tid">
      <label for="a-fmt">Format *</label><select id="a-fmt"><option value="wav">wav</option><option value="flac">flac</option></select>
      <label for="a-qual">Quality rating (optional)</label><input id="a-qual" placeholder="good / fair / noisy">
      <label><input id="a-consent" type="checkbox" style="width:auto"> Speaker consent granted *</label>
      <label><input id="a-attr" type="checkbox" style="width:auto"> Allow public name attribution</label>
      <button class="primary" onclick="submitAudio()">Submit Audio Metadata</button>
      <pre id="a-out"></pre>
    </section>

    <section id="mine">
      <h2>Submission Status Tracking</h2>
      <button class="primary" onclick="loadJSON('/api/submissions/mine','mine-out')">Refresh My Submissions</button>
      <pre id="mine-out"></pre>
    </section>

    <section id="reviews">
      <h2>Reviewer Dashboard &amp; Review Management</h2>
      <button class="primary" onclick="loadJSON('/api/reviews/pending','rev-out')">Load Pending Reviews</button>
      <label for="r-id">Item ID</label><input id="r-id">
      <label for="r-status">Target approval status</label>
      <select id="r-status"><option value="community_verified">community_verified</option><option value="documented">documented</option></select>
      <label for="r-cmt">Reviewer comment</label><input id="r-cmt">
      <button class="primary" onclick="reviewAction('approve')">Approve</button>
      <button class="primary" onclick="reviewAction('correct')">Request Correction</button>
      <button class="primary" onclick="reviewAction('reject')">Reject</button>
      <div class="msg" id="r-msg"></div>
      <pre id="rev-out"></pre>
    </section>

    <section id="promote">
      <h2>Promotion Preview &amp; Authorized Execution</h2>
      <label for="p-id">Approved Item ID</label><input id="p-id">
      <button class="primary" onclick="promoAction('/api/promotions/preview')">Preview Promotion</button>
      <button class="primary" onclick="promoAction('/api/promotions/execute')">Execute Authorized Promotion</button>
      <pre id="p-out"></pre>
    </section>

    <section id="dialects">
      <h2>Dialect Comparison</h2>
      <button class="primary" onclick="loadJSON('/api/dialects/compare','dia-out')">Compare Manchati/Pattani vs Chamba-Lahuli</button>
      <pre id="dia-out"></pre>
    </section>
  </main>
  <script>
    let SESSION_TOKEN = '';
    let CSRF_TOKEN = '';
    document.querySelectorAll('nav button').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('nav button, section').forEach(el => el.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById(btn.dataset.tab).classList.add('active');
        if (btn.dataset.tab === 'dashboard') refreshStats();
      });
    });
    const hdrs = () => {
      const h = {'Content-Type':'application/json'};
      if (SESSION_TOKEN) h['Authorization'] = 'Bearer ' + SESSION_TOKEN;
      if (CSRF_TOKEN) h['X-CSRF-Token'] = CSRF_TOKEN;
      return h;
    };
    async function apiFetch(url, opts, outId, msgId) {
      const outEl = outId ? document.getElementById(outId) : null;
      const msgEl = msgId ? document.getElementById(msgId) : null;
      try {
        const r = await fetch(url, {credentials:'same-origin', ...opts});
        const text = await r.text();
        let data;
        try { data = text ? JSON.parse(text) : {}; } catch { data = {raw: text}; }
        if (msgEl) msgEl.textContent = r.ok ? '' : (data.error || `Request failed (${r.status})`);
        if (outEl) outEl.textContent = JSON.stringify(data, null, 2);
        return {ok: r.ok, status: r.status, data};
      } catch (err) {
        const message = err && err.message ? err.message : 'Network error';
        if (msgEl) msgEl.textContent = message;
        if (outEl) outEl.textContent = JSON.stringify({error: message}, null, 2);
        return {ok: false, status: 0, data: {error: message}};
      }
    }
    async function loadJSON(url, outId) {
      await apiFetch(url, {headers: hdrs()}, outId);
    }
    async function refreshStats() {
      const res = await apiFetch('/api/stats/summary', {headers: hdrs()});
      if (!res.ok) return;
      const d = res.data;
      document.getElementById('dash-stats').innerHTML = `
        <div class="stat"><div class="val">${d.historical_entries}</div><div>Historical Entries (LSI 1909)</div></div>
        <div class="stat"><div class="val">${d.fieldwork_vocab_submissions}</div><div>New Vocab Submissions</div></div>
        <div class="stat"><div class="val">${d.community_verified_entries}</div><div>Community-Verified Entries</div></div>`;
    }
    async function doLogin() {
      const res = await apiFetch('/api/auth/login', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({
        username: document.getElementById('l-user').value.trim(),
        password: document.getElementById('l-pass').value,
        use_cookie: true
      })}, null, 'l-msg');
      const d = res.data;
      if (res.ok) { SESSION_TOKEN = d.token; CSRF_TOKEN = d.csrf_token; }
      document.getElementById('l-out').textContent = JSON.stringify(d.user ? {user: d.user, expires_at: d.expires_at} : d, null, 2);
    }
    async function doLogout() {
      await apiFetch('/api/auth/logout', {method:'POST', headers:hdrs()}, 'l-out', 'l-msg');
      SESSION_TOKEN = ''; CSRF_TOKEN = '';
    }
    async function searchDict() {
      const q = encodeURIComponent(document.getElementById('dict-q').value);
      const v = encodeURIComponent(document.getElementById('dict-var').value);
      await loadJSON(`/api/dictionary?q=${q}&variety=${v}&page=1&page_size=25`, 'dict-out');
    }
    async function submitWord() {
      const sp = document.getElementById('w-spell').value.trim();
      const cn = document.getElementById('w-consent').checked;
      if (!sp || !cn) { document.getElementById('w-msg').textContent = 'Spelling and consent are required.'; return; }
      await apiFetch('/api/submissions/word', {method:'POST', headers:hdrs(), body:JSON.stringify({
        original_spelling: sp, roman_transliteration: document.getElementById('w-rom').value || null,
        variety_scope: document.getElementById('w-var').value,
        english: document.getElementById('w-en').value || null, hindi: document.getElementById('w-hi').value || null,
        pos: document.getElementById('w-pos').value || null, village: document.getElementById('w-vil').value || null,
        source_note: document.getElementById('w-src').value || null, consent_granted: cn,
        public_attribution_allowed: document.getElementById('w-attr').checked
      })}, 'w-out', 'w-msg');
    }
    async function submitSentence() {
      const tx = document.getElementById('s-text').value.trim();
      const cn = document.getElementById('s-consent').checked;
      if (!tx || !cn) { document.getElementById('s-msg').textContent = 'Sentence text and consent are required.'; return; }
      await apiFetch('/api/submissions/sentence', {method:'POST', headers:hdrs(), body:JSON.stringify({
        native_text: tx, roman_transliteration: document.getElementById('s-rom').value || null,
        variety_scope: document.getElementById('s-var').value,
        english_translation: document.getElementById('s-en').value || null,
        hindi_translation: document.getElementById('s-hi').value || null,
        village: document.getElementById('s-vil').value || null,
        source_note: document.getElementById('s-src').value || null, consent_granted: cn,
        public_attribution_allowed: document.getElementById('s-attr').checked
      })}, 's-out', 's-msg');
    }
    async function submitAudio() {
      await apiFetch('/api/submissions/audio', {method:'POST', headers:hdrs(), body:JSON.stringify({
        target_id: document.getElementById('a-tid').value.trim(), format: document.getElementById('a-fmt').value,
        quality_rating: document.getElementById('a-qual').value || null, consent_granted: document.getElementById('a-consent').checked,
        public_attribution_allowed: document.getElementById('a-attr').checked
      })}, 'a-out');
    }
    async function reviewAction(action) {
      const rawId = document.getElementById('r-id').value.trim();
      if (!rawId) { document.getElementById('r-msg').textContent = 'Item ID is required.'; return; }
      const id = encodeURIComponent(rawId);
      await apiFetch(`/api/reviews/${id}`, {method:'POST', headers:hdrs(), body:JSON.stringify({
        action, target_status: document.getElementById('r-status').value, comment: document.getElementById('r-cmt').value
      })}, 'rev-out', 'r-msg');
    }
    async function promoAction(url) {
      await apiFetch(url, {method:'POST', headers:hdrs(), body:JSON.stringify({item_id: document.getElementById('p-id').value.trim()})}, 'p-out');
    }
    refreshStats();
  </script>
</body>
</html>
"""


def render_portal_html() -> str:
    """Return the accessible, responsive Community Pilot HTML5 portal."""
    return _PORTAL_HTML
