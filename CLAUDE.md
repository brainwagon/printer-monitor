# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Small Python utility that polls an Anycubic Kobra S1 3D printer (running Rinkhals/Moonraker firmware) over HTTP and surfaces its status as either a CLI one-shot, a Windows system-tray icon, or a macOS menu-bar app.

## Architecture

Three files, one shared core:

- `probe_printer.py` — the single source of truth. `get_status()` hits Moonraker's `/printer/info` then `/printer/objects/query?...` and returns a normalized `{kind, tooltip, detail}` dict. `kind` is one of `offline | unavailable | error | idle | paused | printing`. All UI code is expected to branch only on `kind` and display `tooltip`/`detail` verbatim — keep formatting decisions inside `probe_printer.py`.
- `printer_tray.py` — Windows tray via `pystray` + `Pillow`. Draws a colored circle per `kind`.
- `printer_tray_mac.py` — macOS menu bar via `rumps`. Uses emoji per `kind`.

Both tray apps run `get_status()` on a background daemon thread every `POLL_SECONDS` (10s) and rebuild their menu from `detail.splitlines()`. They do not share a GUI abstraction — changes that affect display semantics usually need to be made in both.

Printer host is configured via the `PRINTER_HOST` environment variable (required, no default).

## Run

```
python probe_printer.py       # one-shot status to stdout; exits 1 on offline/error
python printer_tray.py        # Windows tray
python printer_tray_mac.py    # macOS menu bar
```

Dependencies (no requirements.txt): `requests`, `pystray`, `Pillow` (Windows), `rumps` (macOS).
