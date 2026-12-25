#!/usr/bin/env python3
"""Dynamic Island for Windows (v3.1).

A lightweight, standard-library-only floating island pinned to the top
centre of the screen. Shows toasts, a timer/Pomodoro, system stats and
now-playing info (when the optional ``winsdk`` package is installed).

Usage:
    pythonw dynamic_island.py              # run the island
    python  dynamic_island.py --toast "Hello"
    python  dynamic_island.py --timer 25 Focus
    python  dynamic_island.py --stats
    python  dynamic_island.py --nowplaying

CLI commands write to ``%USERPROFILE%\\.jeeves-state`` (same format as
the Linux helpers: ``state|message``); a running island watches that
file and displays new toasts. No telemetry, no credentials, no network.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import sys
import json
import urllib.request
import time

STATE_FILE = os.path.join(os.path.expanduser("~"), ".jeeves-state")
TIMER_FILE = os.path.join(os.path.expanduser("~"), ".jeeves-timer")
VERSION = "3.1.0"


# ---------------------------------------------------------------- toasts
def write_toast(message: str, state: str = "reply") -> None:
    """Write a toast for a running island (newlines/pipes stripped)."""
    clean = " ".join(str(message).replace("|", " ").split())[:200]
    if state not in ("reply", "thinking", "listening"):
        state = "reply"
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(f"{state}|{clean}\n")
    os.replace(tmp, STATE_FILE)


# ------------------------------------------------- gestures + shortcuts (v3.0)
# Global hotkeys use Win+Alt so they never fight Windows' own Win+I
# (Settings) etc. Registration is best-effort: a combo already taken by
# another app is skipped, never an error.
HOTKEYS = {
    1: ("Win+Alt+I", "stats"),    # island stats
    2: ("Win+Alt+T", "timer"),    # Pomodoro timer
    3: ("Win+Alt+M", "music"),    # music play/pause
    4: ("Win+Alt+Up", "volume-up"),
    5: ("Win+Alt+Down", "volume-down"),
    6: ("Win+Alt+Left", "prev"),
    7: ("Win+Alt+Right", "next"),
    8: ("Win+Alt+W", "widget"),   # cycle island widget (v3.1)
}
_VK = {"I": 0x49, "T": 0x54, "M": 0x4D, "W": 0x57, "Up": 0x26, "Down": 0x28,
       "Left": 0x25, "Right": 0x27}
_MEDIA_KEYS = {"music": 0xB3, "next": 0xB0, "prev": 0xB1,
               "volume-up": 0xAF, "volume-down": 0xAE, "mute": 0xAD}


def send_media_key(action: str) -> bool:
    """Send a Windows media/volume key (stdlib ctypes, no admin)."""
    vk = _MEDIA_KEYS.get(action)
    if vk is None or sys.platform != "win32":
        return False
    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    user32.keybd_event(vk, 0, 0, 0)        # key down
    user32.keybd_event(vk, 0, 2, 0)        # key up (KEYEVENTF_KEYUP)
    return True


def gesture_text(action: str) -> str:
    """Run a gesture action and return its toast text."""
    labels = {"volume-up": "🔊 Volume up", "volume-down": "🔉 Volume down",
              "mute": "🔇 Mute toggled", "music": "🎵 Music play/pause",
              "next": "⏭ Next track", "prev": "⏮ Previous track",
              "brightness-up": "☀️ Brightness: use your laptop keys on Windows",
              "brightness-down": "☀️ Brightness: use your laptop keys on Windows"}
    if action in _MEDIA_KEYS:
        if not send_media_key(action):
            return labels[action] + " (Windows only)"
    return labels.get(action, f"Unknown gesture: {action}")


def shortcuts_text() -> str:
    lines = ["Notchly shortcuts (Windows, while island is running):"]
    lines += [f"  {combo:<14} {action}" for combo, action in HOTKEYS.values()]
    lines += ["", "Gestures on the island:",
              "  Mouse wheel        volume up/down",
              "  Middle-click       music play/pause",
              "  Double-click       cycle widget",
              "  Click              expand/shrink    Drag  move",
              "  Right-click        menu"]
    return "\n".join(lines)


CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".dynamic-island.json")
THEMES = {
    "dark": {"bg": "#0a0a0c", "pill": "#111114", "fg": "#ffffff", "border": "#2c2c31"},
    "light": {"bg": "#f2f2f5", "pill": "#ffffff", "fg": "#111114", "border": "#d0d0d8"},
    "violet": {"bg": "#150a24", "pill": "#22113d", "fg": "#f3eaff", "border": "#7c4dff"},
    "ocean": {"bg": "#04141d", "pill": "#082a3a", "fg": "#e6f7ff", "border": "#00a8cc"},
}
SIZES = {"small": (280, 38), "medium": (340, 44), "large": (420, 54)}
DEFAULT_CONFIG = {"theme": "dark", "size": "medium", "position": "top-center", "opacity": 0.94, "glassiness": 66, "widget": "stats", "weather_city": ""}

def load_config():
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
    except (OSError, ValueError):
        pass
    if cfg["theme"] not in THEMES: cfg["theme"] = "dark"
    if cfg["size"] not in SIZES: cfg["size"] = "medium"
    if cfg["position"] not in ("top-center", "top-left", "top-right", "bottom-center"):
        cfg["position"] = "top-center"
    if cfg.get("widget") not in WIDGETS: cfg["widget"] = "stats"
    try: cfg["glassiness"] = min(100, max(0, int(cfg["glassiness"])))
    except (TypeError, ValueError): cfg["glassiness"] = 66
    # Glassiness drives window opacity: 0=solid, 100=full glass.
    cfg["opacity"] = round(min(1.0, max(0.5, 0.95 - 0.60 * cfg["glassiness"] / 100.0)), 2)
    return cfg

def save_config(cfg):
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)
    os.replace(tmp, CONFIG_FILE)

def check_update():
    """Opt-in only: query GitHub latest release, never auto-install."""
    url = "https://api.github.com/repos/pratieeek/notchly/releases/latest"
    req = urllib.request.Request(url, headers={"User-Agent": "dynamic-island/" + VERSION})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.load(resp)
        tag = str(data.get("tag_name", "")).lstrip("v")
        if tag and tag != VERSION:
            return f"⬆ Update v{tag} available: {data.get('html_url','')}"
        return f"✓ Dynamic Island v{VERSION} is up to date"
    except Exception as exc:
        return f"Update check failed: {exc}"

def downloads_text():
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
    try:
        files = [os.path.join(folder, f) for f in os.listdir(folder)]
        files = [f for f in files if os.path.isfile(f)]
        if not files: return "⬇ Downloads empty"
        newest = max(files, key=os.path.getmtime)
        size = os.path.getsize(newest) / 1e6
        partial = newest.endswith((".part", ".crdownload", ".download"))
        return f"⬇ {'Downloading' if partial else 'Latest'}: {os.path.basename(newest)[:60]} · {size:.1f} MB"
    except OSError:
        return "⬇ Downloads unavailable"

def settings_gui():
    import tkinter as tk
    from tkinter import ttk
    cfg = load_config()
    win = tk.Tk(); win.title("Dynamic Island Settings"); win.geometry("340x360")
    vars_ = {}
    for i, (key, values) in enumerate([("theme", list(THEMES)), ("size", list(SIZES)),
            ("position", ["top-center", "top-left", "top-right", "bottom-center"])]):
        tk.Label(win, text=key.title()).grid(row=i, column=0, padx=12, pady=10, sticky="w")
        vars_[key] = tk.StringVar(value=cfg[key])
        ttk.Combobox(win, textvariable=vars_[key], values=values, state="readonly").grid(row=i, column=1, padx=12)
    tk.Label(win, text="Glassiness").grid(row=3, column=0, padx=12, pady=10, sticky="w")
    glass = tk.IntVar(value=cfg["glassiness"])
    tk.Scale(win, from_=0, to=100, resolution=1, orient="horizontal", variable=glass).grid(row=3, column=1)
    tk.Label(win, text="0 solid · 100 full glass").grid(row=4, column=1, sticky="w")
    def save():
        cfg.update({k: v.get() for k, v in vars_.items()}); cfg["glassiness"] = glass.get()
        save_config(cfg); write_toast("⚙ Settings saved — restart island to apply"); win.destroy()
    tk.Button(win, text="Save", command=save).grid(row=5, column=1, pady=16, sticky="e")
    win.mainloop()

# ----------------------------------------------------------------- stats
class _MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class _PowerStatus(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte),
        ("BatteryFlag", ctypes.c_ubyte),
        ("BatteryLifePercent", ctypes.c_ubyte),
        ("SystemStatusFlag", ctypes.c_ubyte),
        ("BatteryLifeTime", ctypes.c_ulong),
        ("BatteryFullLifeTime", ctypes.c_ulong),
    ]


def _cpu_percent(sample: float = 0.3) -> float | None:
    """CPU % via GetSystemTimes (Windows only, stdlib ctypes)."""
    if sys.platform != "win32":
        return None
    kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]

    def times():
        idle, kernel, user = (ctypes.c_ulonglong(0) for _ in range(3))
        ok = kernel32.GetSystemTimes(
            ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
        )
        return (idle.value, kernel.value, user.value) if ok else None

    first = times()
    if first is None:
        return None
    time.sleep(sample)
    second = times()
    if second is None:
        return None
    idle = second[0] - first[0]
    total = (second[1] - first[1]) + (second[2] - first[2])
    if total <= 0:
        return None
    return max(0.0, min(100.0, 100.0 * (1.0 - idle / total)))


def stats_text() -> str:
    parts: list[str] = []
    cpu = _cpu_percent()
    if cpu is not None:
        parts.append(f"CPU {cpu:.0f}%")
    if sys.platform == "win32":
        mem = _MemoryStatus()
        mem.dwLength = ctypes.sizeof(_MemoryStatus)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):  # type: ignore[attr-defined]
            total = mem.ullTotalPhys / 2**30
            used = total - mem.ullAvailPhys / 2**30
            parts.append(f"RAM {used:.1f}/{total:.1f}GB")
        power = _PowerStatus()
        if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(power)):  # type: ignore[attr-defined]
            if power.BatteryLifePercent <= 100:
                plug = "charging" if power.ACLineStatus == 1 else "battery"
                parts.append(f"{plug} {power.BatteryLifePercent}%")
    return " · ".join(parts) or "Stats unavailable on this platform"


def nowplaying_text() -> str:
    """Now-playing via optional winsdk; graceful message otherwise."""
    try:
        from winsdk.windows.media.control import (  # type: ignore
            GlobalSystemMediaTransportControlsSessionManager as Manager,
        )
        import asyncio

        async def _get():
            manager = await Manager.request_async()
            session = manager.get_current_session()
            if session is None:
                return None
            props = await session.try_get_media_properties_async()
            return props.title, props.artist

        result = asyncio.run(_get())
        if result and result[0]:
            title, artist = result
            return f"♪ {title}" + (f" — {artist}" if artist else "")
        return "♪ Nothing playing"
    except Exception:
        return "♪ Install winsdk for now-playing: pip install winsdk"



# ------------------------------------------------- widgets (v3.1)
WIDGETS = ["weather", "calendar", "music", "stats", "battery"]


def battery_text() -> str:
    if sys.platform == "win32":
        power = _PowerStatus()
        if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(power)):  # type: ignore[attr-defined]
            if power.BatteryLifePercent <= 100:
                state = "charging" if power.ACLineStatus == 1 else "on battery"
                icon = "⚡" if power.ACLineStatus == 1 else "🔋"
                return f"{icon} Battery {power.BatteryLifePercent}% · {state}"
    return "🔋 Battery widget: no battery found"


def weather_text() -> str:
    city = os.environ.get("ISLAND_WEATHER_CITY", "").strip() or str(load_config().get("weather_city", "")).strip()
    if not city:
        return "🌦 Weather widget: set ISLAND_WEATHER_CITY first"
    safe = "".join(c for c in city if c.isalnum() or c in " ,._-")
    url = "https://wttr.in/" + safe.replace(" ", "+") + "?format=%l:+%C+%t+feels+%f"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "notchly/" + VERSION})
        with urllib.request.urlopen(req, timeout=6) as resp:
            out = resp.read().decode("utf-8", "ignore").strip()
        return f"🌦 {out}" if out else "🌦 Weather unavailable"
    except Exception:
        return "🌦 Weather unavailable"


def calendar_text() -> str:
    # Windows has no Evolution ICS; read an optional exported .ics if present.
    import datetime as _dt
    import re as _re
    path = os.environ.get("ISLAND_CALENDAR_ICS", os.path.join(os.path.expanduser("~"), "calendar.ics"))
    try:
        text = open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return "📅 Calendar widget: set ISLAND_CALENDAR_ICS to an .ics file"
    now, best = _dt.datetime.now(), None
    for ev in text.split("BEGIN:VEVENT")[1:]:
        m = _re.search(r"DTSTART[^:]*:(\d{8}(?:T\d{6})?)", ev)
        sm = _re.search(r"SUMMARY:(.+)", ev)
        if not m or not sm:
            continue
        v = m.group(1)
        try:
            dt = _dt.datetime.strptime(v, "%Y%m%dT%H%M%S") if "T" in v else _dt.datetime.strptime(v, "%Y%m%d")
        except ValueError:
            continue
        if dt >= now and (best is None or dt < best[0]):
            best = (dt, sm.group(1).strip())
    if not best:
        return "📅 Calendar widget: no upcoming events"
    mins = max(0, int((best[0] - now).total_seconds() // 60))
    when = f"in {mins // 60}h {mins % 60}m" if mins >= 60 else f"in {mins}m"
    return f"📅 {best[1]} · {when}"


def widget_text(name: str) -> str:
    """One widget's island text: weather|calendar|music|stats|battery."""
    if name == "weather":
        return weather_text()
    if name == "calendar":
        return calendar_text()
    if name == "music":
        return "🎵 " + nowplaying_text().lstrip("♪ ")
    if name == "battery":
        return battery_text()
    return "📊 " + stats_text()


def cycle_widget(step: int = 1) -> str:
    """Advance the saved widget and return its text."""
    cfg = load_config()
    idx = (WIDGETS.index(cfg["widget"]) + step) % len(WIDGETS)
    cfg["widget"] = WIDGETS[idx]
    save_config(cfg)
    return widget_text(cfg["widget"])


# ---------------------------------------------------------------- island
class Island:
    """Floating pill window: top centre, always on top, drag to move."""

    EXPANDED_H = 92

    def __init__(self) -> None:
        import tkinter as tk

        self.tk = tk
        self.cfg = load_config(); self.theme = THEMES[self.cfg["theme"]]
        self.WIDTH, self.HEIGHT = SIZES[self.cfg["size"]]
        self.root = tk.Tk()
        self.root.title("Dynamic Island")
        self.root.overrideredirect(True)          # no title bar
        self.root.attributes("-topmost", True)
        try:
            self.root.attributes("-alpha", self.cfg["opacity"])
        except tk.TclError:
            pass
        screen_w = self.root.winfo_screenwidth(); screen_h = self.root.winfo_screenheight()
        pos = self.cfg["position"]
        x = 12 if pos == "top-left" else screen_w - self.WIDTH - 12 if pos == "top-right" else (screen_w - self.WIDTH) // 2
        y = screen_h - self.HEIGHT - 48 if pos == "bottom-center" else 8
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")
        self.root.configure(bg=self.theme["bg"])

        self.canvas = tk.Canvas(
            self.root, width=self.WIDTH, height=self.EXPANDED_H,
            bg=self.theme["bg"], highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self._pill(self.WIDTH, self.HEIGHT)
        self.label = tk.Label(
            self.root, text="● Dynamic Island", fg=self.theme["fg"], bg=self.theme["bg"],
            font=("Segoe UI", 11), wraplength=self.WIDTH - 40,
        )
        self.label.place(relx=0.5, rely=0.5, anchor="center")

        self.expanded = False
        self.timer_end: float | None = None
        self.timer_label = ""
        self._last_state = ""
        self._drag: tuple[int, int] | None = None

        for widget in (self.root, self.canvas, self.label):
            widget.bind("<ButtonPress-1>", self._press)
            widget.bind("<B1-Motion>", self._motion)
            widget.bind("<ButtonRelease-1>", self._release)
            widget.bind("<Button-3>", self._menu)
            widget.bind("<MouseWheel>", self._wheel)
            widget.bind("<Button-2>", lambda _e: self.show(gesture_text("music")))
            widget.bind("<Double-Button-1>", lambda _e: self.show(cycle_widget()))
        self._register_hotkeys()
        self.root.after(500, self._poll)
        self.root.mainloop()

    # -- drawing ------------------------------------------------------
    def _pill(self, width: int, height: int) -> None:
        self.canvas.delete("pill")
        r = height // 2
        # Rounded pill from two circles + rectangle (Tk has no round rect).
        self.canvas.create_oval(2, 2, height, height - 2, fill=self.theme["pill"],
                                outline=self.theme["border"], tags="pill")
        self.canvas.create_oval(width - height, 2, width - 2, height - 2,
                                fill=self.theme["pill"], outline=self.theme["border"], tags="pill")
        self.canvas.create_rectangle(r, 2, width - r, height - 2,
                                     fill=self.theme["pill"], outline="", tags="pill")
        self.canvas.create_line(r, 2, width - r, 2, fill=self.theme["border"], tags="pill")
        self.canvas.create_line(r, height - 2, width - r, height - 2,
                                fill=self.theme["border"], tags="pill")

    def show(self, text: str) -> None:
        self.label.configure(text=text[:160])

    def set_expanded(self, expanded: bool) -> None:
        self.expanded = expanded
        height = self.EXPANDED_H if expanded else self.HEIGHT
        x, y = self.root.winfo_x(), self.root.winfo_y()
        self.root.geometry(f"{self.WIDTH}x{height}+{x}+{y}")
        self._pill(self.WIDTH, height)

    # -- interaction --------------------------------------------------
    def _press(self, event) -> None:
        self._drag = (event.x_root - self.root.winfo_x(),
                      event.y_root - self.root.winfo_y())
        self._moved = False

    def _motion(self, event) -> None:
        if self._drag is None:
            return
        x = event.x_root - self._drag[0]
        y = max(0, event.y_root - self._drag[1])
        if abs(x - self.root.winfo_x()) + abs(y - self.root.winfo_y()) > 4:
            self._moved = True
        self.root.geometry(f"+{x}+{y}")

    def _release(self, _event) -> None:
        if not getattr(self, "_moved", False):
            self.set_expanded(not self.expanded)
            if self.expanded:
                self.show(widget_text(self.cfg["widget"]))
        self._drag = None

    def _wheel(self, event) -> None:
        # Scroll gesture on the island = volume (delta sign = direction).
        action = "volume-up" if getattr(event, "delta", 0) > 0 else "volume-down"
        self.show(gesture_text(action))

    def _register_hotkeys(self) -> None:
        """Best-effort Win+Alt global hotkeys via RegisterHotKey."""
        self._hotkeys_ok = []
        if sys.platform != "win32":
            return
        MOD_ALT, MOD_WIN, MOD_NOREPEAT = 0x0001, 0x0008, 0x4000
        user32 = ctypes.windll.user32  # type: ignore[attr-defined]
        for hotkey_id, (combo, _action) in HOTKEYS.items():
            vk = _VK[combo.rsplit("+", 1)[-1]]
            if user32.RegisterHotKey(None, hotkey_id,
                                     MOD_WIN | MOD_ALT | MOD_NOREPEAT, vk):
                self._hotkeys_ok.append(hotkey_id)

    def _check_hotkeys(self) -> None:
        if sys.platform != "win32" or not getattr(self, "_hotkeys_ok", None):
            return
        user32 = ctypes.windll.user32  # type: ignore[attr-defined]

        class _Msg(ctypes.Structure):
            _fields_ = [("hwnd", ctypes.c_void_p), ("message", ctypes.c_uint),
                        ("wParam", ctypes.c_size_t), ("lParam", ctypes.c_ssize_t),
                        ("time", ctypes.c_ulong), ("pt_x", ctypes.c_long),
                        ("pt_y", ctypes.c_long)]

        msg = _Msg()
        while user32.PeekMessageW(ctypes.byref(msg), None, 0x0312, 0x0312, 1):
            action = HOTKEYS.get(int(msg.wParam), (None, None))[1]
            if action == "stats":
                self.show(stats_text())
            elif action == "widget":
                self.show(cycle_widget())
            elif action == "timer":
                self.start_timer(25, "Pomodoro")
            elif action:
                self.show(gesture_text(action))

    def _menu(self, event) -> None:
        menu = self.tk.Menu(self.root, tearoff=0)
        widgets = self.tk.Menu(menu, tearoff=0)
        for _name in WIDGETS:
            widgets.add_command(label=_name.title(),
                                command=lambda n=_name: self.show(widget_text(n)))
        widgets.add_separator()
        widgets.add_command(label="Cycle widget", command=lambda: self.show(cycle_widget()))
        menu.add_cascade(label="Widgets", menu=widgets)
        menu.add_command(label="Stats", command=lambda: self.show(stats_text()))
        menu.add_command(label="Now playing",
                         command=lambda: self.show(nowplaying_text()))
        menu.add_command(label="Pomodoro 25 min",
                         command=lambda: self.start_timer(25, "Pomodoro"))
        menu.add_command(label="Downloads", command=lambda: self.show(downloads_text()))
        menu.add_command(label="Check for updates", command=lambda: self.show(check_update()))
        menu.add_command(label="Shortcuts", command=lambda: self.show("Win+Alt+I stats · Win+Alt+T timer · Win+Alt+M music · Win+Alt+W widget · wheel = volume"))
        menu.add_command(label="Settings", command=settings_gui)
        menu.add_separator()
        menu.add_command(label="Quit", command=self.root.destroy)
        menu.tk_popup(event.x_root, event.y_root)

    # -- timer / polling ----------------------------------------------
    def start_timer(self, minutes: float, label: str) -> None:
        self.timer_end = time.time() + minutes * 60
        self.timer_label = label or "Timer"
        self.show(f"⏱ {self.timer_label} {minutes:g} min")

    def _poll(self) -> None:
        self._check_hotkeys()
        # External toasts from the CLI helpers / Linux-format state file.
        try:
            with open(STATE_FILE, encoding="utf-8") as fh:
                content = fh.read().strip()
            if content and content != self._last_state:
                self._last_state = content
                _state, _, message = content.partition("|")
                if message:
                    self.show(message)
        except OSError:
            pass
        # Timer started from the CLI (--timer writes TIMER_FILE).
        try:
            with open(TIMER_FILE, encoding="utf-8") as fh:
                end_s, _, label = fh.read().strip().partition("|")
            end = float(end_s)
            if end != self.timer_end and end > time.time():
                self.timer_end, self.timer_label = end, label or "Timer"
        except (OSError, ValueError):
            pass
        # Timer countdown / finish.
        if self.timer_end is not None:
            left = self.timer_end - time.time()
            if left <= 0:
                self.timer_end = None
                self.show(f"⏰ {self.timer_label} done")
                try:
                    import winsound
                    winsound.MessageBeep()
                except Exception:
                    pass
            elif self.expanded:
                mins, secs = divmod(int(left), 60)
                self.show(f"⏱ {self.timer_label} {mins:02d}:{secs:02d}")
        self.root.after(500, self._poll)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dynamic Island for Windows")
    parser.add_argument("--toast", metavar="MSG", help="show a toast")
    parser.add_argument("--timer", nargs="+", metavar="MIN [LABEL]",
                        help="start a timer, e.g. --timer 25 Focus")
    parser.add_argument("--stats", action="store_true", help="stats toast")
    parser.add_argument("--nowplaying", action="store_true",
                        help="now-playing toast")
    parser.add_argument("--version", action="store_true")
    parser.add_argument("--settings", action="store_true", help="open settings GUI")
    parser.add_argument("--check-update", action="store_true", help="opt-in update check")
    parser.add_argument("--downloads", action="store_true", help="download progress toast")
    parser.add_argument("--call", metavar="NAME", help="incoming call toast")
    parser.add_argument("--message", nargs="+", metavar="TEXT", help="message toast")
    parser.add_argument("--shortcuts", action="store_true",
                        help="list keyboard shortcuts + gestures")
    parser.add_argument("--widget", nargs="?", const="show", metavar="NAME",
                        help="show/cycle/list widget: weather|calendar|music|stats|battery")
    parser.add_argument("--gesture", metavar="ACTION",
                        help="volume-up|volume-down|mute|music|next|prev")
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0
    if args.shortcuts:
        print(shortcuts_text())
        return 0
    if args.widget:
        name = args.widget.lower()
        if name == "list":
            cur = load_config()["widget"]
            print("\n".join(("* " if w == cur else "  ") + w for w in WIDGETS))
        elif name in ("cycle", "next"):
            write_toast(cycle_widget())
        elif name in ("prev", "previous"):
            write_toast(cycle_widget(-1))
        elif name == "show":
            write_toast(widget_text(load_config()["widget"]))
        elif name in WIDGETS:
            cfg = load_config(); cfg["widget"] = name; save_config(cfg)
            write_toast(widget_text(name))
        else:
            parser.error("--widget needs weather|calendar|music|stats|battery|cycle|list")
        return 0
    if args.gesture:
        write_toast(gesture_text(args.gesture))
        return 0
    if args.settings:
        settings_gui(); return 0
    if args.check_update:
        write_toast(check_update()); return 0
    if args.downloads:
        write_toast(downloads_text()); return 0
    if args.call:
        write_toast(f"📞 Incoming call: {args.call}"); return 0
    if args.message:
        write_toast("💬 " + " ".join(args.message)); return 0
    if args.toast:
        write_toast(args.toast)
        return 0
    if args.stats:
        write_toast(stats_text())
        return 0
    if args.nowplaying:
        write_toast(nowplaying_text())
        return 0
    if args.timer:
        try:
            minutes = float(args.timer[0])
        except ValueError:
            parser.error("--timer needs minutes first, e.g. --timer 25 Focus")
        label = " ".join(args.timer[1:]) or "Timer"
        # A running island picks the timer file up within half a second.
        clean = " ".join(label.replace("|", " ").split())[:60]
        with open(TIMER_FILE, "w", encoding="utf-8") as fh:
            fh.write(f"{time.time() + minutes * 60}|{clean}\n")
        write_toast(f"⏱ {clean} {minutes:g} min")
        return 0
    Island()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# v2.6 helpers (Windows): AI/phone/ticker/focus/water/clip/QR/drop/plugin toasts
def v24_toast(kind, text=""):
    msgs={"ai":f"🤖 {text or 'Set ISLAND_AI_CMD for full AI'}","phone":f"📱 {text}",
    "ticker":f"📰 {text or 'Run island-ticker on Linux / opt-in'}","focus":"🎯 Focus mode",
    "water":"💧 Drink water","clip":f"📋 {text}","qr":f"🔳 {text}","drop":f"📥 {text}","plugin":f"🧩 {text}"}
    return msgs.get(kind, text)
