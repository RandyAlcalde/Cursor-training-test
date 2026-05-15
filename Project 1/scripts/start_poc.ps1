# Start Charter POC API on http://127.0.0.1:8000 (for ui-preview.html or React dev).
# Requires Python 3.11+ on PATH or under .venv.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

function Resolve-PythonExe {
    $venvPy = Join-Path $root ".venv\Scripts\python.exe"
    if (Test-Path $venvPy) { return $venvPy }
    foreach ($ver in @("313", "312", "311")) {
        $p = "$env:LOCALAPPDATA\Programs\Python\Python$ver\python.exe"
        if (Test-Path $p) { return $p }
    }
    $cmd = Get-Command py -ErrorAction SilentlyContinue
    if ($cmd) { return "py" }
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notmatch "WindowsApps") { return $cmd.Source }
    return $null
}

$py = Resolve-PythonExe
if (-not $py) {
    Write-Host "No usable Python found. Install 3.11+ from https://www.python.org/downloads/ (check 'Add to PATH'), then re-run this script."
    exit 1
}

Write-Host "Using: $py"

if (-not (Test-Path (Join-Path $root ".venv\Scripts\python.exe"))) {
    Write-Host "Creating .venv ..."
    if ($py -eq "py") { & py -3 -m venv .venv }
    else { & $py -m venv .venv }
}

$venvPy = Join-Path $root ".venv\Scripts\python.exe"
& $venvPy -m pip install -q -U pip
& $venvPy -m pip install -q -e ".[dev]"

Write-Host "Generating fixtures (charter sample + export templates)..."
& $venvPy (Join-Path $root "scripts\bootstrap_fixtures.py")

Write-Host ""
Write-Host "API:  http://127.0.0.1:8000/docs"
Write-Host "UI:   file:///.../frontend/ui-preview.html  OR  http://127.0.0.1:8000/ui"
Write-Host "Press Ctrl+C to stop."
Write-Host ""

& $venvPy -m uvicorn charter_poc.api.app:app --host 127.0.0.1 --port 8000 --reload
