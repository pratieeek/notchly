# Uninstall Dynamic Island for Windows. Removes the app folder and shortcuts.
$ErrorActionPreference = "SilentlyContinue"
$Dest = Join-Path $env:LOCALAPPDATA "DynamicIsland"
$StartMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
Remove-Item (Join-Path $StartMenu "Dynamic Island.lnk") -Force
Remove-Item (Join-Path $StartMenu "Startup\Dynamic Island.lnk") -Force
Remove-Item $Dest -Recurse -Force
Write-Host "Dynamic Island removed. Quit a running island via its right-click menu."
