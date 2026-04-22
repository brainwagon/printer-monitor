#!/usr/bin/env python3
"""Check Anycubic Kobra S1 (Rinkhals/Moonraker) printer status."""

import os
import sys
import requests

PRINTER_HOST = os.environ.get("PRINTER_HOST")
if not PRINTER_HOST:
    print("Error: PRINTER_HOST environment variable is not set", file=sys.stderr)
    sys.exit(1)

BASE_URL = f"http://{PRINTER_HOST}"
TIMEOUT = 5


def get_json(path):
    try:
        r = requests.get(BASE_URL + path, timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
    except requests.exceptions.RequestException:
        pass
    return None


def fmt_duration(secs):
    secs = int(secs)
    h, m, s = secs // 3600, (secs % 3600) // 60, secs % 60
    return f"{h}h {m}m {s}s" if h else f"{m}m {s}s"


def get_status():
    """Poll the printer and return a dict describing its state.

    Keys: kind ('offline'|'unavailable'|'error'|'idle'|'paused'|'printing'),
          tooltip (short one-liner), detail (multi-line text).
    """
    data = get_json("/printer/info")
    if data is None:
        msg = "OFFLINE — cannot reach printer"
        return {"kind": "offline", "tooltip": msg, "detail": msg}

    state = data.get("result", {}).get("state", "unknown")
    if state != "ready":
        msg = f"UNAVAILABLE — Klipper state: {state}"
        return {"kind": "unavailable", "tooltip": msg, "detail": msg}

    path = (
        "/printer/objects/query?print_stats&extruder&heater_bed"
        "&virtual_sdcard&idle_timeout"
    )
    obj = get_json(path)
    if obj is None:
        msg = "ERROR — could not read printer objects"
        return {"kind": "error", "tooltip": msg, "detail": msg}

    status = obj["result"]["status"]
    ps = status.get("print_stats", {})
    vsd = status.get("virtual_sdcard", {})
    ext = status.get("extruder", {})
    bed = status.get("heater_bed", {})

    print_state = ps.get("state", "unknown")
    filename = ps.get("filename", "")
    progress = vsd.get("progress", 0)
    print_duration = ps.get("print_duration", 0)
    total_time_est = vsd.get("total_time", 0)

    ext_t, ext_tgt = ext.get("temperature", 0), ext.get("target", 0)
    bed_t, bed_tgt = bed.get("temperature", 0), bed.get("target", 0)
    temps_line = (f"Extruder {ext_t:.0f}°C / {ext_tgt:.0f}°C  "
                  f"Bed {bed_t:.0f}°C / {bed_tgt:.0f}°C")

    if print_state in ("standby", "complete", "cancelled") or not filename:
        tip = f"IDLE — ext {ext_t:.0f}°C  bed {bed_t:.0f}°C"
        return {"kind": "idle", "tooltip": tip, "detail": tip}

    if print_state == "paused":
        tip = f"PAUSED — {filename}  {progress*100:.1f}%"
        return {"kind": "paused", "tooltip": tip,
                "detail": f"{tip}\n  {temps_line}"}

    elapsed = fmt_duration(print_duration)
    if total_time_est and total_time_est > print_duration:
        eta = f"~{fmt_duration(total_time_est - print_duration)} remaining"
    elif progress > 0:
        estimated_total = print_duration / progress
        eta = f"~{fmt_duration(estimated_total - print_duration)} remaining (est)"
    else:
        eta = "unknown time remaining"

    tip = f"PRINTING {progress*100:.1f}% — {eta}"
    detail = (f"PRINTING — {filename}\n"
              f"  Progress: {progress*100:.1f}%  elapsed {elapsed}  {eta}\n"
              f"  {temps_line}")
    return {"kind": "printing", "tooltip": tip, "detail": detail}


def main():
    s = get_status()
    print(s["detail"])
    if s["kind"] in ("offline", "error"):
        sys.exit(1)


if __name__ == "__main__":
    main()
