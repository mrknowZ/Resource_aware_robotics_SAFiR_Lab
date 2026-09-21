#!/usr/bin/env python3
"""Trim a capture to its longest gap-free IMU segment, keeping all streams aligned.

The simulated IMU ticks at 333.3 Hz with dt = 3.000 ms. The recorder polls it
and very occasionally misses a single tick, which leaves one dt of 6 ms. That is
enough to fail ml.aerial_features' regular-sampling check (tolerance 0.02),
even though a single miss in ~28,000 samples is otherwise harmless -- measured
on a 105 s human drive: 1 miss total, and a 57.9 s stretch either side of it
with jitter 0.000333.

So: find the longest run of consecutive samples with NO missed tick and keep
only that window, trimming the pose and image streams to the same time span so
everything stays synchronised.

This SELECTS a contiguous subset of real measurements. It does not interpolate,
resample, smooth, or synthesise anything, and it never fills a missing sample.
Originals are preserved with a .fulltake suffix.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np


def trim_rows(path: Path, t0: float, t1: float):
    if not path.exists():
        return 0, 0
    a = np.loadtxt(path)
    if a.ndim == 1:
        a = a.reshape(1, -1)
    before = len(a)
    keep = a[(a[:, 0] >= t0) & (a[:, 0] <= t1)]
    backup = path.with_suffix(path.suffix + ".fulltake")
    if not backup.exists():
        shutil.copy(path, backup)
    np.savetxt(path, keep, fmt="%.6f")
    return before, len(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("capture_dir")
    ap.add_argument("--miss-factor", type=float, default=1.5,
                    help="dt above this multiple of the median counts as a missed tick")
    args = ap.parse_args()

    cap = Path(args.capture_dir)
    imu_path = cap / "Husky1" / "imu.txt"
    a = np.loadtxt(imu_path)
    dt = np.diff(a[:, 0])
    med = np.median(dt)
    miss = np.where(dt > args.miss_factor * med)[0]

    bounds = np.concatenate(([0], miss + 1, [len(a)]))
    seg_len = np.diff(bounds)
    b = int(seg_len.argmax())
    s, e = int(bounds[b]), int(bounds[b + 1])
    t0, t1 = float(a[s, 0]), float(a[e - 1, 0])

    seg_dt = np.diff(a[s:e, 0])
    jitter = float(np.max(np.abs(seg_dt / np.median(seg_dt) - 1.0)))
    print(f"IMU: {len(a)} rows, {len(miss)} missed ticks")
    print(f"longest clean segment: {e - s} rows, {t1 - t0:.1f}s "
          f"(t={t0:.1f}..{t1:.1f}), jitter={jitter:.6f}")

    for name in ("Husky1/imu.txt", "Husky1/pose_world_frame.txt",
                 "Drone1/pose_world_frame.txt"):
        bef, aft = trim_rows(cap / name, t0, t1)
        print(f"  {name}: {bef} -> {aft} rows")

    rgb = cap / "Drone1" / "rgb"
    dropped = kept = 0
    if rgb.is_dir():
        outside = rgb.parent / "rgb_outside_segment"
        for f in sorted(rgb.glob("*.png")):
            try:
                ts = float(f.stem)
            except ValueError:
                continue
            if t0 <= ts <= t1:
                kept += 1
            else:
                outside.mkdir(exist_ok=True)
                shutil.move(str(f), str(outside / f.name))
                dropped += 1
    print(f"  images: kept {kept}, moved {dropped} outside segment")

    meta_path = cap / "metadata.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        meta["trimmed_to_clean_segment"] = {
            "t_start_s": t0, "t_end_s": t1, "duration_s": t1 - t0,
            "imu_rows": e - s, "jitter": jitter,
            "missed_ticks_in_full_take": int(len(miss)),
            "note": "Contiguous subset of real samples; no interpolation or gap filling.",
        }
        meta_path.write_text(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
