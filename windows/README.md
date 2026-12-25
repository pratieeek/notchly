# Dynamic Island for Windows — v3.0

A lightweight floating island pinned to the top centre of your screen:
toasts, timer/Pomodoro, system stats and now-playing. Standard-library
Python only — no admin rights, no telemetry, no network.

## Install

1. Install Python from <https://www.python.org/downloads/>
   (tick **Add python.exe to PATH**).
2. Clone or download this repo, then in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\windows\install.ps1
# add -Startup to launch automatically at sign-in
```

3. Launch **Dynamic Island** from the Start Menu.

Uninstall: `powershell -ExecutionPolicy Bypass -File .\windows\uninstall.ps1`

## Use

- **Click** the island to expand (shows CPU · RAM · battery), click
  again to shrink. **Drag** to move it. **Right-click** for Stats,
  Now playing, Pomodoro and Quit.
- From any terminal, send it toasts (same format as the Linux helpers):

```powershell
python "$env:LOCALAPPDATA\DynamicIsland\dynamic_island.py" --toast "Hello"
python "$env:LOCALAPPDATA\DynamicIsland\dynamic_island.py" --timer 25 Focus
python "$env:LOCALAPPDATA\DynamicIsland\dynamic_island.py" --stats
python "$env:LOCALAPPDATA\DynamicIsland\dynamic_island.py" --nowplaying
```

## Shortcuts + gestures (v3.0)

While the island runs: `Win+Alt+I` stats, `Win+Alt+T` Pomodoro,
`Win+Alt+M` music play/pause, `Win+Alt+Up/Down` volume,
`Win+Alt+Left/Right` previous/next track. On the island itself:
mouse wheel = volume, middle-click = play/pause, double-click = stats.
Full list: `python dynamic_island.py --shortcuts` and
[../docs/SHORTCUTS.md](../docs/SHORTCUTS.md).

Now-playing uses the optional `winsdk` package
(`pip install winsdk`); without it the island tells you so instead of
failing. Timer finish beeps via the system sound.

## Security

No network, no credentials, no admin. It only reads CPU/RAM/battery
via Windows APIs and the toast files in your home folder
(`.jeeves-state`, `.jeeves-timer`).
