#!/usr/bin/env python3
"""Evaluate the prior-map cross-day test (PROTOCOL.md Addendum I). REAL data; read-only. Light (numpy).

Inputs: results/20261011_prior_map_cross_day/<model>_<metric>/fold_0_s3_to_s1s2/<model>_s<seed>_ev/predictions.json
(seeds averaged per patch). Baselines from the training split of dataset v5: constant = s3 mean; surface oracle =
s3 mean of the test patch's surface (asphalt for s1, grass for s2).
Statistics: cluster bootstrap over 10 m stretches (site_id), 5000 resamples; PASS if the 95 % CI of the RMSE
difference is entirely < 0; FAIL if entirely > 0. Spearman within each session (ranking skill).
Writes results/20261011_prior_map_cross_day/{RESULTS.md, results.json}.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261011_prior_map_cross_day'
D = ROOT / 'datasets/20261011_prior_map_v5/dataset.json'
MODELS = ('dinov2', 'dinov3', 'resnet18'); METRICS = ('Mz', 'Momega', 'E_motor_J')


def rk(v):
    return np.argsort(np.argsort(v))


def spear(a, b):
    return float(np.corrcoef(rk(a), rk(b))[0, 1]) if np.ptp(a) > 0 and np.ptp(b) > 0 else float('nan')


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


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([O / 'RESULTS.md', O / 'results.json'], overwrite=overwrite)
    S = json.load(open(D))['samples']; tr = [s for s in S if s['session'] == 's3']; res = {}
    L = ['# Prior-map cross-day test (Addendum I) — REAL Jackal, 2026-10-11', '',
         'Images: s3 drone mosaic (7 Oct) for every session. Train: s3 (952 patches). Test: s1 (26 Sep, asphalt) + s2',
         '(4 Oct, grass), driven on the SAME ground on other days; s1/s2 positions LiDAR-registered (≈ ±1 m).',
         'Seeds averaged. Bootstrap over 10 m stretches. Δ = RMSE(model) − RMSE(baseline); PASS = CI < 0.', '']
    for m in METRICS:
        ytr = np.array([s[m] for s in tr]); terr = np.array([s['terrain'] for s in tr])
        const = ytr.mean(); orc = {t: ytr[terr == t].mean() for t in set(terr)}
        preds = {}
        for mod in MODELS:
            fs = sorted((O / f'{mod}_{m}').glob(f'fold_0_*/{mod}_s*_ev/predictions.json'))
            if not fs:
                continue
            acc = {}
            for f in fs:
                for r in json.load(open(f)):
                    acc.setdefault(r['patch_id'], dict(r=r, p=[]))['p'].append(r[mod])
            preds[mod] = acc
        if not preds:
            continue
        ids = sorted(set.intersection(*[set(v) for v in preds.values()]))
        any_ = next(iter(preds.values()))
        y = np.array([any_[i]['r']['target'] for i in ids]); cl = np.array([any_[i]['r']['site_id'] for i in ids])
        ses = np.array([any_[i]['r']['session'] for i in ids]); te = np.array([any_[i]['r']['terrain'] for i in ids])
        P = dict(constant=np.full(len(y), const), surface_oracle=np.array([orc[t] for t in te]))
        for mod, acc in preds.items():
            P[mod] = np.array([np.mean(acc[i]['p']) for i in ids])
        rm = {k: float(np.sqrt(np.mean((v - y) ** 2))) for k, v in P.items()}
        vc = boot(y, P, cl, 'constant'); vo = boot(y, {k: v for k, v in P.items() if k != 'constant'}, cl, 'surface_oracle')
        sp = {k: {s: spear(P[k][ses == s], y[ses == s]) for s in ('s1', 's2')} for k in P if k not in ('constant', 'surface_oracle')}
        bias = {k: {s: float(np.mean(P[k][ses == s] - y[ses == s])) for s in ('s1', 's2')} for k in P}
        res[m] = dict(n=len(y), seeds={k: len(next(iter(v.values()))['p']) for k, v in preds.items()}, rmse=rm, vs_constant=vc, vs_oracle=vo,
                      spearman_within_session=sp, mean_bias=bias)
        f = (lambda v: f'{v:.4f}') if m == 'Momega' else ((lambda v: f'{v:.1f}') if m == 'E_motor_J' else (lambda v: f'{v:.3f}'))
        L += [f'## {m} (n = {len(y)})', '', '| predictor | RMSE | − constant [95 % CI] | verdict | − oracle [95 % CI] | verdict | Spearman s1 / s2 | bias s1 / s2 |',
              '|---|---|---|---|---|---|---|---|']
        for k in P:
            c = vc.get(k); o = vo.get(k); s_ = sp.get(k)
            L.append(f"| {k} | {f(rm[k])} | " + (f"{f(c['point'])} [{f(c['ci'][0])}, {f(c['ci'][1])}] | {c['verdict']}" if c else '– | –') + ' | '
                     + (f"{f(o['point'])} [{f(o['ci'][0])}, {f(o['ci'][1])}] | {o['verdict']}" if o else '– | –') + ' | '
                     + (f"{s_['s1']:.2f} / {s_['s2']:.2f}" if s_ else '–') + f" | {f(bias[k]['s1'])} / {f(bias[k]['s2'])} |")
        L.append('')
    (O / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(O / 'results.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
