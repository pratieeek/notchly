# Dynamic Island for Linux — v2 helpers

Lightweight command-line helpers that feed live toasts into a GNOME
Dynamic Island setup: timers, system stats, battery, calendar, and
screenshot alerts. No daemon of their own except one tiny optional
screenshot watcher; everything else is a short shell/Python script.

## How it works

`island-toast` writes one line, `state|message`, to `~/.jeeves-state`.
A Dynamic Island extension or watcher that reads that file shows it as
an island toast. States are `reply`, `thinking`, and `listening`.

No island extension? Set `ISLAND_NOTIFY=1` and toasts also appear as
normal desktop notifications via `notify-send`:

```bash
ISLAND_NOTIFY=1 island-toast "Hello"
```

## Install

```bash
git clone https://github.com/pratieeek/dynamic-island-linux.git
cd dynamic-island-linux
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
island-help                  # list commands
```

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

- No network access, no telemetry, no credentials, no root.
- Scripts only read local system info (CPU/RAM/Wi-Fi/battery/calendar)
  and write the toast state file.
- The screenshot watcher only looks at file names in
  `~/Pictures/Screenshots` and `~/Pictures`; it never opens images.
- Timer labels are passed via environment variables, never evaluated
  as shell code.

See [SECURITY.md](SECURITY.md) to report a vulnerability.

## Licence

MIT — see [LICENSE](LICENSE).
