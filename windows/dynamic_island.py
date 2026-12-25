#!/usr/bin/env python3
"""Dynamic Island for Windows (v2.2).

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
import threading
import time

STATE_FILE = os.path.join(os.path.expanduser("~"), ".jeeves-state")
TIMER_FILE = os.path.join(os.path.expanduser("~"), ".jeeves-timer")
VERSION = "2.2.0"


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


# ---------------------------------------------------------------- island
class Island:
    """Floating pill window: top centre, always on top, drag to move."""

    WIDTH, HEIGHT = 340, 44
    EXPANDED_H = 92

    def __init__(self) -> None:
        import tkinter as tk

        self.tk = tk
        self.root = tk.Tk()
        self.root.title("Dynamic Island")
        self.root.overrideredirect(True)          # no title bar
        self.root.attributes("-topmost", True)
        try:
            self.root.attributes("-alpha", 0.94)
        except tk.TclError:
            pass
        screen_w = self.root.winfo_screenwidth()
        x = (screen_w - self.WIDTH) // 2
        self.root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+8")
        self.root.configure(bg="#0a0a0c")

        self.canvas = tk.Canvas(
            self.root, width=self.WIDTH, height=self.EXPANDED_H,
            bg="#0a0a0c", highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self._pill(self.WIDTH, self.HEIGHT)
        self.label = tk.Label(
            self.root, text="● Dynamic Island", fg="#ffffff", bg="#0a0a0c",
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
        self.root.after(500, self._poll)
        self.root.mainloop()

    # -- drawing ------------------------------------------------------
    def _pill(self, width: int, height: int) -> None:
        self.canvas.delete("pill")
        r = height // 2
        # Rounded pill from two circles + rectangle (Tk has no round rect).
        self.canvas.create_oval(2, 2, height, height - 2, fill="#111114",
                                outline="#2c2c31", tags="pill")
        self.canvas.create_oval(width - height, 2, width - 2, height - 2,
                                fill="#111114", outline="#2c2c31", tags="pill")
        self.canvas.create_rectangle(r, 2, width - r, height - 2,
                                     fill="#111114", outline="", tags="pill")
        self.canvas.create_line(r, 2, width - r, 2, fill="#2c2c31", tags="pill")
        self.canvas.create_line(r, height - 2, width - r, height - 2,
                                fill="#2c2c31", tags="pill")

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
                self.show(stats_text())
        self._drag = None

    def _menu(self, event) -> None:
        menu = self.tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Stats", command=lambda: self.show(stats_text()))
        menu.add_command(label="Now playing",
                         command=lambda: self.show(nowplaying_text()))
        menu.add_command(label="Pomodoro 25 min",
                         command=lambda: self.start_timer(25, "Pomodoro"))
        menu.add_separator()
        menu.add_command(label="Quit", command=self.root.destroy)
        menu.tk_popup(event.x_root, event.y_root)

    # -- timer / polling ----------------------------------------------
    def start_timer(self, minutes: float, label: str) -> None:
        self.timer_end = time.time() + minutes * 60
        self.timer_label = label or "Timer"
        self.show(f"⏱ {self.timer_label} {minutes:g} min")

    def _poll(self) -> None:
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
    args = parser.parse_args(argv)

    if args.version:
        print(VERSION)
        return 0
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
