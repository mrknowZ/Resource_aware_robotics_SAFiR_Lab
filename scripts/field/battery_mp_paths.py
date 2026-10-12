#!/usr/bin/env python3
"""Path-level check of the battery-energy (paper Mp) models. REAL data; light (numpy).

For each driven path in results/20261012_battery_energy/paths.csv that has test patches, the MEASURED battery energy per
metre (whole path, battery V*I) is compared with the PREDICTED one = mean of the patch predictions on that path / 1.5 m
(models: seeds averaged; constant = training mean; surface oracle = training mean of the patch's surface).
Targets: E_batt_J (paper Mp, total) -> J/m total; E_batt_drive_J (idle removed) -> J/m driving.
J1 = within session 3 (5 block folds); J2 = drone map of 7 Oct -> drives of 26 Sep and 4 Oct.
Patches are the STEADY ones (dataset v6_steady), so a path is represented by its steady stretches only.
Writes results/20261012_battery_mp_training/PATHS_PREDICTED.md and paths_predicted.json.
"""
import csv
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261012_battery_mp_training'
D = ROOT / 'datasets/20261011_prior_map_v6_steady'; PATHS = ROOT / 'results/20261012_battery_energy/paths.csv'
LAB = {'s1': 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv', 's2': 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv',
       's3r1': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
       's3r2': 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
MODELS = ('dinov2', 'dinov3', 'resnet18'); TGT = {'E_batt_J': 'J_per_m', 'E_batt_drive_J': 'drive_J_per_m'}


def main():
    S = {s['patch_id']: s for s in json.load(open(D / 'dataset.json'))['samples']}
    tmid = {}
    for rec, p in LAB.items():
        for r in csv.DictReader(open(ROOT / p)):
            tmid[f"{r['session']}_{r['run']}_{int(r['unit']):05d}"] = (float(r['t_start']) + float(r['t_end'])) / 2
    paths = list(csv.DictReader(open(PATHS)))
    folds = {'J1': json.load(open(D / 'folds_s3_blocks5.json')), 'J2': json.load(open(D / 'folds_cross_day.json'))}
    res, L = {}, ['# Battery energy (paper Mp) predicted for whole paths — REAL Jackal', '',
                  'Measured = battery V·I over the whole path / length. Predicted = mean patch prediction on the path / 1.5 m.',
                  'Error = predicted − measured (J/m). Only paths with ≥ 10 steady test patches.', '']
    for J in ('J1', 'J2'):
        for tg, col in TGT.items():
            pred = {}
            for mod in MODELS:
                acc = {}
                for f in glob.glob(str(O / f'{J}_{mod}_{tg}' / 'fold_*' / f'{mod}_s*_ev' / 'predictions.json')):
                    for r in json.load(open(f)):
                        acc.setdefault(r['patch_id'], []).append(r[mod])
                if acc:
                    pred[mod] = {k: float(np.mean(v)) for k, v in acc.items()}
            if not pred:
                continue
            base_c, base_o = {}, {}
            for fd in folds[J]:
                tr = [s for s in S.values() if s[fd['field']] in fd['train']]; ytr = np.array([s[tg] for s in tr]); ttr = np.array([s['terrain'] for s in tr])
                for i, s in S.items():
                    if s[fd['field']] in set(fd['test']):
                        base_c[i] = float(ytr.mean())
                        base_o[i] = float(ytr[ttr == s['terrain']].mean()) if s['terrain'] not in ('transition', '') and (ttr == s['terrain']).any() else float(ytr.mean())
            P = dict(constant=base_c, surface_oracle=base_o, **pred)
            rows = []
            for p in paths:
                a, b = float(p['t_start']), float(p['t_start']) + float(p['duration_s'])
                ids = [i for i in P['constant'] if S[i]['recording'] == p['recording'] and i in tmid and a <= tmid[i] <= b and all(i in P[k] for k in P)]
                if len(ids) < 10:
                    continue
                row = dict(path=p['path'], n=len(ids), measured=float(p[col]), surface=p['main_surface'])
                for k in P:
                    row[k] = float(np.mean([P[k][i] for i in ids]) / 1.5)
                rows.append(row)
            if not rows:
                continue
            err = {k: [r[k] - r['measured'] for r in rows] for k in P}
            res[f'{J}|{tg}'] = dict(paths=rows, rmse={k: float(np.sqrt(np.mean(np.square(v)))) for k, v in err.items()},
                                    mape={k: float(np.mean([abs(r[k] - r['measured']) / r['measured'] for r in rows]) * 100) for k in P})
            title = {'J1': 'within session 3', 'J2': '7 Oct drone map → 26 Sep and 4 Oct drives'}[J]
            L += [f'## {J} ({title}) — {tg} → {col}', '', '| path | surface | steady patches | measured J/m | ' + ' | '.join(P) + ' |', '|---|---|---|---|' + '---|' * len(P)]
            for r in rows:
                L.append(f"| {r['path']} | {r['surface']} | {r['n']} | {r['measured']:.0f} | " + ' | '.join(f"{r[k]:.0f}" for k in P) + ' |')
            R = res[f'{J}|{tg}']
            L += ['| **RMSE (J/m)** | | | | ' + ' | '.join(f"**{R['rmse'][k]:.1f}**" for k in P) + ' |',
                  '| **mean abs. error %** | | | | ' + ' | '.join(f"{R['mape'][k]:.1f} %" for k in P) + ' |', '']
    json.dump(res, open(O / 'paths_predicted.json', 'w'), indent=1); (O / 'PATHS_PREDICTED.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
