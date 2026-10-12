#!/usr/bin/env python3
"""Clock offset drone video → robot, from the robot's own turns. REAL data, offline, numpy only.

Signal: the robot's yaw rate relative to the ground.
  video: per processed frame k, the robot's bar axis in frame k is mapped into frame k-1 with the ground homography
         (H_to_prev, robot masked, so drone motion and rotation cancel); the angle change against the axis detected in
         frame k-1 (mod 180°, wrapped to ±90°) / Δt is the robot's yaw rate in image coordinates.
  robot: d(unwrapped odometry yaw)/dt (platform/odom, 50 Hz), averaged over the same frame intervals.
Image y points down, so the sign relation is not assumed: both signs are tried and the sign is reported.
Robot time = t_drone_s + offset. A coarse scan (video start = robot start −700…+700 s, 0.5 s; covers both the GPS prior and the file time) is followed by a fine scan (±3 s, 0.02 s).
Gates (written to the JSON, not hidden): correlation at the peak, peak sharpness, and the offset fitted separately on
the first/middle/last third of the video (drift).

Usage: align_drone_robot_clock.py TRACK.npz TELEMETRY.csv ODOM_TABLE(.csv.gz) OUT.json
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402


def video_yaw_rate(trk, t_frame):
    f, found = trk['frame'], trk['found'].astype(bool)
    cx, cy, ax, H = trk['cx'], trk['cy'], np.radians(trk['axis_deg']), trk['H_to_prev']
    t = t_frame[f]
    rate = np.full(len(f), np.nan)
    for k in range(1, len(f)):
        if not (found[k] and found[k - 1]) or not np.isfinite(H[k]).all():
            continue
        p = np.array([cx[k], cy[k], 1.0]); q = p + np.r_[10 * np.cos(ax[k]), 10 * np.sin(ax[k]), 0.0]
        P, Q = H[k] @ p, H[k] @ q
        P, Q = P[:2] / P[2], Q[:2] / Q[2]
        a = np.arctan2(Q[1] - P[1], Q[0] - P[0])
        d = (a - ax[k - 1] + np.pi / 2) % np.pi - np.pi / 2       # mod 180°, wrapped to ±90°
        dt = t[k] - t[k - 1]
        if 0 < dt < 0.5:
            rate[k] = d / dt
    return t, rate


def corr_at(offset, tv, rv, ot, oyaw):
    tr = tv + offset
    m = np.isfinite(rv) & (tr > ot[0] + 1) & (tr < ot[-1] - 1)
    if m.sum() < 200:
        return np.nan, 0
    k = np.flatnonzero(m)
    y0 = np.interp(tr[k - 1], ot, oyaw); y1 = np.interp(tr[k], ot, oyaw)   # same interval as the video rate
    ro = (y1 - y0) / (tr[k] - tr[k - 1])
    a, b = rv[k], ro
    if a.std() == 0 or b.std() == 0:
        return np.nan, len(k)
    return float(np.corrcoef(a, b)[0, 1]), len(k)


def scan(offsets, tv, rv, ot, oyaw):
    return np.array([corr_at(o, tv, rv, ot, oyaw)[0] for o in offsets])


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([sys.argv[4]], overwrite=overwrite)
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    trk = np.load(sys.argv[1])
    tel = np.genfromtxt(sys.argv[2], delimiter=',', names=True)
    od = read_table(sys.argv[3])
    ot = od['t']; oyaw = np.unwrap(od['yaw'])
    tv, rv = video_yaw_rate(trk, tel['t_drone_s'])
    rv = np.where(np.abs(rv) > np.radians(120), np.nan, rv)    # > 120°/s is a detection flip, not a Jackal turn
    out = dict(n_rate_samples=int(np.isfinite(rv).sum()))
    coarse = np.arange(-700 - tel["t_drone_s"][0] + ot[0], 700 - tel['t_drone_s'][0] + ot[0], 0.5)
    # offsets are absolute: robot_t = t_drone_s + offset; centre the coarse scan on "video start = robot start"
    best = None
    for sign in (1, -1):
        c = scan(coarse, tv, sign * rv, ot, oyaw)
        i = int(np.nanargmax(c))
        if best is None or c[i] > best[1]:
            best = (sign, c[i], coarse[i], c)
    sign, r0, o0, c = best
    fine = np.arange(o0 - 3, o0 + 3, 0.02)
    cf = scan(fine, tv, sign * rv, ot, oyaw); j = int(np.nanargmax(cf))
    off = float(fine[j])
    away = np.abs(coarse - o0) > 10
    out.update(sign=sign, offset_s=off, r_peak=float(cf[j]), r_second_peak_beyond_10s=float(np.nanmax(c[away])),
               video_start_robot_utc=float(tel['t_drone_s'][0] + off))
    thirds = []
    edges = np.linspace(tv[0], tv[-1], 4)
    for a, b in zip(edges[:-1], edges[1:]):
        m = (tv >= a) & (tv < b)
        cf3 = scan(fine, tv[m], sign * rv[m], ot, oyaw)
        if np.isfinite(cf3).any():
            k = int(np.nanargmax(cf3)); thirds.append(dict(offset_s=float(fine[k]), r=float(cf3[k])))
        else:
            thirds.append(dict(offset_s=None, r=None))
    out['thirds'] = thirds
    np.savez_compressed(Path(sys.argv[4]).with_suffix('.scan.npz'), coarse=coarse, corr=c, fine=fine, corr_fine=cf)
    json.dump(out, open(sys.argv[4], 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
