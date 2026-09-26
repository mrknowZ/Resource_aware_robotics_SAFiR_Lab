#!/usr/bin/env python3
"""Check one capture: the capture gates, IMU statistics, and (optionally)
vibration per distance segment along the drive.

What it runs (nothing re-implemented)
-------------------------------------
* Gates: ``run_route_session.check_run`` -- the same function the route sessions
  use (Husky in frame >= 90 %, drone tilt p95 <= 10 deg, drone within +-30 % of the
  commanded height in >= 90 % of frames, ground speed within 10 % of the reported
  speed, >= 33 genuine IMU updates/s, not stuck). It reads ``capture_stdout.txt``
  for the reported speeds when the capture has one.
* IMU statistics: ``ue54_parity_probe.gyro_stats``.
* Segments (``--segments`` / ``--window-m``): for each distance range along the
  track, the GENUINE IMU updates (rows where any value changed -- the Husky IMU
  repeats most 333 Hz rows, docs/knowledge_base/data_pipeline.md) are taken, the
  vertical acceleration az is resampled to 100 Hz and
  ``Mz = ln(1 + band power of az in 1-15 Hz)`` is computed with the project's
  numpy Welch (``ml.terrain_costs.labels.welch_psd`` with its DEFAULT segment
  length, min(256, n) samples, periodic Hann, 50 % overlap) -- the same PSD
  function and default as the dataset labels (``compute_mz``). Differences from
  a dataset label: this is one PSD over the whole distance segment, not per
  ~2 s label window, and gaps are interpolated (the importer drops > 50 ms gaps).
  2026-09-25: a fixed 128-sample window gave asphalt/gravel 6.6x on RA01 where the
  default gives 3.8x -- the ratio depends on this setting, so it is pinned to
  the label default. Also reported: std of az
  over the genuine updates, and std of the roll rate (gx) and pitch rate (gy).
  Distance along the track = cumulative horizontal path length of
  ``Husky1/pose_world_frame.txt`` (columns t x y z qw qx qy qz), ignoring steps
  under 1 mm (a parked Husky still jitters ~1e-6 m on UE 5.4).

Offline: reads files only. Importing run_route_session loads the AirSim client
module but opens no connection.

Output: ``check.json`` inside the capture when none exists yet. An existing
check.json is a record (often tracked in git and cited by a RESULTS.md), so it is
never overwritten by default: the new result goes to ``check_<YYYYmmdd_HHMMSS>.json``
instead. ``--overwrite`` replaces check.json (keys already in it are kept; keys
computed here replace their old values; ``segments`` only when requested).

Examples:
    check_capture.py experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture
    check_capture.py CAPTURE --segments 1:7,9:21
    check_capture.py CAPTURE --segments asphalt=1:7,gravel=9:21 --window-m 2
"""
import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO))
import run_route_session as rrs                          # noqa: E402  check_run (the gates)
from ue54_parity_probe import gyro_stats                 # noqa: E402
from ml.terrain_costs.labels import band_power, welch_psd  # noqa: E402

FS_HZ = 100.0
NPERSEG = 256   # upper bound; welch_psd uses min(256, n) -- its default rule
BAND_HZ = (1.0, 15.0)
MIN_UPDATES = 10


def _m(v, pad=0):
    """Metres as a key-safe string: 2 -> '2' (or '02' with pad=2), 2.5 -> '2p5'."""
    s = f"{v:g}".replace(".", "p")
    return s.zfill(pad) if pad else s


def parse_segments(spec):
    """'1:7,9:21' or 'asphalt=1:7,gravel=9:21' -> [(name, start_m, end_m), ...]."""
    out = []
    for item in [s.strip() for s in spec.split(",") if s.strip()]:
        name, _, rng = item.rpartition("=")
        try:
            a, b = (float(x) for x in rng.split(":"))
        except ValueError:
            raise SystemExit(f"bad segment {item!r}: use START:END in metres, e.g. 1:7 or asphalt=1:7")
        if not b > a >= 0:
            raise SystemExit(f"bad segment {item!r}: need 0 <= START < END")
        label = f"{_m(a)}_{_m(b)}m"
        out.append((f"{name}_{label}" if name else f"seg_{label}", a, b))
    return out


def track_distance(pose):
    """Cumulative horizontal path length at each pose row (steps < 1 mm ignored)."""
    step = np.hypot(*np.diff(pose[:, 1:3], axis=0).T)
    step[step < 1e-3] = 0.0
    return np.r_[0.0, np.cumsum(step)]


def segment_stats(upd, s_upd, a, b):
    k = (s_upd >= a) & (s_upd < b)
    seg = upd[k]
    res = {"start_m": a, "end_m": b, "n": int(len(seg))}
    if len(seg) < MIN_UPDATES:
        res["note"] = f"fewer than {MIN_UPDATES} IMU updates -- no statistics"
        return res
    t = seg[:, 0]
    dur = float(t[-1] - t[0])
    grid = np.arange(t[0], t[-1], 1.0 / FS_HZ)
    az = np.interp(grid, t, seg[:, 3])
    f, p = welch_psd(az, FS_HZ)          # default nperseg = min(256, n), as compute_mz
    res.update({
        "duration_s": round(dur, 2),
        "mean_speed_m_s": round(float((s_upd[k][-1] - s_upd[k][0]) / dur), 3) if dur > 0 else None,
        "acc_z_std": round(float(seg[:, 3].std()), 4),
        "roll_rate_std": round(float(seg[:, 4].std()), 4),
        "pitch_rate_std": round(float(seg[:, 5].std()), 4),
        "Mz": float(f"{math.log1p(max(band_power(f, p, *BAND_HZ), 0.0)):.4g}"),
    })
    if len(grid) < NPERSEG:
        res["note"] = f"shorter than {NPERSEG / FS_HZ:.2f} s -- Mz from a single short segment, unreliable"
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", type=Path, help="capture folder (experiments/<stamp>_<tag>_capture)")
    ap.add_argument("--segments", default=None,
                    help="distance ranges along the track in metres, comma-separated: "
                         "'1:7,9:21' or named 'asphalt=1:7,gravel=9:21'")
    ap.add_argument("--window-m", type=float, default=0.0,
                    help="also split the whole drive into consecutive windows of this length (m)")
    ap.add_argument("--no-write", action="store_true", help="print only; do not write check.json")
    ap.add_argument("--overwrite", action="store_true",
                    help="replace an existing check.json (default: write check_<stamp>.json next to it)")
    a = ap.parse_args()

    cap = a.capture.resolve()
    if not (cap / "metadata.json").exists():
        raise SystemExit(f"{cap} is not a capture folder (no metadata.json)")
    stdout_f = cap / "capture_stdout.txt"
    stdout = stdout_f.read_text() if stdout_f.exists() else ""

    try:
        res = rrs.check_run(cap, stdout)
    except Exception as exc:                 # older captures may lack metadata keys
        res = {"gate_failures": [f"check_run could not score this capture: {type(exc).__name__}: {exc}"]}
    imu_f = cap / "Husky1" / "imu.txt"
    imu = None
    if imu_f.exists() and imu_f.stat().st_size > 0:
        res.update(gyro_stats(cap))
        imu = np.loadtxt(imu_f, ndmin=2)

    segs = None
    if (a.segments or a.window_m > 0) and imu is not None:
        pose = np.loadtxt(cap / "Husky1" / "pose_world_frame.txt", ndmin=2)
        s_pose = track_distance(pose)
        changed = np.r_[True, np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)]
        upd = imu[changed]
        s_upd = np.interp(upd[:, 0], pose[:, 0], s_pose)
        ranges = parse_segments(a.segments) if a.segments else []
        if a.window_m > 0:
            w, x = a.window_m, 0.0
            while x < s_pose[-1]:
                ranges.append((f"win_{_m(x, 2)}_{_m(x + w, 2)}m", x, x + w))
                x += w
        segs = {name: segment_stats(upd, s_upd, lo, hi) for name, lo, hi in ranges}
        for name, lo, hi in ranges:
            if hi > s_pose[-1] + 0.5:
                segs[name]["note"] = (segs[name].get("note", "") + f" ends past the end of the drive "
                                      f"({s_pose[-1]:.1f} m)").strip()
        res["track_length_m"] = round(float(s_pose[-1]), 2)

    # ---------- write -------------------------------------------------------
    # written BEFORE printing, so a closed terminal or a pipe into `head` cannot lose it
    out_f = cap / "check.json"
    rec = {}
    if out_f.exists():
        if a.overwrite:
            rec = json.loads(out_f.read_text())
        else:   # 2026-09-25: a test run silently rewrote a tracked, cited check.json
            out_f = cap / f"check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    fails = res.get("gate_failures", [])
    rec.update(res)
    if segs is not None:
        rec["segments"] = segs
        rec["segments_method"] = {
            "distance": "cumulative horizontal path length of Husky1/pose_world_frame.txt, steps < 1 mm ignored",
            "imu_rows": "genuine updates only (any value changed)",
            "resample_hz": FS_HZ, "welch": "ml.terrain_costs.labels.welch_psd default: periodic Hann, nperseg = min(256, n), 50% overlap",
            "band_hz": list(BAND_HZ), "Mz": "ln(1 + band power of az)",
            "roll_rate": "gx", "pitch_rate": "gy"}
    rec["checked_by"] = "scripts/check_capture.py"
    rec["checked_at"] = datetime.now().isoformat(timespec="seconds")
    if not a.no_write:
        out_f.write_text(json.dumps(rec, indent=2) + "\n")

    # ---------- print -------------------------------------------------------
    print(f"Capture: {cap}")
    if not stdout:
        print("  NOTE: no capture_stdout.txt -- the speed gate cannot read the reported speed.")
    print("\nGates (scripts/run_route_session.py check_run)")
    if res.get("frames") is not None:
        print(f"  travel {res.get('travel_m')} m, frames {res.get('frames')}, Husky in frame "
              f"{res.get('in_frame', 0):.0%}, drone tilt p95 {res.get('tilt_p95')} deg, "
              f"drone in height band {res.get('drone_agl_in_band', 0):.0%}")
        print(f"  ground/reported speed {res.get('ground_speed')}/{res.get('reported_speed')} m/s, "
              f"IMU {res.get('imu_updates_per_s')} genuine updates/s "
              f"({res.get('imu_rows')} rows at {res.get('imu_hz')} Hz)")
    print(f"  RESULT: {'PASS' if not fails else 'FAIL -- ' + '; '.join(fails)}")
    if "accel_z_std" in res:
        print("\nIMU (whole capture, all rows)")
        print(f"  acc-z std {res['accel_z_std']} m/s^2; gyro std x/y/z "
              f"{'/'.join(str(v) for v in res['gyro_std'])} rad/s")
        if res["gyro_all_zero"]:
            print("  WARNING: the gyro is all zero -- the IMU is not live; do not use this capture.")
        if res["accel_z_std"] < 1e-6:
            print("  WARNING: vertical acceleration has no variance -- the capture is broken.")
    if segs:
        print(f"\nVibration by distance along the track (track length {res['track_length_m']} m)")
        print("  genuine IMU updates; az resampled to 100 Hz; Mz = ln(1 + 1-15 Hz band power),"
              " Welch = label default (periodic Hann, nperseg = min(256, n), 50 % overlap)")
        print(f"  {'segment':<24}{'n':>6}{'dur s':>7}{'m/s':>6}{'acc-z std':>11}{'Mz':>10}"
              f"{'roll-rate':>11}{'pitch-rate':>12}")
        for name, s in segs.items():
            if "Mz" in s:
                print(f"  {name:<24}{s['n']:>6}{s['duration_s']:>7.1f}{s['mean_speed_m_s'] or 0:>6.2f}"
                      f"{s['acc_z_std']:>11.4f}{s['Mz']:>10.5f}{s['roll_rate_std']:>11.4f}"
                      f"{s['pitch_rate_std']:>12.4f}  {s.get('note', '')}")
            else:
                print(f"  {name:<24}{s['n']:>6}  {s.get('note', '')}")
        print("  (std columns: m/s^2 for acc-z, rad/s for roll/pitch rate)")

    print(f"\nwrote {out_f}" if not a.no_write else "\n(--no-write: nothing written)")
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
