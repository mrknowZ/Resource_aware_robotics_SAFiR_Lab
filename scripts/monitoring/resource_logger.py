#!/usr/bin/env python3
"""Log this machine's compute resources once per second to a CSV (R1 resource monitor, D-017, 2026-10-14).

Columns: t_unix, cpu_pct, ram_used_gb, gpu_util_pct, gpu_mem_mb, gpu_temp_c, gpu_power_w, cpu_tctl_c.
GPU values come from `nvidia-smi --query-gpu` (first GPU); CPU temperature is the AMD k10temp Tctl sensor. A value
that cannot be read is left empty, never filled in. Stops cleanly on SIGINT/SIGTERM. Read-only: it changes nothing
on the machine and has no ROS dependency.

Usage (system python, which has psutil):
    /usr/bin/python3 scripts/resource_logger.py --out results/<folder>/resources.csv [--period 1.0]
"""
import argparse
import csv
import signal
import subprocess
import sys
import time
from pathlib import Path

import psutil

COLUMNS = ["t_unix", "cpu_pct", "ram_used_gb", "gpu_util_pct", "gpu_mem_mb", "gpu_temp_c", "gpu_power_w",
           "cpu_tctl_c"]
NVSMI = ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,temperature.gpu,power.draw",
         "--format=csv,noheader,nounits"]


def parse_nvidia_smi(text):
    """First GPU line 'util, mem_mb, temp_c, power_w' -> dict of floats; unreadable fields -> None."""
    keys = ["gpu_util_pct", "gpu_mem_mb", "gpu_temp_c", "gpu_power_w"]
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        return dict.fromkeys(keys)
    parts = [p.strip() for p in lines[0].split(",")]
    out = {}
    for k, p in zip(keys, parts + [""] * (len(keys) - len(parts))):
        try:
            out[k] = float(p)
        except ValueError:          # '[N/A]', '[Not Supported]', ''
            out[k] = None
    return out


def read_gpu():
    try:
        r = subprocess.run(NVSMI, capture_output=True, text=True, timeout=5)
        return parse_nvidia_smi(r.stdout if r.returncode == 0 else "")
    except (OSError, subprocess.TimeoutExpired):
        return parse_nvidia_smi("")


def read_tctl():
    try:
        for s in psutil.sensors_temperatures().get("k10temp", []):
            if s.label == "Tctl":
                return s.current
    except (AttributeError, OSError):
        pass
    return None


def sample():
    row = {"t_unix": round(time.time(), 3),
           "cpu_pct": psutil.cpu_percent(interval=None),
           "ram_used_gb": round(psutil.virtual_memory().used / 1e9, 3),
           "cpu_tctl_c": read_tctl()}
    row.update(read_gpu())
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, help="CSV to write (refused if it exists)")
    ap.add_argument("--period", type=float, default=1.0, help="seconds between samples (default 1.0)")
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        sys.exit(f"refused: {out} exists (never overwrite a record)")
    out.parent.mkdir(parents=True, exist_ok=True)
    stop = {"now": False}
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.update(now=True))
    psutil.cpu_percent(interval=None)   # first call primes the counter
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        nxt = time.monotonic()
        while not stop["now"]:
            w.writerow({k: ("" if v is None else v) for k, v in sample().items()})
            f.flush()
            nxt += a.period
            while not stop["now"] and time.monotonic() < nxt:
                time.sleep(0.05)
    print(f"resource log closed: {out}")


if __name__ == "__main__":
    main()
