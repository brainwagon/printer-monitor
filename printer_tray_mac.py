#!/usr/bin/env python3
"""macOS menu-bar app showing Kobra S1 printer status."""

import threading
import time

import rumps

from probe_printer import get_status

POLL_SECONDS = 10

EMOJI = {
    "printing": "🟢",
    "paused": "🟡",
    "idle": "⚪",
    "unavailable": "⚪",
    "error": "🔴",
    "offline": "🔴",
}


class PrinterApp(rumps.App):
    def __init__(self):
        super().__init__("Printer", title="⚪ Printer")
        self.menu = ["Starting…", None, "Refresh now"]
        self._stop = threading.Event()
        threading.Thread(target=self._poll, daemon=True).start()

    @rumps.clicked("Refresh now")
    def refresh(self, _):
        threading.Thread(target=self._update_once, daemon=True).start()

    def _poll(self):
        while not self._stop.is_set():
            self._update_once()
            self._stop.wait(POLL_SECONDS)

    def _update_once(self):
        try:
            s = get_status()
        except Exception as e:
            s = {"kind": "error", "tooltip": f"ERROR — {e}", "detail": str(e)}

        kind = s["kind"]
        self.title = f"{EMOJI.get(kind, EMOJI['error'])} {s['tooltip'][:60]}"

        detail_lines = s["detail"].splitlines() or [s["tooltip"]]
        new_menu = [rumps.MenuItem(line) for line in detail_lines]
        for item in new_menu:
            item.set_callback(None)
        new_menu.append(None)
        new_menu.append(rumps.MenuItem("Refresh now", callback=self.refresh))

        self.menu.clear()
        for item in new_menu:
            self.menu.add(item) if item is not None else self.menu.add(rumps.separator)


def main():
    PrinterApp().run()


if __name__ == "__main__":
    main()
