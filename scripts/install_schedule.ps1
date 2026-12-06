# Register (or remove) the daily Windows Task Scheduler job.
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 08:30
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Remove
#
# Runs as the current user, only while you are logged on. No admin rights
# and no stored password are required. "Start when available" catches up
# after the PC wakes from sleep.

param(
    [string]$Time = "07:00",
    [string]$TaskName = "JobAgentDaily",
    [switch]$Remove
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    schtasks /Delete /TN $TaskName /F 2>$null | Out-Null
    Write-Host "Removed scheduled task '$TaskName' (if it existed)." -ForegroundColor Green
    exit 0
}

$runner = Join-Path $root "scripts\run_daily.ps1"
if (-not (Test-Path $runner)) { throw "Missing $runner" }

$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$runner`""
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null

Write-Host "Scheduled '$TaskName' daily at $Time." -ForegroundColor Green
Write-Host "It runs in dry-run mode by default: no live submissions."
Write-Host "Check it: Get-ScheduledTask -TaskName $TaskName | Get-ScheduledTaskInfo"
