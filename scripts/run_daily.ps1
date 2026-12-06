# Daily pipeline run (dry-run unless -Live is given).
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_daily.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\run_daily.ps1 -Llm -Target 10
#
# -Live only has an effect when AGENT_LIVE_SUBMIT=1 *and* config/sources.yaml
# enables live_submit for the target domain. Everything else is a dry run:
# forms may be filled but Submit is never clicked outside authorised domains.

param(
    [switch]$Live,
    [switch]$Llm,
    [switch]$NoPdf,
    [switch]$NoDiscover,
    [int]$Target = 0,
    [int]$MaxPrepare = 0,
    [int]$VerifyTop = 6
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$venvPy = Join-Path $root ".venv\Scripts\python.exe"
$py = if (Test-Path $venvPy) { $venvPy } else { "python" }

$cliArgs = @("-m", "app.cli", "run-daily", "--verify-top", "$VerifyTop")
if ($Live) { $cliArgs += "--live" }
if ($Llm) { $cliArgs += "--llm" }
if ($NoPdf) { $cliArgs += "--no-pdf" }
if ($NoDiscover) { $cliArgs += "--no-discover" }
if ($Target -gt 0) { $cliArgs += @("--target", "$Target") }
if ($MaxPrepare -gt 0) { $cliArgs += @("--max-prepare", "$MaxPrepare") }

$dataDir = if ($env:JOB_AGENT_DATA_DIR) { $env:JOB_AGENT_DATA_DIR } else { Join-Path $env:LOCALAPPDATA "job-agent" }
$logDir = Join-Path $dataDir "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ("daily-" + (Get-Date -Format "yyyy-MM-dd") + ".console.log")

Write-Host "Job Agent daily run - dry run: $(-not $Live)" -ForegroundColor Cyan
& $py @cliArgs 2>&1 | Tee-Object -FilePath $log -Append
$code = $LASTEXITCODE

if ($code -eq 0) {
    Write-Host "`nRun finished. Console log: $log" -ForegroundColor Green
} else {
    Write-Host "`nRun failed with exit code $code. See $log" -ForegroundColor Red
}
exit $code
