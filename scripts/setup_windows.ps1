# One-time setup for Windows 11 (PowerShell 5+).
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
#
# Creates a lightweight virtual environment that can see the already
# installed Python packages (--system-site-packages) so the disk cost stays
# small, installs anything missing, checks Playwright Chromium, creates a
# .env from .env.example and initialises the SQLite database.

param(
    [switch]$NoVenv,
    [switch]$SkipBrowsers
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Write-Step($text) { Write-Host "`n==> $text" -ForegroundColor Cyan }

Write-Step "Python"
python --version
if ($LASTEXITCODE -ne 0) {
    throw "Python was not found on PATH. Install Python 3.11+ from https://www.python.org/downloads/ and tick 'Add python.exe to PATH'."
}

if ($NoVenv) {
    $py = "python"
} else {
    $venv = Join-Path $root ".venv"
    if (-not (Test-Path $venv)) {
        Write-Step "Creating .venv (reusing global site-packages)"
        python -m venv $venv --system-site-packages
    }
    $py = Join-Path $venv "Scripts\python.exe"
}

Write-Step "Installing Python dependencies"
& $py -m pip install --upgrade pip --quiet
& $py -m pip install -r (Join-Path $root "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "pip install failed. Check your network connection, then re-run this script." }

if (-not $SkipBrowsers) {
    Write-Step "Checking Playwright Chromium"
    & $py -m playwright install chromium
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Chromium install did not complete. PDF rendering and automated forms need it. Run: $py -m playwright install chromium"
    }
}

if (-not (Test-Path (Join-Path $root ".env"))) {
    Write-Step "Creating .env from .env.example"
    Copy-Item (Join-Path $root ".env.example") (Join-Path $root ".env")
    $secret = & $py -c "import secrets;print(secrets.token_urlsafe(32))"
    (Get-Content (Join-Path $root ".env")) -replace "^APP_SECRET_KEY=.*", "APP_SECRET_KEY=$secret" |
        Set-Content (Join-Path $root ".env") -Encoding utf8
}

Write-Step "Initialising the database"
& $py -m app.cli init-db

Write-Step "Checking the local LLM (optional)"
$ollama = Get-Command ollama -ErrorAction SilentlyContinue
if ($ollama) {
    $models = & ollama list 2>$null
    if ($models -match "qwen2\.5:3b") {
        Write-Host "Ollama + qwen2.5:3b found. Add --llm to a run to enable enrichment." -ForegroundColor Green
    } else {
        Write-Host "Ollama found, but qwen2.5:3b is not pulled. Optional: ollama pull qwen2.5:3b" -ForegroundColor Yellow
    }
} else {
    Write-Host "Ollama not installed. The agent works fully without it (deterministic scoring)." -ForegroundColor Yellow
}

Write-Step "Done"
Write-Host "Start the dashboard:  powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1"
Write-Host "First demo:           $py -m app.cli demo"
Write-Host "Daily dry run:        powershell -ExecutionPolicy Bypass -File .\scripts\run_daily.ps1"
