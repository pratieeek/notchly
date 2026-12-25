# iPhone Shortcut sync (v2.5)

Real iPhone battery/notifications need the phone to send them — iOS does
not expose battery to Linux/Windows automatically. A Shortcut does it:

1. On the computer: `island-iphone-server --lan --show-token`
   (prints your token once; then run `island-iphone-server --lan`).
   Find the computer's LAN IP (`hostname -I` / `ipconfig`).
2. iPhone Shortcuts → new shortcut → **Get Battery Level**.
3. Add **Get Contents of URL**: `http://<computer-LAN-IP>:8769/phone`,
   Method **POST**, Request Body **JSON**:
   `battery` = Battery Level, `name` = `iPhone`.
   Header: `X-Island-Token` = your token.
4. Run it, or automate it (e.g. when charger connects / time of day —
   iOS automation limits apply).

Security: token required, payload capped, default bind is localhost only,
`--lan` is for your own Wi-Fi. **Never port-forward this port.**
Test locally: `curl -H "X-Island-Token: TOKEN" -H "Content-Type: application/json" -d '{"battery":82,"name":"iPhone"}' http://127.0.0.1:8769/phone`
