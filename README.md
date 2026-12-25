# Notchly — Dynamic Island for Linux & Windows — v3.2

Performance: [docs/PERFORMANCE.md](docs/PERFORMANCE.md) · Gallery: [docs/GALLERY.md](docs/GALLERY.md)

Lightweight Dynamic Island (Notchly) for **Linux and Windows**: timers, system
stats, battery, calendar, now-playing and toasts. On Linux these are
command-line helpers feeding a GNOME island; on Windows it is a
floating island app pinned to the top centre of the screen.

## How it works

`island-toast` writes one line, `state|message`, to `~/.jeeves-state`.
A Dynamic Island extension or watcher that reads that file shows it as
an island toast. States are `reply`, `thinking`, and `listening`.

No island extension? Set `ISLAND_NOTIFY=1` and toasts also appear as
normal desktop notifications via `notify-send`:

```bash
ISLAND_NOTIFY=1 island-toast "Hello"
```

![Dynamic Island demo](assets/demo.gif)

## Install — Windows

**Easiest:** download `DynamicIsland.exe` from the
[latest release](https://github.com/pratieeek/notchly/releases/latest)
(built by GitHub Actions with PyInstaller, no Python needed), then run it.
Right-click the island for Settings (theme/size/position/opacity),
Downloads, and opt-in update check.

```powershell
git clone https://github.com/pratieeek/notchly.git
cd notchly
powershell -ExecutionPolicy Bypass -File .\windows\install.ps1
```

Needs Python from python.org (tick "Add python.exe to PATH"), no admin
rights. Then launch **Dynamic Island** from the Start Menu: click to
expand for stats, drag to move, right-click for timer/now-playing.
Details in [windows/README.md](windows/README.md).

## Install — Linux

```bash
git clone https://github.com/pratieeek/notchly.git
cd notchly
./install.sh
```

This copies `bin/island-*` to `~/.local/bin/` and the optional
screenshot watcher service to `~/.config/systemd/user/`, then enables
it. Nothing needs root. Make sure `~/.local/bin` is on your `PATH`.

Uninstall:

```bash
./uninstall.sh
```

## Usage

```bash
island-timer 25 Focus        # start a 25-minute timer
island-timer pomodoro        # 25-minute Pomodoro
island-timer status          # time left
island-timer stop            # cancel
island-stats                 # CPU · RAM · Wi-Fi · battery toast
island-calendar              # next Evolution calendar event
island-charge                # charging / battery toast
island-jeeves thinking "Working on it"
island-toast "Hello"         # any custom toast
island-nowplaying            # song + progress bar + lyrics line if exposed
island-downloads             # newest download / speed if growing
island-buds                  # connected buds battery (never reconnects)
ISLAND_WEATHER_CITY=London island-weather
island-github                # repo stars + notifications via gh
island-charge --animate      # charging animation toast
island-help                  # list commands
island-call "Name"           # incoming-call toast
island-message "App: hi"     # message toast
island-update                # opt-in update check (never auto-installs)
island-settings              # settings GUI / config
island-store list            # bundled plugin/theme store (offline)
island-store install-theme ocean
island-perf                  # load/RAM/battery toast
island-battery-saver on      # pause watcher to save battery
island-glass 66               # glassiness 0-100: 0 solid, 100 full glass
island-glass solid|light|medium|full
island-glass status
island-shortcuts install     # Super+I stats, Super+T timer, Super+M music
island-shortcuts list|status|uninstall
island-gesture swipe-left    # next track (swipe-right/up/down too)
island-gesture scroll-up     # volume; scroll-down brightness for brightness
island-widget                # show current widget inside the island
island-widget cycle          # next widget (weather/calendar/music/stats/battery)
island-widget show battery   # jump to a widget; also: prev, list
```

Gestures + shortcuts on Linux and Windows: [docs/SHORTCUTS.md](docs/SHORTCUTS.md).
Widgets inside the island: [docs/WIDGETS.md](docs/WIDGETS.md) — weather,
calendar, music, stats and battery, cycled with `island-widget cycle`
(Windows: right-click → Widgets, double-click, or `Win+Alt+W`).
Windows hotkeys are `Win+Alt+I/T/M` (stats/timer/music) plus mouse-wheel
volume on the island itself.

Screenshots saved to `~/Pictures/Screenshots` toast automatically
while the `island-screenshot` user service is running:

```bash
systemctl --user status island-screenshot
```

## Requirements

- Linux with `bash` and `python3`
- Optional: `upower` (battery), `nmcli` (Wi-Fi), `paplay` (timer sound),
  Evolution calendar data for `island-calendar`, `notify-send` for the
  notification fallback
- A Dynamic Island extension/watcher reading `~/.jeeves-state` for the
  island display itself

## Security

- No telemetry, no credentials handled, no root. Only `island-weather`
  (wttr.in) and `island-github` (via your `gh` login) use the network,
  and only when you run them.
- Scripts only read local system info (CPU/RAM/Wi-Fi/battery/calendar)
  and write the toast state file.
- The screenshot watcher only looks at file names in
  `~/Pictures/Screenshots` and `~/Pictures`; it never opens images.
- Timer labels are passed via environment variables, never evaluated
  as shell code.

See [SECURITY.md](SECURITY.md) to report a vulnerability.

## Licence

MIT — see [LICENSE](LICENSE).

## Settings

`~/.dynamic-island.json`: theme `dark|light|violet|ocean`, size
`small|medium|large`, position `top-center|top-left|top-right|bottom-center`,
opacity `0.5–1.0`. Windows: right-click → Settings, or
`DynamicIsland.exe --settings`. CLI: `--call NAME`, `--message TEXT`,
`--downloads`, `--check-update`.

## Changelog

### v3.2
- **Refinement + bug-fix release**: helpers now find `island-toast` next to
  themselves, so they work from the repo checkout as well as installed
  (previously they silently failed if `~/.local/bin/island-toast` was missing).
- Timer, stats, charge and downloads now also print their message, so
  terminal users see the result, not just the island toast.
- Timer/water background toasts fixed to use the resolved toast path.
- README changelog cleaned up (duplicates removed, versions in order);
  `island-help` formatting fixed. No new features, no branding changes.

### v3.1
- **Widgets inside the island**: weather, calendar, music, stats and
  battery widgets. Linux: `island-widget show [NAME]|cycle|prev|list`;
  the current widget is remembered in `~/.dynamic-island.json`.
- Windows widget view: expanded island shows the current widget,
  right-click → Widgets submenu, double-click or `Win+Alt+W` cycles,
  CLI `--widget [NAME|cycle|prev|list]`.
- Weather stays opt-in (`ISLAND_WEATHER_CITY`); Windows calendar reads
  an optional `.ics` via `ISLAND_CALENDAR_ICS`. Docs: [docs/WIDGETS.md](docs/WIDGETS.md).

### v3.0
- **Gestures + shortcuts**: `island-shortcuts install|list|status|uninstall`
  adds GNOME bindings `Super+I` stats, `Super+T` Pomodoro, `Super+M` music,
  plus Ctrl+Super volume/track/brightness keys, preserving existing shortcuts.
- `island-gesture`: swipe-left/right/up/down (track/stats/play-pause),
  scroll-up/down for volume or brightness, mute — with honest toasts when
  `wpctl`/`pactl`/`brightnessctl` are missing.
- Windows: global `Win+Alt+I/T/M` hotkeys (stats/timer/music, best-effort
  registration), Win+Alt arrows for volume/tracks, mouse-wheel volume,
  middle-click play/pause, double-click stats, `--shortcuts` / `--gesture` CLI.
- Docs: [docs/SHORTCUTS.md](docs/SHORTCUTS.md).

### v2.9
- **You decide the glassiness**: `island-glass 0-100` or presets
  `solid|light|medium|full`, applies GNOME island CSS opacity/gradient/
  border live and saves to `~/.dynamic-island.json`.
- Settings GUI glassiness slider (0 solid – 100 full glass) on Windows,
  shared config with Linux.

### v2.8
- Native GNOME reader extension (watches `~/.jeeves-state`, fallback renderer).
- Offline plugin/theme store (`island-store`), bundled files installed to `~/.local/share/notchly`.
- `island-perf`, `island-battery-saver`, one-click `./install.sh --no-service` option.
- Phone/lyrics/call/message helpers unchanged and tested; performance/battery notes updated.

### v2.7
- Demo polish, installer/README polish, plugin/theme gallery, performance notes.

### v2.6
- `island-lyrics`, `island-album`, `island-wizard` (iPhone sync setup),
  `island-accessibility` (language/reduce-motion/large-text/high-contrast).
- macOS installer (`macos/install.sh`), GNOME extension scaffold
  (`gnome-extension/`), signed-update notes in SECURITY.md.

### v2.5
- `island-music` MPRIS controls (play/pause/toggle/next/prev/status).
- `island-iphone-server`: token-protected local endpoint + iPhone
  Shortcut guide ([docs/IPHONE-SHORTCUT.md](docs/IPHONE-SHORTCUT.md)).
- Morph-animation CSS for the GNOME island (`island-gnome-css`),
  fork notes in [docs/GNOME.md](docs/GNOME.md).
- Theme/plugin gallery ([docs/GALLERY.md](docs/GALLERY.md), `themes/`).
- Tests + CI workflow.

### v2.4
- AI assistant (`island-ai`, bring your own `ISLAND_AI_CMD`), manual phone
  sync, news/sports/stock/crypto ticker (no API key, opt-in),
  focus/screen-time, water reminders, clipboard, QR share, file drop,
  and plugins (see [docs/PLUGINS.md](docs/PLUGINS.md)).

### v2.3
- Windows `DynamicIsland.exe` via PyInstaller + GitHub Actions, settings
  GUI (themes/size/position/opacity), opt-in update check, demo GIF.

### v2.2
- **Windows support**: floating island app (`windows/dynamic_island.py`,
  stdlib-only Python/Tk) with toasts, timer/Pomodoro, CPU/RAM/battery
  stats and optional now-playing via `winsdk`.
- `windows/install.ps1` / `windows/uninstall.ps1` (no admin, optional
  `-Startup`), Start Menu shortcut.
- Same toast format on both platforms (`~/.jeeves-state`).

### v2.1
- `island-nowplaying`: MPRIS song, progress bar, lyrics line when the
  player exposes lyrics metadata.
- `island-downloads`: newest download, with speed while it grows.
- `island-buds`: connected Bluetooth buds/headset battery, read-only.
- `island-weather`: optional city weather toast.
- `island-github`: optional stars/notifications toast via `gh`.
- `island-calendar` now shows a countdown; `island-charge --animate`
  plays a short charging animation toast.

### v2.0
- Timer/Pomodoro, stats, calendar, charge, screenshot watcher, toasts.

> Note: GitHub Pages is intentionally disabled for this repo; there is no project website.
