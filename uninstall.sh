#!/bin/bash
# Remove Dynamic Island v2 helpers installed by install.sh.
set -eu

if command -v systemctl >/dev/null 2>&1; then
  systemctl --user disable --now island-screenshot.service || true
fi
rm -f "$HOME/.config/systemd/user/island-screenshot.service"
rm -f "$HOME"/.local/bin/island-*
if command -v systemctl >/dev/null 2>&1; then
  systemctl --user daemon-reload || true
fi
echo "Uninstalled."
