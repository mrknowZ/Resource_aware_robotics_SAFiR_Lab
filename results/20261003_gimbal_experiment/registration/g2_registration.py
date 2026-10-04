#!/usr/bin/env python3
"""E5 G2: bumper-fiducial registration of the GIMBALLED drone sets (reads tiltcheck_*.json written by
scripts/drone_tilt_registration_check.py; read-only). Same definitions as
results/20261002_paper_completion/registration/aggregate_tiltcheck.py:
  * detector failure = frame error > 5 m under EVERY projection (another yellow object) -> excluded, counted;
  * 'tilt-predicted shift' = level_plane error - tilt_plane error (the shift the DRONE-BODY attitude would cause if the
    camera were body-fixed); slope of the level error on it: 1 = body-fixed camera, 0 = gimbal.
For gimballed images the script's tilt_* projections apply the drone body attitude to a camera that is already nadir
(double correction): their errors are NOT a registration result; only the level_* numbers are.
G2 holds if level_plane p95 <= 1.4 m at every location AND both slopes < 0.3.
usage: g2_registration.py   (run from the repo root; writes g2_registration.json/.md next to this file)"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
OLD = Path('results/20261002_paper_completion/registration')
V = ('level_plane', 'level_track', 'tilt_plane', 'tilt_track')
SETS = [('D', 'tiltcheck_20261003_gimbal_locD_drone_p15w2.json', 'tiltcheck_20261002_paper_locD_drone_p15w2.json', 'Location D (4 runs)'),
        ('C', 'tiltcheck_20261003_gimbal_locC_drone_p15w2.json', 'tiltcheck_20261002_paper_locC_drone_p15w2.json', 'Location C'),
        ('A', 'tiltcheck_20261003_gimbal_locA_drone_p15w2.json', 'tiltcheck_20261002_paper_locA_drone_p15w2.json', 'Location A')]


def good_frames(d):
    return [r for r in d['frames'] if r.get('detected') and min(r[v]['err_m'] for v in V) <= 5.0]


def stats(fr, v):
    e = np.array([r[v]['err_m'] for r in fr])
    return {'n': int(e.size), 'median': float(np.median(e)), 'p90': float(np.percentile(e, 90)),
            'p95': float(np.percentile(e, 95)), 'max': float(e.max())} if e.size else {'n': 0}


def slope(fr):
    eL = np.array([[r['level_plane']['along_m'], r['level_plane']['lateral_m']] for r in fr])
    eT = np.array([[r['tilt_plane']['along_m'], r['tilt_plane']['lateral_m']] for r in fr])
    sh = eL - eT
    out = {}
    for k, nm in ((0, 'along'), (1, 'lateral')):
        X = np.column_stack([sh[:, k], np.ones(len(sh))])
        b, *_ = np.linalg.lstsq(X, eL[:, k], rcond=None)
        out[nm] = {'slope': float(b[0]), 'intercept_m': float(b[1]), 'r': float(np.corrcoef(sh[:, k], eL[:, k])[0, 1]),
                   'shift_sd_m': float(sh[:, k].std())}
    return out


res, md = {}, ['# E5 G2 — bumper registration, gimballed drone (level projection) vs 2026-10-02 uncorrected', '',
               '| loc | set | n frames (det. fail, no det.) | level_plane med / p90 / p95 / max | tilt>3deg level med / p95 (n) | along slope (r) | lateral slope (r) |',
               '|---|---|---|---|---|---|---|']
for L, new, old, oldlabel in SETS:
    for tag, p in (('E5 gimbal', HERE / new), ('2026-10-02 uncorrected', OLD / old)):
        if not p.exists():
            continue
        d = json.loads(p.read_text()); fr = good_frames(d)
        det = [r for r in d['frames'] if r.get('detected')]
        nodet = sum(1 for r in d['frames'] if r.get('detected') is False)
        ps = d['summary']['patch_source_frames_per_sample']['level_plane']
        hi = [r for r in fr if r['tilt_deg'] > 3]
        e = {'n_frames': len(d['frames']), 'n_detected': len(det), 'n_not_detected': nodet,
             'n_detector_fail': len(det) - len(fr), **{v: stats(fr, v) for v in V},
             'patch_source_level_plane': ps, 'tilt_gt3_level_plane': stats(hi, 'level_plane'),
             'drone_tilt_deg': d['summary']['tilt_deg'], 'slope': slope(fr) if len(fr) > 2 else None}
        res.setdefault(L, {})[tag] = e
        s, h, sl = e['level_plane'], e['tilt_gt3_level_plane'], e['slope']
        md.append(f"| {L} | {tag} | {s['n']} ({e['n_detector_fail']}, {nodet}) | {s['median']:.2f} / {s['p90']:.2f} / {s['p95']:.2f} / {s['max']:.2f} | "
                  + (f"{h['median']:.2f} / {h['p95']:.2f} ({h['n']})" if h['n'] else '- (0)')
                  + f" | {sl['along']['slope']:.2f} ({sl['along']['r']:.2f}) | {sl['lateral']['slope']:.2f} ({sl['lateral']['r']:.2f}) |")
new = {L: v['E5 gimbal'] for L, v in res.items() if 'E5 gimbal' in v}
if len(new) == 3:
    p95_ok = {L: v['level_plane']['p95'] <= 1.4 for L, v in new.items()}
    sl_ok = {L: abs(v['slope']['along']['slope']) < 0.3 and abs(v['slope']['lateral']['slope']) < 0.3 for L, v in new.items()}
    res['G2'] = {'p95_le_1.4_m': p95_ok, 'slopes_lt_0.3': sl_ok, 'holds': all(p95_ok.values()) and all(sl_ok.values())}
    md += ['', f"**G2** p95 <= 1.4 m: {p95_ok}; |slopes| < 0.3: {sl_ok}; holds: **{res['G2']['holds']}**"]
md += ['', 'Patch-source frames (one row per sample of the level dataset), level_plane med / p95:']
for L, v in res.items():
    if L == 'G2':
        continue
    for tag, e in v.items():
        ps = e['patch_source_level_plane']
        md.append(f"- {L} {tag}: n {ps.get('n')} med {ps.get('median', float('nan')):.2f} p95 {ps.get('p95', float('nan')):.2f} max {ps.get('max', float('nan')):.2f}")
md += ['', 'Drone BODY tilt at the image time (interpolated pose log): median / p90 / max deg:']
for L, v in res.items():
    if L == 'G2':
        continue
    for tag, e in v.items():
        t = e['drone_tilt_deg']; md.append(f"- {L} {tag}: {t['median']:.2f} / {t['p90']:.2f} / {t['max']:.2f}")
md += ['', 'tilt_plane / tilt_track columns (in the JSON) are NOT meaningful for gimballed images: they apply the drone body '
       'attitude to a camera that is already nadir (double correction).']
(HERE / 'g2_registration.json').write_text(json.dumps(res, indent=1))
(HERE / 'g2_registration.md').write_text('\n'.join(md) + '\n')
print('\n'.join(md))
