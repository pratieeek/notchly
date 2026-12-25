#!/bin/bash
# Install Dynamic Island v2 helpers for the current user. No root needed.
set -eu
cd "$(dirname "$0")"

mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user" "$HOME/.local/share/notchly"
cp -r plugins themes "$HOME/.local/share/notchly/" 2>/dev/null || true
install -m 0755 bin/island-* "$HOME/.local/bin/"
install -m 0644 systemd/island-screenshot.service \
  "$HOME/.config/systemd/user/island-screenshot.service"

if [ "${1:-}" != "--no-service" ] && command -v systemctl >/dev/null 2>&1; then
  systemctl --user daemon-reload
  systemctl --user enable --now island-screenshot.service || true
fi

echo "Installed. Try: island-stats"
echo "Make sure ~/.local/bin is on your PATH."
