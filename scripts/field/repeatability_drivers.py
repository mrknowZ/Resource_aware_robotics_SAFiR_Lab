#!/usr/bin/env python3
"""Why do two passes over the same spot give different vibration (Mz)? Driving vs place vs position error. REAL data.

Pairs: two label patches of the SAME recording (one odometry frame), centres < 0.5 m apart, in different 10 m clusters
and more than 5 s apart in time (= two different passes). Driving-artefact windows (stop / accel / joystick released)
are already excluded (audit_sites_driving.load).
Per pair, from verify_label_windows.py readings: speed of each pass, speed variation (v_cv), peak acceleration, peak
turn rate, joystick command range, heading difference, time between passes, centre distance.
Questions:
  1. Does agreement (Pearson r of Mz_a vs Mz_b; median |ΔMz|) improve when BOTH passes were driven steadily?
  2. Same direction vs opposite direction?
  3. Passes close in time (odometry drift small) vs far apart?
  4. Which driving difference explains |ΔMz| (Spearman)?
Baseline: random pairs of the same surface in the same recording (what "no repeatability" looks like).
Writes results/20261011_repeatability/{RESULTS.md, results.json, pairs.csv}.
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
import audit_sites_driving as A  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261011_repeatability'


def rk(v):
    return np.argsort(np.argsort(v))


def sp(a, b):
    return float(np.corrcoef(rk(a), rk(b))[0, 1]) if len(a) > 5 and np.ptp(a) > 0 and np.ptp(b) > 0 else float('nan')


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True); allpairs = []; res = {}
    L = ['# Same spot, different vibration: is it the driving? (REAL, within-day pairs)', '',
         'Pairs = two passes (> 5 s apart, different 10 m stretches) whose patch centres are < 0.5 m apart in the SAME',
         'odometry frame. Driving artefacts (stop, sharp acceleration, joystick released) were already removed.',
         'r = agreement of the two Mz readings (1 = identical ranking, 0 = no agreement). "steady" = both passes:',
         'speed variation < 10 %, acceleration < 0.5 m/s², turning < 10 °/s, joystick range < 0.05 m/s.', '']
    for rec in A.REC:
        P = A.load(rec)
        R = {r['patch_id']: r for r in csv.DictReader(open(A.RD[rec]))}
        lab = {}
        for r in csv.DictReader(open(A.LAB[rec])):
            lab[f"{r['session']}_{r['run']}_{int(r['unit']):05d}"] = r
        P = [p for p in P if p['pid'] in R and p['pid'] in lab]
        xy = np.array([[p['x'], p['y']] for p in P]); n = len(P)
        t = np.array([(float(lab[p['pid']]['t_start']) + float(lab[p['pid']]['t_end'])) / 2 for p in P])
        yaw = np.array([float(lab[p['pid']]['yaw']) for p in P]); mz = np.array([p['Mz'] for p in P]); cl = np.array([p['cl'] for p in P])
        f = lambda k: np.array([float(R[p['pid']][k]) for p in P])
        vcv, acc, yr = f('v_cv'), f('acc_max'), f('yawrate_max_dps'); cmdr = f('cmd_max') - f('cmd_min'); v = np.array([p['v'] for p in P])
        steady = (vcv < 0.10) & (acc < 0.5) & (yr < 10) & (cmdr < 0.05)
        d = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1))
        I, J = np.nonzero(np.triu((d < 0.5) & (cl[:, None] != cl[None]) & (np.abs(t[:, None] - t[None]) > 5), 1))
        if len(I) < 10:
            L.append(f'## {rec}: only {len(I)} pairs, skipped'); continue
        dyaw = np.degrees(np.abs(np.angle(np.exp(1j * (yaw[I] - yaw[J])))))
        same = dyaw < 45; opp = dyaw > 135; gap = np.abs(t[I] - t[J]); both = steady[I] & steady[J]
        def agree(m):
            m = np.asarray(m, bool)
            if m.sum() < 8:
                return dict(n=int(m.sum()))
            return dict(n=int(m.sum()), r=round(float(np.corrcoef(mz[I][m], mz[J][m])[0, 1]), 2), med_abs_dMz=round(float(np.median(np.abs(mz[I][m] - mz[J][m]))), 3))
        rng = np.random.default_rng(0); sur = np.array([p['surface'] for p in P])
        a, b = rng.integers(0, n, 20000), rng.integers(0, n, 20000); k = (sur[a] == sur[b]) & (cl[a] != cl[b])
        base = dict(r=round(float(np.corrcoef(mz[a][k], mz[b][k])[0, 1]), 2), med_abs_dMz=round(float(np.median(np.abs(mz[a][k] - mz[b][k]))), 3))
        sub = {'all pairs': agree(np.ones(len(I))), 'both steady': agree(both), 'not both steady': agree(~both),
               'same direction': agree(same), 'opposite direction': agree(opp),
               'same direction + both steady': agree(same & both),
               'within 2 min (little odometry drift)': agree(gap < 120), 'more than 5 min apart': agree(gap > 300),
               'same dir + steady + within 2 min': agree(same & both & (gap < 120)),
               'centres < 0.2 m apart': agree(d[I, J] < 0.2)}
        dM = np.abs(mz[I] - mz[J])
        drivers = {'speed difference': sp(np.abs(v[I] - v[J]), dM), 'speed variation (max of pair)': sp(np.maximum(vcv[I], vcv[J]), dM),
                   'acceleration (max)': sp(np.maximum(acc[I], acc[J]), dM), 'turn rate (max)': sp(np.maximum(yr[I], yr[J]), dM),
                   'joystick range (max)': sp(np.maximum(cmdr[I], cmdr[J]), dM), 'heading difference': sp(dyaw, dM),
                   'time between passes': sp(gap, dM), 'centre distance': sp(d[I, J], dM)}
        res[rec] = dict(pairs=int(len(I)), steady_share=round(float(steady.mean()), 2), random_same_surface=base, subsets=sub,
                        spearman_abs_dMz_vs=drivers)
        L += [f'## {rec} — {len(I)} pairs; {steady.mean():.0%} of its patches were driven steadily', '',
              f"Random patches of the same surface (no repeatability at all): r = {base['r']}, median |ΔMz| = {base['med_abs_dMz']}", '',
              '| pairs | n | r (agreement) | median abs ΔMz |', '|---|---|---|---|']
        L += [f"| {k} | {v_['n']} | {v_.get('r', '–')} | {v_.get('med_abs_dMz', '–')} |" for k, v_ in sub.items()]
        L += ['', 'Which difference between the two passes goes with a bigger |ΔMz|? (Spearman; 0 = none, 1 = strong)', '',
              '| factor | Spearman |', '|---|---|'] + [f'| {k} | {v_:.2f} |' for k, v_ in drivers.items()] + ['']
        for i, j in zip(I, J):
            allpairs.append(dict(rec=rec, a=P[i]['pid'], b=P[j]['pid'], Mz_a=mz[i], Mz_b=mz[j], dist_m=round(float(d[i, j]), 3), gap_s=round(float(abs(t[i] - t[j])), 1),
                                 dyaw_deg=round(float(np.degrees(abs(np.angle(np.exp(1j * (yaw[i] - yaw[j])))))), 1), steady_a=int(steady[i]), steady_b=int(steady[j])))
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(OUT / 'results.json', 'w'), indent=1)
    with open(OUT / 'pairs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(allpairs[0])); w.writeheader(); w.writerows(allpairs)
    print('\n'.join(L))


if __name__ == '__main__':
    main()
