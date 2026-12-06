# Start the local dashboard.
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Port 8080 -Open
#
# The dashboard binds to 127.0.0.1 by default. Do not expose it to your
# network: it can read your CV and approve applications.

param(
    [int]$Port = 8077,
    [string]$HostName = "127.0.0.1",
    [switch]$Open
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$venvPy = Join-Path $root ".venv\Scripts\python.exe"
$py = if (Test-Path $venvPy) { $venvPy } else { "python" }

$url = "http://${HostName}:${Port}/"
Write-Host "Job Agent dashboard: $url" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop. Runtime data stays in %LOCALAPPDATA%\job-agent." -ForegroundColor DarkGray

if ($Open) {
    Start-Job -ScriptBlock { param($u) Start-Sleep -Seconds 2; Start-Process $u } -ArgumentList $url | Out-Null
}

& $py -m app.cli serve --host $HostName --port $Port
