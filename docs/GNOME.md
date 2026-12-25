# Native GNOME extension — fork notes (v2.5)

The island display on GNOME is the upstream extension
[linux_dynamic_island](https://github.com/basskibo/linux_dynamic_island)
(`dynamic-island@bjagetic`, v3.6 on the test laptop, ACTIVE). This repo
does **not** fork or redistribute it; v2.5 improves the experience around it:

- `island-gnome-css apply` appends morph-animation CSS
  (`gnome-extension/morph.css`, 280ms spring-like easing) to the extension
  stylesheet, with a one-command restore. Relogin may be needed.
- Helpers feed it via `~/.jeeves-state` (`state|message`), so any watcher
  implementing that format works — no hard dependency.
- Music controls (`island-music`) use standard MPRIS D-Bus, the same
  players the extension displays.

Forking upstream properly (own UUID, GJS prefs, extensions.gnome.org
review) is future work; claiming a native fork now would be dishonest.
