# print-monitor

Monitor your Anycubic Kobra S1 3D printer from your system tray.

This repository was authored using Claude code, and is therefore dedicated to the public domain.

## Features

- **Cross-platform** — Windows system tray, macOS menu bar, or CLI
- **Real-time status** — polls every 10 seconds for printing progress, temperature, time remaining
- **No configuration** — just set PRINTER_HOST and run it
- **Minimal overhead** — background daemon with clean visual status

## Status States

- 🟢 **Printing** — shows filename, progress %, elapsed/remaining time, extruder and bed temps
- 🟡 **Paused** — shows filename and progress %
- ⚪ **Idle** — shows extruder and bed temps
- 🔴 **Error/Offline** — shows connection or printer state issues

## Usage

### Windows
```bash
python printer_tray.py
```
Runs a system tray icon (colored circle). Right-click to see status details, refresh, or quit.

### macOS
```bash
python printer_tray_mac.py
```
Runs a menu bar app with emoji status. Click to see details and refresh.

### CLI (any platform)
```bash
python probe_printer.py
```
Prints status to stdout and exits with code 0 (normal) or 1 (offline/error).

## Requirements

- Python 3.6+
- `requests`
- `pystray` + `Pillow` (Windows only)
- `rumps` (macOS only)

## Printer Firmware

This monitor requires **Rinkhals** firmware (Anycubic's variant of Moonraker) to provide the necessary API endpoints. Your stock Anycubic Kobra S1 firmware will not work.

### Installing Rinkhals

Visit the [Rinkhals project](https://github.com/Anycubic-3D/Rinkhals) for:
- Installation instructions
- Flashing guides
- Documentation

The installation process typically involves:
1. Downloading the latest Rinkhals firmware image
2. Preparing an SD card
3. Flashing via the printer's web interface or command-line tools

Once installed, the printer will expose the Moonraker API on port 80 that this monitor uses.

## Configuration

Set the `PRINTER_HOST` environment variable to your printer's IP address or hostname:

```bash
export PRINTER_HOST=192.168.1.100
```

Then run any of the monitor scripts. For example:

```bash
export PRINTER_HOST=192.168.1.100
python printer_tray.py
```

Or set it inline:

```bash
PRINTER_HOST=192.168.1.100 python printer_tray.py
```

The monitor will exit with an error if `PRINTER_HOST` is not set.

## How It Works

The printer runs Moonraker firmware (Anycubic's variant). The monitor polls:
- `/printer/info` — general status
- `/printer/objects/query` — detailed temps, print progress, filenames

All UI code reads from a single normalized status dict, making it easy to add new platforms.
