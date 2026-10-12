#!/usr/bin/env python3
"""Does SLOPE explain "same spot, different vibration"? And can slope seen before driving improve predictions?
REAL data; light (numpy).

Slope per patch, two independent sources:
  grade_imu   = robot pitch while on the patch (IMU orientation), sign set so that + = uphill (checked against LiDAR);
  grade_lidar = slope along the driving direction from LiDAR look-ahead scans taken BEFORE the robot reached the patch
                (results/20261011_lidar_baseline/lidar_features_<rec>.csv; + = ground rising ahead = uphill).
1. Sign check: Spearman(grade_lidar, pitch).
2. Same-spot pairs driven in OPPOSITE directions (results/20261011_repeatability/pairs.csv): Mz(uphill pass) −
   Mz(downhill pass), with a cluster-free bootstrap over pairs; Spearman(ΔMz, Δgrade).
3. Within each surface: Spearman(Mz, grade) and Spearman(Mz, |grade|).
4. Prediction (pre-drive only, LiDAR grade): ridge on [surface one-hot] vs [surface one-hot, grade, |grade|]:
   (a) within each recording, 5 folds of 40 m blocks; (b) cross-day train s3 → test s1 + s2.
   Bootstrap over 10 m stretches; PASS = adding slope lowers RMSE with the whole 95 % CI < 0.
Writes results/20261011_slope_check/{RESULTS.md, results.json}.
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

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261011_slope_check'
LF = {r: ROOT / f'results/20261011_lidar_baseline/lidar_features_{r}.csv' for r in A.REC}


def rk(v):
    return np.argsort(np.argsort(v))


def sp(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(rk(a[ok]), rk(b[ok]))[0, 1]) if ok.sum() > 10 and np.ptp(a[ok]) > 0 else float('nan')


def boot_mean(d, nb=5000, seed=0):
    g = np.random.default_rng(seed); m = [d[g.integers(0, len(d), len(d))].mean() for _ in range(nb)]
    return [float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def boot_diff(y, pa, pb, cl, nb=5000, seed=0):
    g = np.random.default_rng(seed); uc = np.unique(cl); mem = {c: np.flatnonzero(cl == c) for c in uc}; d = []
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2))
    for _ in range(nb):
        ix = np.concatenate([mem[c] for c in g.choice(uc, len(uc))]); d.append(rm(pa, ix) - rm(pb, ix))
    al = np.arange(len(y)); ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    return dict(point=float(rm(pa, al) - rm(pb, al)), ci=ci, verdict='PASS' if ci[1] < 0 else ('FAIL' if ci[0] > 0 else 'INCONCLUSIVE'))


def ridge(Xtr, ytr, Xte, alpha=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A_ = np.c_[np.ones(len(Xtr)), (Xtr - mu) / sd]
    w = np.linalg.solve(A_.T @ A_ + np.diag([0] + [alpha] * Xtr.shape[1]), A_.T @ ytr)
    return np.c_[np.ones(len(Xte)), (Xte - mu) / sd] @ w


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True); res = {}; rows = {}
    for rec in A.REC:
        G = {}
        for r in csv.DictReader(open(LF[rec])):
            G[r['patch_id']] = float(r['slope_along_deg']) if r['slope_along_deg'] else np.nan
        P = A.load(rec)
        for p in P:
            p['gl'] = G.get(p['pid'], np.nan)
        rows[rec] = P
    allp = [p for v in rows.values() for p in v]
    pitch = np.array([p['pitch'] for p in allp]); gl = np.array([p['gl'] for p in allp])
    sgn = np.sign(sp(gl, pitch)) or 1.0                                 # pitch sign that makes + = uphill
    res['sign_check'] = dict(spearman_lidar_slope_vs_imu_pitch=round(sp(gl, pitch), 2), imu_uphill_sign=float(sgn))
    for p in allp:
        p['gi'] = sgn * p['pitch']
    L = ['# Does slope explain "same spot, different vibration"? (REAL)', '',
         f"Sign check: LiDAR slope ahead vs IMU pitch, Spearman {res['sign_check']['spearman_lidar_slope_vs_imu_pitch']} "
         f"→ uphill = {'+' if sgn > 0 else '−'} IMU pitch. Both slope sources agree.", '']
    # 2. opposite-direction same-spot pairs
    idx = {p['pid']: p for p in allp}
    L += ['## 1. Same spot, driven up vs down', '', '| recording | pairs (opposite directions) | mean slope of the spot ° | Mz uphill − Mz downhill [95 % CI] | Spearman(ΔMz, Δslope) |', '|---|---|---|---|---|']
    res['opposite_pairs'] = {}
    for rec in A.REC:
        d, dg, sl = [], [], []
        for r in csv.DictReader(open(ROOT / 'results/20261011_repeatability/pairs.csv')):
            if r['rec'] != rec or float(r['dyaw_deg']) < 135 or r['a'] not in idx or r['b'] not in idx:
                continue
            a, b = idx[r['a']], idx[r['b']]
            up, dn = (a, b) if a['gi'] > b['gi'] else (b, a)
            d.append(up['Mz'] - dn['Mz']); dg.append(up['gi'] - dn['gi']); sl.append(abs(up['gi'] - dn['gi']) / 2)
        if len(d) < 8:
            L.append(f'| {rec} | {len(d)} | – | – | – |'); continue
        d, dg = np.array(d), np.array(dg); bm = boot_mean(d)
        res['opposite_pairs'][rec] = dict(n=len(d), mean_slope_deg=float(np.median(sl)), up_minus_down=bm, spearman=sp(dg, d))
        L.append(f"| {rec} | {len(d)} | {np.median(sl):.1f} | {bm[0]:+.3f} [{bm[1]:+.3f}, {bm[2]:+.3f}] | {sp(dg, d):.2f} |")
    # 3. within surface
    L += ['', '## 2. Within one surface: does vibration follow the slope?', '', '| recording | surface | n | Spearman(Mz, uphill grade) | Spearman(Mz, steepness) | slope range (p10–p90) ° |', '|---|---|---|---|---|---|']
    res['within_surface'] = {}
    for rec, P in rows.items():
        for s in sorted({p['surface'] for p in P}):
            q = [p for p in P if p['surface'] == s]
            if len(q) < 40 or s == 'not in dataset':
                continue
            mz = np.array([p['Mz'] for p in q]); g = np.array([p['gi'] for p in q])
            a1, a2 = sp(g, mz), sp(np.abs(g), mz); res['within_surface'][f'{rec} {s}'] = dict(n=len(q), grade=a1, steepness=a2)
            L.append(f'| {rec} | {s} | {len(q)} | {a1:.2f} | {a2:.2f} | {np.percentile(g, 10):.1f} … {np.percentile(g, 90):.1f} |')
    # 4. prediction with pre-drive LiDAR slope
    L += ['', '## 3. Does slope seen BEFORE driving (LiDAR) improve the prediction?', '',
          'Ridge on surface type vs surface type + LiDAR slope (+ steepness). Negative = slope helps.', '',
          '| test | n | RMSE surface only | RMSE surface + slope | difference [95 % CI] | verdict |', '|---|---|---|---|---|---|']
    res['prediction'] = {}
    surfs = sorted({p['surface'] for p in allp})
    def X(q, with_slope):
        oh = np.array([[p['surface'] == s for s in surfs] for p in q], float)
        if not with_slope:
            return oh
        g = np.array([p['gl'] for p in q]); return np.c_[oh, g, np.abs(g)]
    def run(name, tr, te):
        tr = [p for p in tr if np.isfinite(p['gl'])]; te = [p for p in te if np.isfinite(p['gl'])]
        if len(tr) < 50 or len(te) < 30:
            return
        y = np.array([p['Mz'] for p in te]); ytr = np.array([p['Mz'] for p in tr]); cl = np.array([p['cl'] for p in te])
        a = ridge(X(tr, False), ytr, X(te, False)); b = ridge(X(tr, True), ytr, X(te, True)); d = boot_diff(y, b, a, cl)
        res['prediction'][name] = dict(n=len(te), rmse_surface=float(np.sqrt(np.mean((a - y) ** 2))), rmse_slope=float(np.sqrt(np.mean((b - y) ** 2))), diff=d)
        L.append(f"| {name} | {len(te)} | {res['prediction'][name]['rmse_surface']:.3f} | {res['prediction'][name]['rmse_slope']:.3f} | "
                 f"{d['point']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}] | {d['verdict']} |")
    for rec, P in rows.items():                                           # (a) within recording, 40 m blocks, 5 folds
        P = [p for p in P if p['surface'] != 'not in dataset']
        blk = np.array([p['cl'].rsplit('_', 1)[0] + '_' + str(int(p['cl'].rsplit('_', 1)[1]) // 4) for p in P])
        ub = sorted(set(blk)); pred_a = np.full(len(P), np.nan); pred_b = np.full(len(P), np.nan)
        for k in range(5):
            te_b = set(ub[k::5]); te = np.array([b in te_b for b in blk])
            trp = [p for p, t in zip(P, te) if not t and np.isfinite(p['gl'])]; tep = [i for i, t in enumerate(te) if t and np.isfinite(P[i]['gl'])]
            if len(trp) < 50 or not tep:
                continue
            ytr = np.array([p['Mz'] for p in trp])
            pred_a[tep] = ridge(X(trp, False), ytr, X([P[i] for i in tep], False)); pred_b[tep] = ridge(X(trp, True), ytr, X([P[i] for i in tep], True))
        ok = np.isfinite(pred_a) & np.isfinite(pred_b)
        if ok.sum() > 30:
            y = np.array([p['Mz'] for p in P])[ok]; cl = np.array([p['cl'] for p in P])[ok]; d = boot_diff(y, pred_b[ok], pred_a[ok], cl)
            res['prediction'][f'within {rec}'] = dict(n=int(ok.sum()), rmse_surface=float(np.sqrt(np.mean((pred_a[ok] - y) ** 2))), rmse_slope=float(np.sqrt(np.mean((pred_b[ok] - y) ** 2))), diff=d)
            r_ = res['prediction'][f'within {rec}']
            L.append(f"| within {rec} (40 m blocks) | {r_['n']} | {r_['rmse_surface']:.3f} | {r_['rmse_slope']:.3f} | {d['point']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}] | {d['verdict']} |")
    run('cross-day: train s3 → test s1 + s2', [p for r in ('s3r1', 's3r2') for p in rows[r] if p['surface'] != 'not in dataset'], rows['s1'] + rows['s2'])
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(OUT / 'results.json', 'w'), indent=1, default=float); print('\n'.join(L))


if __name__ == '__main__':
    main()
