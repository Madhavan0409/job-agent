# Create a desktop (or Start Menu) shortcut that starts the dashboard.
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_app_shortcut.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\install_app_shortcut.ps1 -StartMenu
#
# The shortcut runs scripts\start.ps1, which keeps the server window open so
# you can stop it with Ctrl+C.

param(
    [switch]$StartMenu,
    [int]$Port = 8077
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root "scripts\start.ps1"
$icon = Join-Path $root "app\api\static\icons\job-agent.ico"

$location = if ($StartMenu) {
    Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
} else {
    [Environment]::GetFolderPath("Desktop")
}
$linkPath = Join-Path $location "Job Agent.lnk"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($linkPath)
$shortcut.TargetPath = "powershell.exe"
$shortcut.Arguments = "-ExecutionPolicy Bypass -File `"$target`" -Port $Port -Open"
$shortcut.WorkingDirectory = $root
if (Test-Path $icon) { $shortcut.IconLocation = $icon }
$shortcut.Description = "Start the local Job Agent + Interview Coach dashboard"
$shortcut.Save()

Write-Host "Created $linkPath" -ForegroundColor Green
Write-Host "It starts the local server and opens http://127.0.0.1:$Port/" -ForegroundColor DarkGray
