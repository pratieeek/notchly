# Install Dynamic Island for Windows (v2.2). No admin rights needed.
# Usage:  powershell -ExecutionPolicy Bypass -File .\windows\install.ps1 [-Startup]
param([switch]$Startup)

$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot "dynamic_island.py"
if (-not (Test-Path $Source)) { throw "dynamic_island.py not found next to install.ps1" }

# Find Python (pythonw = no console window).
$Pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $Pythonw) {
    throw "Python not found. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then re-run."
}

$Dest = Join-Path $env:LOCALAPPDATA "DynamicIsland"
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Copy-Item $Source (Join-Path $Dest "dynamic_island.py") -Force

function New-IslandShortcut($Path) {
    $Shell = New-Object -ComObject WScript.Shell
    $Shortcut = $Shell.CreateShortcut($Path)
    $Shortcut.TargetPath = $Pythonw
    $Shortcut.Arguments = '"' + (Join-Path $Dest "dynamic_island.py") + '"'
    $Shortcut.WorkingDirectory = $Dest
    $Shortcut.Description = "Dynamic Island"
    $Shortcut.Save()
}

$StartMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
New-IslandShortcut (Join-Path $StartMenu "Dynamic Island.lnk")

if ($Startup) {
    $StartupDir = Join-Path $StartMenu "Startup"
    New-IslandShortcut (Join-Path $StartupDir "Dynamic Island.lnk")
    Write-Host "Will start automatically at sign-in."
}

Write-Host "Installed to $Dest"
Write-Host "Start it from the Start Menu (Dynamic Island), or run:"
Write-Host "  pythonw `"$Dest\dynamic_island.py`""
Write-Host "Toasts/timer/stats:  python `"$Dest\dynamic_island.py`" --toast `"Hello`""
