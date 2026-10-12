#!/usr/bin/env python3
"""Data audit, part C: where each session drove, how, and whether the label scale agrees. REAL data; read-only.

1. Site overlap: every motion patch gets the robot's GNSS position at its mid time (standalone GNSS, ~5–13 m error,
   knowledge base 2026-10-10). For each pair of sessions: share of patches within 15 m / 30 m of the other session's
   patches. A large share means the "independent site" tests reuse the training ground.
2. Driving: speed (v_wheel), pitch and turning per session on the motion patches used in the tests (driving artefacts
   excluded where readings exist).
3. Label scale: Mz and Mω per surface per session (same surface on another day should give similar values unless the
   robot, IMU or speed changed).
4. Revisits: share of patches with another patch of a DIFFERENT 10 m cluster within 1.5 m (the bootstrap treats such
   clusters as independent).
Writes results/20261011_data_audit/sites_driving.{json,md} and sites_map.png.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_stream_timing import REC, OUT  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LAB = {'s1': ROOT / 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv',
       's2': ROOT / 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv',
       's3r1': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
       's3r2': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
RD = {'s1': ROOT / 'results/20261011_independent_sites/labels/readings_s1.csv',
      's2': ROOT / 'results/20261011_independent_sites/labels/readings_s2.csv',
      's3r1': ROOT / 'results/20261009_s3_verification/readings_s3r1.csv',
      's3r2': ROOT / 'results/20261009_s3_verification/readings_s3r2.csv'}


SURF = {'s1': 'asphalt', 's2': 'grass'}      # one surface per session (Addendum H)
TERR = {s['patch_id']: s['terrain'] for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_drone_v4/dataset.json'))['samples']}


def load(rec):
    tab = REC[rec][0]; g = read_table(tab / 'sensors__gps_0__fix.csv.gz')
    ok = np.isfinite(g['latitude']) & (g['status.status'] >= 0)
    gt, la, lo = g['t'][ok], g['latitude'][ok], g['longitude'][ok]
    R = {}
    if RD[rec].exists():
        R = {r['patch_id']: r for r in csv.DictReader(open(RD[rec]))}
    rows = []
    want = 'pass' if rec.startswith('s3') else 'motion'          # s3 motion stretches are stored as kind 'pass' (R1M1, ...)
    for r in csv.DictReader(open(LAB[rec])):
        if r['kind'] != want:
            continue
        pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
        q = R.get(pid)
        if q and any(q.get(k) == '1' for k in ('flag_stop', 'flag_accel', 'flag_cmd')):
            continue
        tm = (float(r['t_start']) + float(r['t_end'])) / 2
        rows.append(dict(pid=pid, lat=np.interp(tm, gt, la), lon=np.interp(tm, gt, lo), x=float(r['x']), y=float(r['y']),
                         surface=SURF.get(rec) or TERR.get(pid, 'not in dataset'), Mz=float(r['Mz']), Mw=float(r['Momega']), v=float(r['v_wheel']),
                         pitch=float(r['pitch_mean_deg']), turn=int(r['flag_turning']),
                         cl=f"{r['run']}_{int(float(r['s0_m']) // 10)}"))
    return rows


def enu(lat, lon, lat0, lon0):
    return np.c_[(lon - lon0) * 111320 * np.cos(np.radians(lat0)), (lat - lat0) * 110540]


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT / 'sites_driving.json', OUT / 'sites_driving.md', OUT / 'sites_map.png'], overwrite=overwrite)
    D = {r: load(r) for r in REC}; allp = np.vstack([[[p['lat'], p['lon']] for p in v] for v in D.values()])
    lat0, lon0 = allp.mean(0); P = {r: enu(np.array([p['lat'] for p in v]), np.array([p['lon'] for p in v]), lat0, lon0) for r, v in D.items()}
    res = dict(overlap={}, driving={}, labels={}, revisits={})
    names = list(D)
    for a in names:
        for b in names:
            if a == b:
                continue
            d = np.min(np.hypot(*(P[a][:, None] - P[b][None]).transpose(2, 0, 1)), axis=1)
            res['overlap'][f'{a} near {b}'] = dict(within_15m=round(float((d < 15).mean()), 3), within_30m=round(float((d < 30).mean()), 3),
                                                  median_m=round(float(np.median(d)), 1))
    for r, v in D.items():
        sp = np.array([p['v'] for p in v]); pi = np.array([p['pitch'] for p in v])
        res['driving'][r] = dict(n=len(v), v_median=round(float(np.median(sp)), 3), v_p10_p90=[round(float(x), 3) for x in np.percentile(sp, [10, 90])],
                                 pitch_mean_abs_median_deg=round(float(np.median(np.abs(pi))), 2), pitch_abs_p90_deg=round(float(np.percentile(np.abs(pi), 90)), 2),
                                 turning_share=round(float(np.mean([p['turn'] for p in v])), 3))
        for s in sorted({p['surface'] for p in v}):
            q = [p for p in v if p['surface'] == s]
            if len(q) >= 10:
                res['labels'][f'{r} {s}'] = dict(n=len(q), Mz_median=round(float(np.median([p['Mz'] for p in q])), 3),
                                                 Mz_iqr=[round(float(x), 3) for x in np.percentile([p['Mz'] for p in q], [25, 75])],
                                                 Mw_median=round(float(np.median([p['Mw'] for p in q])), 4),
                                                 v_median=round(float(np.median([p['v'] for p in q])), 3))
        xy = np.array([[p['x'], p['y']] for p in v]); cl = np.array([p['cl'] for p in v])
        dd = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)); other = cl[:, None] != cl[None]
        res['revisits'][r] = dict(share_with_other_cluster_within_1p5m=round(float(((dd < 1.5) & other).any(1).mean()), 3))
    OUT.mkdir(parents=True, exist_ok=True); json.dump(res, open(OUT / 'sites_driving.json', 'w'), indent=1)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.5, 6))
    for r, c in zip(names, ['tab:blue', 'tab:orange', 'tab:green', 'tab:red']):
        ax.scatter(P[r][:, 0], P[r][:, 1], s=3, c=c, label=f'{r} ({len(D[r])})')
    ax.set_aspect('equal'); ax.set_xlabel('east (m)'); ax.set_ylabel('north (m)'); ax.legend(); ax.set_title('Motion patches, robot GNSS (±5–13 m)')
    fig.tight_layout(); fig.savefig(OUT / 'sites_map.png', dpi=110)
    L = ['# Sites, driving and label scale (part C) — REAL data', '', '## Site overlap (GNSS, standalone ±5–13 m)', '',
         '| patches of | near | within 15 m | within 30 m | median distance m |', '|---|---|---|---|---|']
    for k, v in res['overlap'].items():
        a, b = k.split(' near '); L.append(f"| {a} | {b} | {v['within_15m']:.0%} | {v['within_30m']:.0%} | {v['median_m']} |")
    L += ['', '## Driving', '', '| rec | n | speed median [p10, p90] m/s | median abs pitch ° | p90 abs pitch ° | turning share | revisit share |', '|---|---|---|---|---|---|---|']
    for r, v in res['driving'].items():
        L.append(f"| {r} | {v['n']} | {v['v_median']} {v['v_p10_p90']} | {v['pitch_mean_abs_median_deg']} | {v['pitch_abs_p90_deg']} | {v['turning_share']:.0%} | "
                 f"{res['revisits'][r]['share_with_other_cluster_within_1p5m']:.0%} |")
    L += ['', '## Label scale per surface', '', '| rec surface | n | Mz median [IQR] | Mω median | speed |', '|---|---|---|---|---|']
    for k, v in res['labels'].items():
        L.append(f"| {k} | {v['n']} | {v['Mz_median']} {v['Mz_iqr']} | {v['Mw_median']} | {v['v_median']} |")
    (OUT / 'sites_driving.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
