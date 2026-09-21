#!/usr/bin/env python3
"""Collapse repeated polls of the same IMU sample into true sensor samples.

The recorder polls getImuData in a tight thread (~17,000 calls/s) while the
simulated IMU only updates ~30 Hz, so imu.txt contains long runs of byte
identical readings separated by microseconds. That makes dt wildly irregular
(measured max|dt/median-1| = 487) and ml.aerial_features rightly refuses it:
window_labels does no implicit resampling and rejects irregular sampling.

This keeps the FIRST occurrence of each new reading and drops the repeats. It
does NOT interpolate, resample, smooth or synthesise anything -- every row that
survives is an unmodified measurement that the simulator actually produced, at
the timestamp it was first observed. Rows removed are duplicates that carry no
additional information.

Writes <capture>/Husky1/imu.txt in place after backing the original up to
imu_raw_polled.txt, and prints before/after statistics so the effect is visible.
"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture_dir")
    ap.add_argument("--vehicle", default="Husky1")
    args = ap.parse_args()

    imu_path = Path(args.capture_dir) / args.vehicle / "imu.txt"
    raw = np.loadtxt(imu_path)
    if raw.ndim != 2 or raw.shape[1] != 7:
        print(f"unexpected shape {raw.shape}")
        return 1

    vals = raw[:, 1:]
    changed = np.ones(len(raw), dtype=bool)
    changed[1:] = np.any(vals[1:] != vals[:-1], axis=1)
    kept = raw[changed]

    def stats(a, label):
        if len(a) < 3:
            print(f"{label}: too few rows")
            return
        dt = np.diff(a[:, 0])
        med = np.median(dt)
        jit = np.max(np.abs(dt / med - 1.0)) if med > 0 else float("inf")
        dur = a[-1, 0] - a[0, 0]
        print(f"{label}: rows={len(a)} dur={dur:.1f}s rate={len(a)/dur:.1f} Hz "
              f"median_dt={med*1000:.2f} ms max_jitter={jit:.3f}")

    stats(raw, "BEFORE")
    stats(kept, "AFTER ")

    backup = imu_path.with_name("imu_raw_polled.txt")
    if not backup.exists():
        shutil.copy(imu_path, backup)
    np.savetxt(imu_path, kept, fmt="%.6f")
    print(f"wrote {len(kept)} true samples -> {imu_path}")
    print(f"original polled stream preserved at {backup.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
