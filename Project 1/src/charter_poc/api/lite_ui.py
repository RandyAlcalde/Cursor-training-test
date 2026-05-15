"""Single-page HTML UI served by FastAPI — no Node/npm build required."""

from __future__ import annotations

# Self-contained page: session + charter parse only. Full workflow remains in the React app.
LITE_UI_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Charter POC — minimal UI</title>
<style>
:root { color-scheme: light dark; }
body { font-family: system-ui, sans-serif; max-width: 52rem; margin: 0 auto; padding: 1.25rem; line-height: 1.5; }
h1 { font-size: 1.35rem; }
.panel { border: 1px solid #8884; border-radius: 10px; padding: 1rem 1.25rem; margin: 1rem 0; }
.ok { color: #0a0; }
.err { color: #c00; white-space: pre-wrap; }
pre { overflow: auto; max-height: 50vh; font-size: 0.8rem; background: #8882; padding: 0.75rem; border-radius: 6px; }
label { display: block; font-weight: 600; margin-bottom: 0.35rem; }
input[type=file] { margin-bottom: 0.5rem; }
a { color: inherit; }
.muted { opacity: 0.85; font-size: 0.9rem; }
</style>
</head>
<body>
<h1>Charter POC — minimal UI (no build)</h1>
<p class="muted">Uses this API only. For the full React flow (workspace, approvals, ZIP export), you still need
<code>npm run build:embed</code> or <code>npm run dev</code> — see project <code>docs/local-setup.md</code>.</p>

<div class="panel">
  <div><strong>Session</strong></div>
  <p id="sid" class="muted">Creating…</p>
</div>

<div class="panel">
  <label for="f">Upload charter (.xlsx)</label>
  <input type="file" id="f" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"/>
  <button type="button" id="go">Parse</button>
  <p id="msg"></p>
  <pre id="out" hidden></pre>
</div>

<p class="muted"><a href="/docs">OpenAPI /docs</a>
· <a href="/">Home</a>
<span id="app-link"></span></p>

<script>
(function () {
  const sidEl = document.getElementById('sid');
  const msgEl = document.getElementById('msg');
  const outEl = document.getElementById('out');
  const appLink = document.getElementById('app-link');

  fetch('/app/index.html', { method: 'HEAD' }).then(function (r) {
    if (r.ok) appLink.innerHTML = ' · <a href="/app/">Full React app</a>';
  }).catch(function () {});

  fetch('/api/sessions', { method: 'POST' })
    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(function (j) {
      sidEl.textContent = j.session_id || JSON.stringify(j);
      sidEl.className = 'ok';
    })
    .catch(function (e) {
      sidEl.textContent = 'Failed: ' + e.message;
      sidEl.className = 'err';
    });

  document.getElementById('go').onclick = function () {
    var inp = document.getElementById('f');
    var file = inp.files && inp.files[0];
    msgEl.textContent = '';
    outEl.hidden = true;
    if (!file) { msgEl.textContent = 'Choose a file first.'; msgEl.className = 'err'; return; }
    var fd = new FormData();
    fd.append('file', file);
    msgEl.textContent = 'Uploading…';
    msgEl.className = '';
    fetch('/api/parse-charter', { method: 'POST', body: fd })
      .then(function (r) {
        return r.text().then(function (t) {
          if (!r.ok) throw new Error('HTTP ' + r.status + '\\n' + t);
          return t;
        });
      })
      .then(function (t) {
        msgEl.textContent = 'Parse OK.';
        msgEl.className = 'ok';
        try {
          outEl.textContent = JSON.stringify(JSON.parse(t), null, 2);
        } catch (e) {
          outEl.textContent = t;
        }
        outEl.hidden = false;
      })
      .catch(function (e) {
        msgEl.textContent = e.message;
        msgEl.className = 'err';
      });
  };
})();
</script>
</body>
</html>"""
