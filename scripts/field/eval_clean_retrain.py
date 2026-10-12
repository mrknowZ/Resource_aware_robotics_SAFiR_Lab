#!/usr/bin/env python3
"""Evaluate Addendum J (clean / steady labels). REAL data; light (numpy).
Also used for the battery-energy (paper Mp) runs: --out-dir results/20261012_battery_mp_training --metrics E_batt_J E_batt_drive_J.

J1 within s3 (5 folds, 40 m blocks) and J2 cross-day (s3 → s1 + s2), DINOv2 / DINOv3 / ResNet18, Mz and Mω.
Predictions: results/20261011_clean_label_retrain/<J>_<model>_<metric>/fold_*/<model>_s*_ev/predictions.json (seeds
averaged per patch). Baselines are computed from each fold's TRAINING samples only: constant = training mean;
surface oracle = training mean of the patch's surface (falls back to the constant for transition / unseen surfaces).
Cluster bootstrap over 10 m stretches (site_id), 5000; PASS = 95 % CI of the RMSE difference entirely < 0.
Also: the same numbers from the NON-clean runs (Addendum I, J2 only) for comparison.
Writes results/20261011_clean_label_retrain/{RESULTS.md, results.json}.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261011_clean_label_retrain'
D = ROOT / 'datasets/20261011_prior_map_v6_steady'
MODELS = ('dinov2', 'dinov3', 'resnet18'); METRICS = ('Mz', 'Momega')
FALLBACK = {'transition', ''}


def boot(y, P, cl, base, nb=5000, seed=0):
    rng = np.random.default_rng(seed); uc = np.unique(cl); mem = {c: np.flatnonzero(cl == c) for c in uc}
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2)); out = {}
    for k, p in P.items():
        if k == base:
            continue
        d = []
        for _ in range(nb):
            ix = np.concatenate([mem[c] for c in rng.choice(uc, len(uc))]); d.append(rm(p, ix) - rm(P[base], ix))
        al = np.arange(len(y)); ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
        out[k] = dict(point=float(rm(p, al) - rm(P[base], al)), ci=ci, verdict='PASS' if ci[1] < 0 else ('FAIL' if ci[0] > 0 else 'INCONCLUSIVE'))
    return out


def spear(a, b):
    r = lambda v: np.argsort(np.argsort(v)); return float(np.corrcoef(r(a), r(b))[0, 1]) if np.ptp(a) > 0 and np.ptp(b) > 0 else float('nan')


def main():
    global O, METRICS
    overwrite = consume_overwrite_flag()
    ap = argparse.ArgumentParser(); ap.add_argument('--out-dir', type=Path, default=O); ap.add_argument('--metrics', nargs='+', default=list(METRICS))
    ap.add_argument('--title', default='Clean-label retraining (Addendum J) — REAL Jackal'); a = ap.parse_args(); O, METRICS = a.out_dir, tuple(a.metrics)
    guard_outputs([O / 'RESULTS.md', O / 'results.json'], overwrite=overwrite)
    S = {s['patch_id']: s for s in json.load(open(D / 'dataset.json'))['samples']}
    folds = {'J1': json.load(open(D / 'folds_s3_blocks5.json')), 'J2': json.load(open(D / 'folds_cross_day.json'))}
    res = {}; L = [f'# {a.title}', '',
                   'Only STEADY label windows (no speed change, acceleration, turning or joystick change). Seeds averaged.',
                   'Baselines from each fold\'s training samples. Δ = RMSE(model) − RMSE(baseline); PASS = whole 95 % CI < 0.', '']
    for J, title in (('J1', 'J1 — within session 3 (5 folds, 40 m blocks)'), ('J2', 'J2 — drone map of 7 Oct → drives of 26 Sep and 4 Oct')):
        for m in METRICS:
            P = {}
            for mod in MODELS:
                acc = {}
                for f in glob.glob(str(O / f'{J}_{mod}_{m}' / 'fold_*' / f'{mod}_s*_ev' / 'predictions.json')):
                    fold = Path(f).parent.parent.name
                    for r in json.load(open(f)):
                        acc.setdefault(r['patch_id'], dict(p=[], fold=fold, y=r['target']))['p'].append(r[mod])
                if acc:
                    P[mod] = acc
            if not P:
                continue
            ids = sorted(set.intersection(*[set(v) for v in P.values()])); any_ = next(iter(P.values()))
            y = np.array([any_[i]['y'] for i in ids]); cl = np.array([S[i]['site_id'] for i in ids])
            const = np.zeros(len(ids)); orc = np.zeros(len(ids))
            for fd in folds[J]:
                te = set(fd['test']); tr = [s for s in S.values() if s[fd['field']] in fd['train']]
                ytr = np.array([s[m] for s in tr]); ttr = np.array([s['terrain'] for s in tr]); mu = ytr.mean()
                for k, i in enumerate(ids):
                    if S[i][fd['field']] in te:
                        t = S[i]['terrain']; const[k] = mu
                        orc[k] = ytr[ttr == t].mean() if t not in FALLBACK and (ttr == t).any() else mu
            PR = dict(constant=const, surface_oracle=orc, **{mod: np.array([np.mean(P[mod][i]['p']) for i in ids]) for mod in P})
            rm = {k: float(np.sqrt(np.mean((v - y) ** 2))) for k, v in PR.items()}
            vc = boot(y, PR, cl, 'constant'); vo = boot(y, {k: v for k, v in PR.items() if k != 'constant'}, cl, 'surface_oracle')
            ter = np.array([S[i]['terrain'] for i in ids])
            within = {mod: float(np.nanmean([spear(PR[mod][ter == t], y[ter == t]) for t in set(ter) if (ter == t).sum() >= 20])) for mod in P}
            res[f'{J}|{m}'] = dict(n=len(ids), rmse=rm, vs_constant=vc, vs_oracle=vo, within_surface_spearman_mean=within)
            fm = (lambda v: f'{v:.4f}') if m == 'Momega' else ((lambda v: f'{v:.1f}') if m.startswith('E_') else (lambda v: f'{v:.3f}'))
            L += [f'## {title}: {m} (n = {len(ids)})', '', '| predictor | RMSE | − constant [95 % CI] | verdict | − surface oracle [95 % CI] | verdict | ranking within a surface (Spearman) |',
                  '|---|---|---|---|---|---|---|']
            for k in PR:
                c, o = vc.get(k), vo.get(k)
                L.append(f'| {k} | {fm(rm[k])} | ' + (f"{fm(c['point'])} [{fm(c['ci'][0])}, {fm(c['ci'][1])}] | {c['verdict']}" if c else '– | –') + ' | '
                         + (f"{fm(o['point'])} [{fm(o['ci'][0])}, {fm(o['ci'][1])}] | {o['verdict']}" if o else '– | –') + f" | {within.get(k, float('nan')):.2f} |")
            L.append('')
    (O / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(O / 'results.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
