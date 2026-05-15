# Local setup

## Prerequisites

- Python 3.11+ (required)
- Node.js 18+ (optional — only for the full React UI, Vite dev on 5173, or ZIP export flow in the browser)

## One-time setup

From the repository root (`Cursor Project`):

1. Create a virtual environment and install the app with dev dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

2. Generate fixture files (charter sample + timeline/kickoff templates used by export):

```powershell
python scripts/bootstrap_fixtures.py
```

3. Install frontend dependencies:

```powershell
cd frontend
npm install
cd ..
```

## Run the stack

### Quick start (Windows)

From the repo root in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\start_poc.ps1
```

That creates `.venv` if needed, installs the package, runs `bootstrap_fixtures.py`, and starts the API on port **8000**. Then open `frontend/ui-preview.html` (see Option 0) or **http://127.0.0.1:8000/ui**.

### Option 0 — Full app in one HTML file (file:// or /ui)

`frontend/ui-preview.html` runs the **same workflow** as the React app (session, parse, preview edits, workspace with stub AI, ZIP export) using `fetch` to the API.

1. Start the API: `uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000`
2. Open the file in your browser. Example (spaces → `%20`):

**file:///C:/Users/ralcalde001/Desktop/Cursor%20Project/frontend/ui-preview.html**

Or double-click `ui-preview.html` in Explorer. The banner **API base** defaults to `http://127.0.0.1:8000` when using `file://` (required for CORS).

The same file is served at **http://127.0.0.1:8000/ui** when you run:

```powershell
uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000 --reload
```

With no built React app, **http://127.0.0.1:8000/** also shows this preview.

### Option 0b — Minimal working parse (still no full React app)

**http://127.0.0.1:8000/lite**

You get a tiny page that creates a session and can **upload a charter `.xlsx`** and show the **parse JSON**. It does **not** include the full workspace, approvals, or ZIP download (those need the React app below).

```powershell
uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000 --reload
```

Use the sample charter after `python scripts/bootstrap_fixtures.py`:  
`fixtures/source/official_project_charter_template.xlsx`

### Option A — One process (no port 5173)

Use this if **http://127.0.0.1:5173** shows “connection failed” (nothing is listening there until Vite runs).

1. Build the UI for the API (once, or after frontend changes):

```powershell
cd frontend
npm install
npm run build:embed
```

2. Start only the API (from repo root, venv active):

```powershell
uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000 --reload
```

3. Open **http://127.0.0.1:8000/** (redirects to the app) or **http://127.0.0.1:8000/app/**

API docs: http://127.0.0.1:8000/docs

### Option B — Vite dev server (hot reload)

**API (port 8000):**

```powershell
uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000 --reload
```

**Frontend (Vite proxies `/api` to the API):**

```powershell
cd frontend
npm install
npm run dev
```

Or from the repo root: `npm run dev`

- Dev UI: **http://127.0.0.1:5173/**

Copy `.env.example` to `.env` only if you need to override template paths or session TTL; the API reads environment variables from your shell (use `set` / `$env:` on Windows, or a process manager that loads `.env`).

## Tests

```powershell
pytest
```

```powershell
cd frontend
npm test
```

## No database

This POC does not use a database; there are no migrations or seed scripts.
