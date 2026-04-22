#!/usr/bin/env python3
"""Windows 11 system-tray icon showing Kobra S1 printer status."""

import threading
import time

from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem

from probe_printer import get_status

POLL_SECONDS = 10

COLORS = {
    "printing": (60, 180, 75),
    "paused": (255, 200, 0),
    "idle": (150, 150, 150),
    "unavailable": (150, 150, 150),
    "error": (230, 25, 75),
    "offline": (230, 25, 75),
}


def make_icon(rgb):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((6, 6, 58, 58), fill=rgb, outline=(0, 0, 0, 255), width=3)
    return img


def poller(icon: Icon):
    while True:
        try:
            s = get_status()
        except Exception as e:
            s = {"kind": "error", "tooltip": f"ERROR — {e}", "detail": str(e)}

        icon.icon = make_icon(COLORS.get(s["kind"], COLORS["error"]))
        icon.title = s["tooltip"][:127]
        detail_lines = s["detail"].splitlines() or [s["tooltip"]]
        icon.menu = Menu(
            *[MenuItem(line, None, enabled=False) for line in detail_lines],
            Menu.SEPARATOR,
            MenuItem("Refresh now", lambda _i, _it: None),
            MenuItem("Quit", lambda _i, _it: icon.stop()),
        )
        time.sleep(POLL_SECONDS)


def main():
    icon = Icon("printer", make_icon(COLORS["idle"]), "Printer: starting…")
    threading.Thread(target=poller, args=(icon,), daemon=True).start()
    icon.run()


if __name__ == "__main__":
    main()
