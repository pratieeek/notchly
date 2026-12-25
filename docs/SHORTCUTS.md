# Notchly gestures + shortcuts (v3.0)

## Linux (GNOME)

Install the keyboard shortcuts (user level, no root, your existing
custom shortcuts are preserved):

```bash
island-shortcuts install    # add the bindings below
island-shortcuts list       # show them
island-shortcuts status     # check what is installed
island-shortcuts uninstall  # remove only the Notchly bindings
```

| Shortcut | Action |
|---|---|
| `Super+I` | Island stats (CPU · RAM · Wi-Fi · battery) |
| `Super+T` | Pomodoro timer, 25 minutes |
| `Super+M` | Music play/pause |
| `Ctrl+Super+Up` / `Ctrl+Super+Down` | Volume up / down |
| `Ctrl+Super+Left` / `Ctrl+Super+Right` | Previous / next track |
| `Ctrl+Super+B` / `Ctrl+Super+Shift+B` | Brightness up / down |

On non-GNOME desktops, add the same commands manually in your
desktop's keyboard settings (`island-shortcuts list` prints them).

### Gestures (Linux)

```bash
island-gesture swipe-left     # next track
island-gesture swipe-right    # previous track
island-gesture swipe-up       # stats toast
island-gesture swipe-down     # play/pause
island-gesture scroll-up              # volume up
island-gesture scroll-down brightness # brightness down
island-gesture volume-up|volume-down|mute
island-gesture brightness-up|brightness-down
```

Volume uses `wpctl` or `pactl`; brightness uses `brightnessctl`.
If a tool is missing the island toasts that honestly instead of
failing silently. Bind the gesture commands to touchpad gestures
with your desktop's gesture tool if you like.

## Windows

While the island app is running, global hotkeys are registered
(best-effort — a combo another app already owns is skipped).
`Win+Alt` is used so nothing fights Windows' own `Win+I` (Settings):

| Hotkey | Action |
|---|---|
| `Win+Alt+I` | Island stats |
| `Win+Alt+T` | Pomodoro timer, 25 minutes |
| `Win+Alt+M` | Music play/pause |
| `Win+Alt+Up` / `Win+Alt+Down` | Volume up / down |
| `Win+Alt+Left` / `Win+Alt+Right` | Previous / next track |

Gestures on the island itself:

- **Mouse wheel** over the island — volume up/down
- **Middle-click** — music play/pause
- **Double-click** — stats
- **Click** — expand/shrink, **drag** — move, **right-click** — menu

From a terminal:

```powershell
python dynamic_island.py --shortcuts
python dynamic_island.py --gesture volume-up
```
