# Notchly widgets inside the island (v3.1)

Five widgets live inside the island: **weather, calendar, music, stats,
battery**. The current widget is remembered in `~/.dynamic-island.json`
(`"widget"`), shared between Linux and Windows.

## Linux

```bash
island-widget                 # show the current widget
island-widget show battery    # show a widget (weather|calendar|music|stats|battery)
island-widget cycle           # next widget, then show it
island-widget prev            # previous widget
island-widget list            # list widgets (* = current)
island-widget music           # shortcut for: island-widget show music
```

Bind `island-widget cycle` to a key or gesture to flip through widgets
without a terminal.

## Windows

- **Click** the island to expand — it shows the current widget.
- **Double-click** or **`Win+Alt+W`** — cycle to the next widget.
- **Right-click → Widgets** — pick weather/calendar/music/stats/battery.

```powershell
python dynamic_island.py --widget          # current widget
python dynamic_island.py --widget cycle    # next widget
python dynamic_island.py --widget weather  # jump to a widget
python dynamic_island.py --widget list
```

## Widget notes

- **Weather** is opt-in: set `ISLAND_WEATHER_CITY` (or `"weather_city"`
  in the config) and it fetches from wttr.in only when shown. Without a
  city it toasts a hint instead of using the network.
- **Calendar** shows the next event with a countdown. Linux reads the
  Evolution calendar; Windows reads an exported `.ics` file pointed to
  by `ISLAND_CALENDAR_ICS`.
- **Music** shows the playing track (Linux MPRIS; Windows via the
  optional `winsdk` package), or "nothing playing".
- **Stats** shows CPU · RAM · Wi-Fi · battery (Linux) / CPU · RAM ·
  battery (Windows).
- **Battery** shows percentage and charging state; no battery (desktop)
  is reported honestly.
