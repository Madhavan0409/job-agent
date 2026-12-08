# Register (or remove) the Windows Task Scheduler job.
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 08:30
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -EveryHours 6
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Remove
#
# Runs as the current user, only while you are logged on. No admin rights
# and no stored password are required. "Start when available" catches up
# after the PC wakes from sleep.

param(
    [string]$Time = "07:00",
    [int]$EveryHours = 0,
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
if ($EveryHours -gt 0) {
    # Repeat every N hours for the rest of the day, then the daily trigger
    # starts it again. This is a real repetition, not just documentation.
    $repetition = (New-ScheduledTaskTrigger -Once -At $Time `
        -RepetitionInterval (New-TimeSpan -Hours $EveryHours) `
        -RepetitionDuration (New-TimeSpan -Days 1)).Repetition
    $trigger.Repetition = $repetition
}
$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null

Write-Host "Scheduled '$TaskName' daily at $Time$(if ($EveryHours -gt 0) { ", repeating every $EveryHours hours" })." -ForegroundColor Green
Write-Host "It runs in dry-run mode by default: no live submissions."
Write-Host "Check it: Get-ScheduledTask -TaskName $TaskName | Get-ScheduledTaskInfo"
