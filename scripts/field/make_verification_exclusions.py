#!/usr/bin/env python3
"""Turn session-3 verification outputs into the v3 exclusion and surface-override files (PROTOCOL.md Addendum B).

Exclusions ({patch_id: reason}):
  driving: …        the label window has flag_stop / flag_accel / flag_cmd (readings_*.csv, verify_label_windows.py):
                    the reading reflects the driving, not the ground
  robot_check: …    a frame inside the label window failed the per-frame robot check (track_check_*_all.csv,
                    verify_robot_track.py: position > 0.15 m, heading > 10° or fit residual > 0.10 m)
Surface overrides ({patch_id: 'transition'}): boundary patches from the visual review (visual_review.json).
Nothing is relabelled to another surface; no reading or image is changed.

Usage: make_verification_exclusions.py VERIFICATION_DIR LABELS_DIR
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import json
import sys
from pathlib import Path

import numpy as np


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([Path(sys.argv[1]) / 'exclude_patches_v3.json', Path(sys.argv[1]) / 'surface_override_v3.json'], overwrite=overwrite)
    V, Ld = Path(sys.argv[1]), Path(sys.argv[2])
    excl, counts = {}, {}
    for ses, vid in (('s3r1', '0016'), ('s3r2', '0022')):
        R = {r['patch_id']: r for r in csv.DictReader(open(V / f'readings_{ses}.csv'))}
        T = list(csv.DictReader(open(V / f'track_check_{vid}_all.csv')))
        tt = np.array([float(x['t_robot']) for x in T]); tf = np.array([int(x['flag']) for x in T])
        for r in csv.DictReader(open(Ld / f'{ses}_patch_1p5m.csv')):
            pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
            q = R[pid]; why = [k[5:] for k in ('flag_stop', 'flag_accel', 'flag_cmd') if q[k] == '1']
            if why:
                excl[pid] = 'driving: ' + '+'.join(why); continue
            m = (tt >= float(r['t_start'])) & (tt <= float(r['t_end']))
            if m.any() and tf[m].any():
                excl[pid] = f'robot_check: {int(tf[m].sum())} of {int(m.sum())} frames in the window failed'
    for v in excl.values():
        k = v.split(':')[0]; counts[k] = counts.get(k, 0) + 1
    vr = json.load(open(V / 'visual_review.json'))
    over = {pid: 'transition' for pid in vr['surface_mismatch']}
    json.dump(excl, open(V / 'exclude_patches_v3.json', 'w'), indent=0)
    json.dump(over, open(V / 'surface_override_v3.json', 'w'), indent=0)
    print(json.dumps(dict(excluded=len(excl), by_reason=counts, surface_overrides=len(over))))


if __name__ == '__main__':
    main()
