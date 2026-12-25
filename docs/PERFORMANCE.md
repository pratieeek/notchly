# Performance

Notchly is designed for old laptops.

- Linux helpers are short-lived shell/Python commands; they exit after writing one toast line.
- The only optional background service is the screenshot watcher (3-second poll of one folder, negligible CPU/RAM).
- No telemetry, no network calls except opt-in update/weather/GitHub helpers you run yourself.
- Windows app is a single stdlib Python/Tk process; the .exe needs no Python install.
- Themes/plugins are plain JSON/shell files — no build step.

Tip: disable the screenshot watcher if you never use it:
`systemctl --user disable --now island-screenshot.service`
