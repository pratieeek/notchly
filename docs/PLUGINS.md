# Plugins
Put executable `NAME.sh` in `~/.config/dynamic-island/plugins/`, then:
`island-plugin list` / `island-plugin run NAME`
A plugin is any script that calls `island-toast "message"`. See `plugins/example-hello.sh`.
Only run plugins you trust — they run as your user.
