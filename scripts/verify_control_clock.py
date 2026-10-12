#!/usr/bin/env python3
"""Check that Husky1/control.txt shares the clock of Husky1/pose_world_frame.txt (offline, read-only).

  verify_control_clock.py CAPTURE_DIR [CAPTURE_DIR ...] [--out JSON]

control.txt rows carry the vehicle position (n, e) read in the same control tick as their t
(scripts/drive_straight_capture.py: t = getCarState().timestamp - t0_ns; n, e from simGetVehiclePose).
The pose log has t from getCarState().timestamp - t0_ns too. If both clocks agree, the pose log
interpolated at a control row's t reproduces that row's (n, e) to within the distance driven between
the two RPC reads (a few ms). A clock offset d would show as an along-track error ~ speed * d. This
script reports, per capture, the residual at lag 0 and the lag (grid -0.5..+0.5 s, 1 ms) that
minimises the median residual. Rows while the Husky is (almost) still are excluded (no information).
Pass: |best lag| <= 0.03 s and median residual at lag 0 <= 0.03 m.
Interpreter: any python3 with numpy.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
from pathlib import Path

import numpy as np


def check(cap):
    cap = Path(cap)
    ctl = np.loadtxt(cap / 'Husky1/control.txt', comments='#', ndmin=2)
    pose = np.loadtxt(cap / 'Husky1/pose_world_frame.txt', ndmin=2)
    t, n, e, spd = ctl[:, 0], ctl[:, 1], ctl[:, 2], ctl[:, 8]
    inside = (t >= pose[0, 0] + 0.5) & (t <= pose[-1, 0] - 0.5) & (np.abs(spd) > 0.3)
    if inside.sum() < 20:
        return {'capture': str(cap), 'status': 'too few moving rows inside the pose log', 'n': int(inside.sum())}
    t, n, e = t[inside], n[inside], e[inside]

    def resid(lag):
        pn = np.interp(t + lag, pose[:, 0], pose[:, 1]); pe = np.interp(t + lag, pose[:, 0], pose[:, 2])
        return np.hypot(pn - n, pe - e)

    lags = np.arange(-0.5, 0.5005, 0.001)
    med = np.array([np.median(resid(x)) for x in lags])
    best = float(lags[int(np.argmin(med))])
    r0 = resid(0.0)
    out = {'capture': str(cap), 'n_rows': int(inside.sum()), 'median_resid_lag0_m': float(np.median(r0)),
           'p95_resid_lag0_m': float(np.percentile(r0, 95)), 'best_lag_s': best,
           'median_resid_best_m': float(med.min()), 'control_dt_median_s': float(np.median(np.diff(ctl[:, 0]))),
           'pose_dt_median_s': float(np.median(np.diff(pose[:, 0]))),
           'control_t_range': [float(ctl[0, 0]), float(ctl[-1, 0])], 'pose_t_range': [float(pose[0, 0]), float(pose[-1, 0])]}
    out['pass'] = abs(best) <= 0.03 and out['median_resid_lag0_m'] <= 0.03
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('captures', nargs='+')
    ap.add_argument('--out', type=Path)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out] if a.out else [], overwrite=a.overwrite)
    res = [check(c) for c in a.captures]
    for r in res:
        print(json.dumps(r))
    if a.out:
        a.out.write_text(json.dumps(res, indent=1))
    raise SystemExit(0 if all(r.get('pass') for r in res) else 1)


if __name__ == '__main__':
    main()
