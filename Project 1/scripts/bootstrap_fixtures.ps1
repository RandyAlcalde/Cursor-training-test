# Creates fixtures under fixtures/ for local dev (charter + timeline + kickoff templates).
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root
python scripts/bootstrap_fixtures.py
if ($LASTEXITCODE -ne 0) {
  throw "bootstrap_fixtures.py failed (exit $LASTEXITCODE). Ensure Python 3.11+ and: pip install -e ."
}
