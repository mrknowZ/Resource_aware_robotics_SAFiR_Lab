#!/usr/bin/env python3
"""C3 evaluation (PROTOCOL.md Addendum H): LiDAR geometry -> Mz (and Mω, secondary), REAL Jackal. Ridge, numpy only.

Primary: train on all session-3 v4 patches (with ≥ 30 LiDAR points) → test on s1 ∪ s2 motion-stretch patches minus
driving artefacts (verify_label_windows flags stop/accel/cmd), clusters = 10 m stretches. Against the constant
(training mean); also the surface oracle (s3 mean of asphalt / grass) for reference.
Secondary: 5 spatial-block folds within s3 (folds_v4_blocks5.json), against the constant and the surface oracle.
Ridge: α = 1, features standardised on training; features = slope_along, slope_cross, rough, step, obst, z_range,
|slope_along|. Verdict: PASS if Δ RMSE vs the constant has its whole 95 % CI < 0 (cluster bootstrap, 5000); FAIL if > 0;
else INCONCLUSIVE. Writes results/20261011_lidar_baseline/{RESULTS.md, lidar_baseline.json}.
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
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261011_lidar_baseline'
FEATS = ('slope_along_deg', 'slope_cross_deg', 'rough_m', 'step_m', 'obst_m', 'z_range_m')
FALLBACK = {'transition', 'unannotated', ''}


def feats(path):
    out = {}
    for r in csv.DictReader(open(path)):
        if r['rough_m']:
            f = [float(r[k]) for k in FEATS]; out[r['patch_id']] = f + [abs(f[0])]
    return out


def ridge_fit_predict(Xtr, ytr, Xte, alpha=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A = np.c_[np.ones(len(Xtr)), (Xtr - mu) / sd]
    w = np.linalg.solve(A.T @ A + np.diag([0] + [alpha] * Xtr.shape[1]), A.T @ ytr)
    return np.c_[np.ones(len(Xte)), (Xte - mu) / sd] @ w


def boot(y, preds, clusters, base, nb=5000, seed=0):
    rng = np.random.default_rng(seed); uc = np.unique(clusters); mem = {c: np.flatnonzero(clusters == c) for c in uc}
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2)); out = {}
    for name, p in preds.items():
        if name == base:
            continue
        d = []
        for _ in range(nb):
            ix = np.concatenate([mem[c] for c in rng.choice(uc, len(uc))]); d.append(rm(p, ix) - rm(preds[base], ix))
        allix = np.arange(len(y)); pt = rm(p, allix) - rm(preds[base], allix); ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
        out[f'{name} - {base}'] = dict(point=float(pt), ci=ci, verdict='PASS' if ci[1] < 0 else ('FAIL' if ci[0] > 0 else 'INCONCLUSIVE'))
    return out


def spear(a, b):
    rk = lambda v: np.argsort(np.argsort(v)); return float(np.corrcoef(rk(a), rk(b))[0, 1]) if np.ptp(a) > 0 else None


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([O / 'RESULTS.md', O / 'lidar_baseline.json'], overwrite=overwrite)
    S3 = json.load(open(ROOT / 'datasets/20261010_jackal_s3_drone_v4/dataset.json'))['samples']
    f3 = feats(O / 'lidar_features_s3r1.csv') | feats(O / 'lidar_features_s3r2.csv')
    tr = [s for s in S3 if s['patch_id'] in f3]
    test = []
    for sess, surf in (('s1', 'asphalt'), ('s2', 'grass')):
        fx = feats(O / f'lidar_features_{sess}.csv'); R = {r['patch_id']: r for r in csv.DictReader(open(ROOT / f'results/20261011_independent_sites/labels/readings_{sess}.csv'))}
        for r in csv.DictReader(open(ROOT / f'results/20261011_independent_sites/labels/{sess}_patch_1p5m.csv')):
            pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
            if r['kind'] != 'motion' or pid not in fx or any(R[pid][k] == '1' for k in ('flag_stop', 'flag_accel', 'flag_cmd')):
                continue
            test.append(dict(patch_id=pid, session=sess, terrain=surf, Mz=float(r['Mz']), Momega=float(r['Momega']),
                             cluster=f"{sess}_{r['run']}_{int(float(r['s0_m']) // 10):03d}", X=fx[pid]))
    res = dict(n_train_s3=len(tr), n_test={s: sum(t['session'] == s for t in test) for s in ('s1', 's2')}); L = []
    L += ['# C3 — LiDAR geometry → Mz, REAL Jackal (Addendum H)', '',
          f"Training: {len(tr)} session-3 v4 patches with ≥ 30 LiDAR points. Test: s1 (asphalt, 26 Sep) {res['n_test']['s1']} and "
          f"s2 (grass slope, 4 Oct) {res['n_test']['s2']} patches. Ridge on {len(FEATS) + 1} geometry features (look-ahead scans, pre-drive).", '']
    for metric in ('Mz', 'Momega'):
        Xtr = np.array([f3[s['patch_id']] for s in tr]); ytr = np.array([s[metric] for s in tr])
        Xte = np.array([t['X'] for t in test]); yte = np.array([t[metric] for t in test]); cl = np.array([t['cluster'] for t in test])
        surf_mean = {k: ytr[np.array([s['terrain'] == k for s in tr])].mean() for k in ('asphalt', 'grass')}
        P = dict(constant=np.full(len(yte), ytr.mean()), lidar=ridge_fit_predict(Xtr, ytr, Xte),
                 surface_oracle=np.array([surf_mean[t['terrain']] for t in test]))
        d = boot(yte, P, cl, 'constant'); d2 = boot(yte, {k: P[k] for k in ('lidar', 'surface_oracle')}, cl, 'surface_oracle')
        rm = {k: float(np.sqrt(np.mean((v - yte) ** 2))) for k, v in P.items()}
        sp = dict(pooled=spear(P['lidar'], yte), **{s: spear(P['lidar'][np.array([t['session'] == s for t in test])], yte[np.array([t['session'] == s for t in test])]) for s in ('s1', 's2')})
        res[f'cross_session|{metric}'] = dict(rmse=rm, vs_constant=d, lidar_vs_oracle=d2, spearman_lidar=sp)
        f = (lambda v: f'{v:.4f}') if metric == 'Momega' else (lambda v: f'{v:.3f}')
        L += [f'## Primary — train s3 → test s1 ∪ s2: {metric}', '', '| predictor | RMSE | vs constant [95 % CI] | verdict |', '|---|---|---|---|',
              f"| constant (s3 mean) | {f(rm['constant'])} | – | – |"]
        for k in ('lidar', 'surface_oracle'):
            x = d[f'{k} - constant']; L.append(f"| {k} | {f(rm[k])} | {f(x['point'])} [{f(x['ci'][0])}, {f(x['ci'][1])}] | {x['verdict']} |")
        x = d2['lidar - surface_oracle']
        L += ['', f"LiDAR vs surface oracle: {f(x['point'])} [{f(x['ci'][0])}, {f(x['ci'][1])}] ({x['verdict']}). "
              f"Spearman LiDAR prediction vs measured: pooled {sp['pooled']:.2f}, within s1 {sp['s1']:.2f}, within s2 {sp['s2']:.2f}.", '']
    # secondary: within s3 block folds
    F = json.load(open(ROOT / 'results/20261008_jackal_s3_drone_patches/folds_v4_blocks5.json'))
    for metric in ('Mz', 'Momega'):
        ys = np.array([s[metric] for s in tr]); X = np.array([f3[s['patch_id']] for s in tr]); blk = np.array([s['run_id'] for s in tr]); terr = np.array([s['terrain'] for s in tr])
        P = {k: np.zeros(len(ys)) for k in ('constant', 'lidar', 'surface_oracle')}
        for fold in F:
            te = np.isin(blk, fold['test']); trn = ~te
            P['constant'][te] = ys[trn].mean(); P['lidar'][te] = ridge_fit_predict(X[trn], ys[trn], X[te])
            for i in np.flatnonzero(te):
                same = trn & (terr == terr[i]); P['surface_oracle'][i] = ys[same].mean() if terr[i] not in FALLBACK and same.any() else ys[trn].mean()
        d = boot(ys, P, blk, 'constant'); d2 = boot(ys, {k: P[k] for k in ('lidar', 'surface_oracle')}, blk, 'surface_oracle')
        rm = {k: float(np.sqrt(np.mean((v - ys) ** 2))) for k, v in P.items()}
        res[f'within_s3|{metric}'] = dict(rmse=rm, vs_constant=d, lidar_vs_oracle=d2, spearman_lidar=spear(P['lidar'], ys))
        f = (lambda v: f'{v:.4f}') if metric == 'Momega' else (lambda v: f'{v:.3f}')
        x, y2 = d['lidar - constant'], d2['lidar - surface_oracle']
        L += [f'## Secondary — within s3, 5 block folds: {metric}', '',
              f"RMSE constant {f(rm['constant'])}, LiDAR {f(rm['lidar'])}, surface oracle {f(rm['surface_oracle'])}. "
              f"LiDAR − constant {f(x['point'])} [{f(x['ci'][0])}, {f(x['ci'][1])}] **{x['verdict']}**; "
              f"LiDAR − oracle {f(y2['point'])} [{f(y2['ci'][0])}, {f(y2['ci'][1])}] ({y2['verdict']}); Spearman {res[f'within_s3|{metric}']['spearman_lidar']:.2f}.", '']
    (O / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(O / 'lidar_baseline.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
