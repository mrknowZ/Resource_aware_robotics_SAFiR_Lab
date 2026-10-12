#!/usr/bin/env python3
"""Per-frame check of the robot's position and heading in a drone video against wheel odometry. REAL data, offline.

For every processed frame i with a detection (camera looking down):
  - neighbours j: detections within ±--win s, EXCLUDING i (leave-one-out);
  - each neighbour's robot pixel is chained into frame i with the ground homographies (robot masked), and frame i is
    rectified to a virtual nadir view (gimbal pitch, focal --focal-px, sign −1 as in cut_drone_patches.py);
  - a similarity (reflection chosen by residual) is fitted: odometry (x, y) at the neighbours' robot times → rectified
    pixels;
  - pos_err_m: odometry position at frame i's robot time mapped through the fit vs the robot DETECTED in frame i (m);
  - head_err_deg: detected bar axis (rectified) vs odometry yaw mapped through the fit, mod 180°;
  - fit_rms_m: leave-one-out fit residual of the neighbours.
Gates (flag = 1): pos_err_m > 0.15, head_err_deg > 10, fit_rms_m > 0.10, or fewer than 8 neighbours.
Output: CSV per frame + a JSON summary.

Usage: verify_robot_track.py --track NPZ --telemetry CSV --clock JSON --odom TABLE --out PREFIX [--win 2.0]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from cut_drone_patches import fit_similarity  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('track', 'telemetry', 'clock', 'odom', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--win', type=float, default=2.0); ap.add_argument('--focal-px', type=float, default=2590.0)
    ap.add_argument('--stride', type=int, default=1, help='check every n-th processed frame (1 = all)')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out + '.csv', a.out + '.json'], overwrite=a.overwrite)
    trk = np.load(a.track); tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    off = json.load(open(a.clock))['offset_s']; od = read_table(a.odom)
    fr = trk['frame']; gp = tel['gimbal_pitch_deg'][fr]
    found = trk['found'].astype(bool) & (gp <= -60)
    Hp = trk['H_to_prev']; okH = np.isfinite(Hp).all(axis=(1, 2))
    tw, th = float(trk['width']), float(trk['height']); ft = a.focal_px * tw / float(trk['full_width'])
    K = np.array([[ft, 0, tw / 2], [0, ft, th / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    t = tel['t_drone_s'][fr] + off
    ot = od['t']; oyaw = np.unwrap(od['yaw'])
    px = lambda tt: np.c_[np.interp(tt, ot, od['x']), np.interp(tt, ot, od['y'])]
    rob = np.c_[trk['cx'], trk['cy']]; ax = np.radians(trk['axis_deg'])
    n = len(fr); rows = []
    for i in range(0, n, a.stride):
        if not found[i]:
            continue
        d = np.radians(-(-90.0 - gp[i]))
        R = np.array([[1, 0, 0], [0, np.cos(d), -np.sin(d)], [0, np.sin(d), np.cos(d)]]); Rr = K @ R @ Ki
        # chain neighbours into frame i
        src, dst = [], []
        H = np.eye(3); j = i; ok = True
        while j > 0 and t[i] - t[j - 1] <= a.win:      # backwards: frame j-1 → i  =  (j → i) · (j-1 → j)
            if not okH[j]:
                break
            H = H @ np.linalg.inv(Hp[j]); j -= 1
            if found[j]:
                q = H @ np.r_[rob[j], 1]; dst.append(q[:2] / q[2]); src.append(t[j])
        H = np.eye(3); j = i
        while j + 1 < n and t[j + 1] - t[i] <= a.win:  # forwards: frame j+1 → i = (j → i) · (j+1 → j)
            if not okH[j + 1]:
                break
            H = H @ Hp[j + 1]; j += 1
            if found[j]:
                q = H @ np.r_[rob[j], 1]; dst.append(q[:2] / q[2]); src.append(t[j])
        row = dict(frame=int(fr[i]), t_robot=round(float(t[i]), 3), n_nb=len(src), gimbal=round(float(gp[i]), 1))
        if len(src) < 8:
            row.update(pos_err_m=np.nan, head_err_deg=np.nan, fit_rms_m=np.nan, flag=1); rows.append(row); continue
        P = px(np.array(src)); c0 = P.mean(0)
        dst = np.array(dst); q = np.c_[dst, np.ones(len(dst))] @ Rr.T; dstr = q[:, :2] / q[:, 2:3]
        if np.ptp(P, 0).max() < 0.3:                   # robot (nearly) stationary: position check only
            M, rms, refl = None, 0.0, False
        else:
            M, rms, refl = fit_similarity(P - c0, dstr)
        if M is None:
            row.update(pos_err_m=np.nan, head_err_deg=np.nan, fit_rms_m=np.nan, flag=0, note='stationary'); rows.append(row); continue
        s = float(np.hypot(*M[:, 0]))
        pi = Rr @ np.r_[rob[i], 1]; pi = pi[:2] / pi[2]
        pred = (px(np.array([t[i]]))[0] - c0) @ M[:, :2].T + M[:, 2]
        # heading: odometry yaw unit vector through the linear part vs detected axis (rectified), mod 180
        yaw = np.interp(t[i], ot, oyaw); u = M[:, :2] @ np.array([np.cos(yaw), np.sin(yaw)])
        e1 = Rr @ np.r_[rob[i], 1]; e2 = Rr @ np.r_[rob[i] + 10 * np.array([np.cos(ax[i]), np.sin(ax[i])]), 1]
        v = e2[:2] / e2[2] - e1[:2] / e1[2]
        dh = (np.degrees(np.arctan2(v[1], v[0]) - np.arctan2(u[1], u[0])) + 90) % 180 - 90
        row.update(pos_err_m=round(float(np.linalg.norm(pred - pi) / s), 3), head_err_deg=round(float(abs(dh)), 1),
                   fit_rms_m=round(float(rms / s), 3))
        row['flag'] = int(row['pos_err_m'] > 0.15 or row['head_err_deg'] > 10 or row['fit_rms_m'] > 0.10)
        rows.append(row)
    keys = ['frame', 't_robot', 'n_nb', 'gimbal', 'pos_err_m', 'head_err_deg', 'fit_rms_m', 'flag']
    with open(a.out + '.csv', 'w') as f:
        f.write(','.join(keys) + '\n')
        for r in rows:
            f.write(','.join(str(r.get(k, '')) for k in keys) + '\n')
    pe = np.array([r['pos_err_m'] for r in rows], float); he = np.array([r['head_err_deg'] for r in rows], float)
    summ = dict(frames_processed=int(n), frames_checked=len(rows), downward_detections=int(found.sum()),
                flagged=int(sum(r['flag'] for r in rows)),
                pos_err_m=dict(median=float(np.nanmedian(pe)), p90=float(np.nanpercentile(pe, 90)), p99=float(np.nanpercentile(pe, 99))),
                head_err_deg=dict(median=float(np.nanmedian(he)), p90=float(np.nanpercentile(he, 90)), p99=float(np.nanpercentile(he, 99))))
    json.dump(summ, open(a.out + '.json', 'w'), indent=1); print(json.dumps(summ))


if __name__ == '__main__':
    main()
