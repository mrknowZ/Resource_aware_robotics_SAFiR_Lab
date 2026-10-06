#!/usr/bin/env python3
"""Held-out-layout trajectory-outcome test (results/20261006_trajectory_test/PREREGISTRATION.md). SIMULATION ONLY.

Subcommands
  refs   capture folders -> reference polylines (E, N) per drive (refs.json) and one drive_plan-style JSON per layout
         seed (geometric predictor input: scripts/geometric_predictors.py plans --plan L=<file>)
  run    fit ridge heads on TRAINING windows and predict TEST drives PRE-DRIVE (reference path only), score against the
         pre-registered baselines and tolerances; writes predictions.csv, scores.json, RESULTS.md

Pre-drive features per 2.5 m reference segment: drone cost-map Mz (mean, max over a 1.0 m corridor; the layout's own
cost map), v_ref_reach = min(v_ref, 0.85), kappa_ref (reference curvature), fixed-throttle flag, first / last segment
flags. Image-free baseline heads use the same features without the two cost-map terms. Training windows take their
features at the reference segment centred on the window's driven midpoint (training only; test predictions never
look at the driven track).
Interpreter: /home/holetown/ros2_env/bin/python3 (numpy). Run from the repository root.
"""
import argparse
import csv
import json
import math
import re
from pathlib import Path

import numpy as np

GOV = 0.85
SEG = 2.5
TARGETS = ['Mz', 'Momega', 'ratio_reach', 'tilt_max']


# ---------------- references ----------------
def reference_en(cap):
    """Reference polyline [[E, N], ...] of a capture from its route.json (waypoints path or straight lane)."""
    r = json.loads((Path(cap) / 'route.json').read_text())
    if r.get('waypoints_file') and r.get('path_name'):
        p = json.loads(Path(r['waypoints_file']).read_text())['paths'][r['path_name']]
        if 'waypoints_en' in p:
            return [list(map(float, q)) for q in p['waypoints_en']], r
        return [[float(q[1]), float(q[0])] for q in p['waypoints_ned']], r
    (n0, e0), (n1, e1) = r['start_ne_planned'], r['end_ne_planned']
    return [[e0, n0], [e1, n1]], r


def drive_key(name):
    """Drive name as in trajectory_outcomes' CSVs: capture folder without the 'YYYYMMDD_HHMMSS_' prefix and '_capture'."""
    n = Path(name).name
    n = re.sub(r'^\d{8}_\d{6}_', '', n)
    return n[:-len('_capture')] if n.endswith('_capture') else n


def cmd_refs(a):
    out, plans = {}, {}
    for cap in a.captures:
        en, r = reference_en(cap)
        name = drive_key(cap)
        if name in out:
            raise SystemExit(f'duplicate drive name {name}: {out[name]["capture"]} and {cap}')
        out[name] = dict(capture=cap, layout_seed=r.get('layout_seed'), v_ref=r.get('speed_m_s'),
                         fixed_throttle=r.get('fixed_throttle'), ref_en=en)
        plans.setdefault(str(r.get('layout_seed')), {'paths': {}})['paths'][name] = {'waypoints_en': en}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'refs.json').write_text(json.dumps(out, indent=1))
    for seed, p in plans.items():
        (a.out / f'ref_plan_seed{seed}.json').write_text(json.dumps(p, indent=1))
    print(f'{len(out)} references; plans per seed: {sorted(plans)}')


# ---------------- geometry helpers ----------------
def resample(en, step):
    p = np.asarray(en, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.arange(0, s[-1] + 1e-9, step)
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], q


def curvature(p):
    k = np.zeros(len(p))
    if len(p) >= 3:
        a, b, c = p[:-2], p[1:-1], p[2:]
        den = np.linalg.norm(b - a, axis=1) * np.linalg.norm(c - b, axis=1) * np.linalg.norm(c - a, axis=1)
        cr = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
        k[1:-1] = np.where(den > 1e-12, 2 * cr / np.maximum(den, 1e-12), 0)
    return k


class CostMap:
    def __init__(self, npz):
        z = np.load(npz)
        self.x0, self.y0, self.c, self.rows, self.cols = z['grid']; self.m = z['mean']

    def corridor(self, pts, width=1.0):
        """Cost-map values over a corridor of the given width around a polyline (E, N)."""
        if len(pts) < 2:
            return np.array([])
        d = np.gradient(pts, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-d[:, 1], d[:, 0]]
        vals = []
        for off in np.linspace(-width / 2, width / 2, 5):
            q = pts + off * nrm
            c = ((q[:, 0] - self.x0) // self.c).astype(int); r = ((q[:, 1] - self.y0) // self.c).astype(int)
            ok = (r >= 0) & (r < self.rows) & (c >= 0) & (c < self.cols)
            v = self.m[r[ok], c[ok]]; vals.append(v[np.isfinite(v)])
        return np.concatenate(vals)


def ref_segments(ref, v_ref, fixed, cmap):
    """Pre-drive feature rows per 2.5 m reference segment."""
    p, s = resample(ref, 0.1)
    kap = curvature(p[::5])                     # curvature on a 0.5 m resampling (less noise)
    s5 = s[::5]
    L = s[-1]; edges = list(np.arange(0, L, SEG)) + [L]
    rows = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        if b - a < 0.3:
            continue
        m = (s >= a) & (s <= b)
        v = cmap.corridor(p[m]) if cmap is not None else np.array([])
        km = (s5 >= a) & (s5 <= b)
        rows.append(dict(a_m=a, b_m=b, length=b - a, cm_mean=float(v.mean()) if v.size else np.nan,
                         cm_max=float(v.max()) if v.size else np.nan, v_reach=min(v_ref, GOV),
                         kappa=float(kap[km].mean()) if km.any() else 0.0, fixed=1.0 if fixed else 0.0,
                         first=1.0 if i == 0 else 0.0, last=1.0 if i == len(edges) - 2 else 0.0))
    return rows


# ---------------- ridge ----------------
def ridge_fit(X, y, alpha):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return lambda Xn: ((Xn - mu) / sd) @ w + y.mean()


def ridge_cv(X, y, groups, alphas=(0.1, 1, 10, 100, 1000)):
    """alpha by 5-fold CV grouped by drive (training only)."""
    ug = np.unique(groups); rng = np.random.default_rng(0); rng.shuffle(ug)
    folds = np.array_split(ug, 5); best = None
    for al in alphas:
        err = []
        for f in folds:
            te = np.isin(groups, f)
            if te.all() or not te.any():
                continue
            err.append(np.mean((ridge_fit(X[~te], y[~te], al)(X[te]) - y[te]) ** 2))
        e = float(np.mean(err))
        if best is None or e < best[1]:
            best = (al, e)
    return ridge_fit(X, y, best[0]), best[0]


def boot_diff(err_a, err_b, n=5000, seed=0):
    """Mean(err_a - err_b) over drives with a bootstrap CI (drives resampled)."""
    d = np.asarray(err_a) - np.asarray(err_b); rng = np.random.default_rng(seed)
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def cmd_run(a):
    refs = json.loads(Path(a.refs).read_text())
    cmaps = {str(k): CostMap(v) for k, v in (s.split('=', 1) for s in a.costmap)}
    seg = list(csv.DictReader(open(a.train_segments)))
    fl = lambda r, k: float(r[k]) if r.get(k) not in (None, '', 'None', 'nan') else np.nan

    # ---- training rows: each window, features at the reference segment around its driven midpoint
    train_X_img, train_X_ref, train_Y, groups = [], [], [], []
    by_drive = {}
    for r in seg:
        by_drive.setdefault(r['drive'], []).append(r)
    skipped = 0
    for drive, R in by_drive.items():
        ref = refs.get(drive_key(drive))
        if ref is None or str(ref['layout_seed']) == '1':      # no reference, or held-out layout (never trains)
            skipped += 1; continue
        cm = cmaps.get(str(ref['layout_seed']))
        p, s = resample(ref['ref_en'], 0.1)
        for k, r in enumerate(sorted(R, key=lambda r: fl(r, 'a_m'))):
            if any(np.isnan(fl(r, t)) for t in TARGETS):
                continue
            j = int(np.argmin((p[:, 0] - fl(r, 'e_mid')) ** 2 + (p[:, 1] - fl(r, 'n_mid')) ** 2))
            a0, b0 = max(0.0, s[j] - SEG / 2), min(s[-1], s[j] + SEG / 2)
            m = (s >= a0) & (s <= b0)
            v = cm.corridor(p[m]) if cm is not None else np.array([])
            kv = fl(r, 'kappa_ref'); kv = 0.0 if np.isnan(kv) else kv
            base = [min(fl(r, 'v_ref') if not np.isnan(fl(r, 'v_ref')) else ref['v_ref'], GOV), kv,
                    1.0 if ref['fixed_throttle'] else 0.0, 1.0 if r['phase'] == 'start' else 0.0,
                    1.0 if r['phase'] in ('end', 'stall') else 0.0]
            train_X_ref.append(base)
            train_X_img.append([float(v.mean()) if v.size else np.nan, float(v.max()) if v.size else np.nan] + base)
            train_Y.append([fl(r, t) for t in TARGETS]); groups.append(drive)
    Xr, Xi, Y, G = np.array(train_X_ref), np.array(train_X_img), np.array(train_Y), np.array(groups)
    img_ok = np.isfinite(Xi).all(1)
    heads, info = {}, {'n_train_windows': int(len(Y)), 'n_train_windows_with_image': int(img_ok.sum()),
                       'n_train_drives': int(len(set(G))), 'skipped_drives_no_ref_or_seed1': skipped, 'alpha': {}}
    for j, t in enumerate(TARGETS):
        heads[('img', t)], info['alpha'][f'img_{t}'] = ridge_cv(Xi[img_ok], Y[img_ok, j], G[img_ok])
        heads[('ref', t)], info['alpha'][f'ref_{t}'] = ridge_cv(Xr, Y[:, j], G)
        info.setdefault('train_mean', {})[t] = float(Y[:, j].mean())

    # ---- test drives: predictions from the reference path only
    drives = {r['drive']: r for r in csv.DictReader(open(a.test_drives))}
    tseg = list(csv.DictReader(open(a.test_segments)))
    out_rows = []
    for drive, d in drives.items():
        ref = refs[drive_key(drive)]
        rows = ref_segments(ref['ref_en'], ref['v_ref'], ref['fixed_throttle'], cmaps.get(str(ref['layout_seed'])))
        Xt_ref = np.array([[q['v_reach'], q['kappa'], q['fixed'], q['first'], q['last']] for q in rows])
        Xt_img = np.c_[np.array([[q['cm_mean'], q['cm_max']] for q in rows]), Xt_ref]
        L = np.array([q['length'] for q in rows]); vr = np.array([q['v_reach'] for q in rows])
        pred = {}
        no_cm = ~np.isfinite(Xt_img).all(1)       # segment outside the drone survey: image-free head (amendment A1)
        for kind, X in (('img', Xt_img), ('ref', Xt_ref)):
            P = {t: heads[(kind, t)](X) for t in TARGETS}
            if kind == 'img' and no_cm.any():
                for t in TARGETS:
                    P[t][no_cm] = heads[('ref', t)](Xt_ref[no_cm])
            r_hat = np.clip(P['ratio_reach'], 0.05, 1.5)
            pred[kind] = dict(T=float((L / (r_hat * vr)).sum()), Mz=float((P['Mz'] * L).sum() / L.sum()),
                              Momega=float((P['Momega'] * L).sum() / L.sum()), dV=float(((1 - r_hat) * vr * L).sum() / L.sum()),
                              tilt=float(P['tilt_max'].max()))
        tm = info['train_mean']
        pred['const'] = dict(T=float((L / vr).sum()), Mz=tm['Mz'], Momega=tm['Momega'],
                             dV=float(((1 - tm['ratio_reach']) * vr * L).sum() / L.sum()), tilt=tm['tilt_max'])
        pred['nominal'] = dict(T=float((L / vr).sum()))
        W = [w for w in tseg if w['drive'] == drive]
        lw = np.array([fl(w, 'b_m') - fl(w, 'a_m') for w in W])
        mz = np.array([fl(w, 'Mz') for w in W]); mo = np.array([fl(w, 'Momega') for w in W])
        vv = np.array([fl(w, 'v_real') for w in W]); vrr = np.array([fl(w, 'v_ref_reach') for w in W])
        ok = np.isfinite(mz) & np.isfinite(lw)
        meas = dict(T=fl(d, 'T_s') if 'T_s' in d else fl(d, 'T'), Mz=float((mz[ok] * lw[ok]).sum() / lw[ok].sum()),
                    Momega=float(np.nansum(mo * lw) / lw[np.isfinite(mo)].sum()),
                    dV=float(np.nansum((vrr - vv) * lw) / lw.sum()), tilt=float(np.nanmax([fl(w, 'tilt_max') for w in W])),
                    d_min=float(np.nanmin([fl(w, 'd_min') for w in W])) if any(np.isfinite(fl(w, 'd_min')) for w in W) else np.nan,
                    area=float(np.nansum([fl(w, 'area_new_m2') for w in W])))
        out_rows.append(dict(drive=drive, layout_seed=ref['layout_seed'], v_ref=ref['v_ref'], fixed=ref['fixed_throttle'],
                             length_ref=float(L.sum()), n_seg=len(rows), n_seg_no_costmap=int(no_cm.sum()), meas=meas, pred=pred))
    info['segments_without_costmap'] = {drive_key(r['drive']): r['n_seg_no_costmap'] for r in out_rows if r['n_seg_no_costmap']}

    # ---- scores (pre-registered rule: image head vs EACH baseline, drive-level MAE, bootstrap by drive)
    scores = {}
    base_for = {'T': ['nominal', 'ref'], 'Mz': ['const', 'ref'], 'Momega': ['const', 'ref'], 'dV': ['const', 'ref'], 'tilt': ['const', 'ref']}
    for o, bl in base_for.items():
        e_img = [abs(r['pred']['img'][o] - r['meas'][o]) for r in out_rows]
        sc = {'mae_img': float(np.mean(e_img)), 'baselines': {}}
        passed = True
        for b in bl:
            e_b = [abs(r['pred'][b][o] - r['meas'][o]) for r in out_rows]
            diff, ci = boot_diff(e_img, e_b)
            sc['baselines'][b] = {'mae': float(np.mean(e_b)), 'mae_img_minus_b': diff, 'ci': ci, 'beats': ci[1] < 0}
            passed &= ci[1] < 0
        sc['PASS'] = bool(passed); scores[o] = sc
    # geometric
    if a.geometry:
        g = json.loads(Path(a.geometry).read_text())['plans']
        gp = {name: v for lab in g.values() for name, v in lab['paths'].items()}
        ok_a, ok_d, n_d, rows = 0, 0, 0, []
        for r in out_rows:
            p = gp.get(drive_key(r['drive']))
            if p is None:
                continue
            ea = (p['area_m2'] - r['meas']['area']) / r['meas']['area'] * 100 if r['meas']['area'] else np.nan
            ed = (p['d_min_sim_m'] - r['meas']['d_min']) if (p.get('d_min_sim_m') is not None and np.isfinite(r['meas']['d_min'])) else np.nan
            ok_a += abs(ea) <= 10; n_d += np.isfinite(ed); ok_d += (np.isfinite(ed) and abs(ed) <= 0.75)
            rows.append(dict(drive=drive_key(r['drive']), area_pred=p['area_m2'], area_meas=r['meas']['area'], area_err_pct=ea,
                             dmin_pred=p.get('d_min_sim_m'), dmin_meas=r['meas']['d_min'], dmin_err_m=ed))
        N = len(rows)
        scores['geometry'] = dict(n=N, area_within_10pct=ok_a, d_min_testable=int(n_d), d_min_within_075m=int(ok_d),
                                  PASS=bool(N and ok_a >= 0.8 * N and n_d and ok_d >= 0.8 * n_d), rows=rows)
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump({'info': info, 'scores': scores}, open(a.out / 'scores.json', 'w'), indent=1, default=float)
    with open(a.out / 'predictions.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['drive', 'v_ref', 'fixed', 'output', 'measured', 'img', 'ref_only', 'const', 'nominal'])
        for r in out_rows:
            for o in ('T', 'Mz', 'Momega', 'dV', 'tilt'):
                w.writerow([drive_key(r['drive']), r['v_ref'], r['fixed'], o, r['meas'][o], r['pred']['img'][o], r['pred']['ref'][o],
                            r['pred']['const'].get(o), r['pred']['nominal'].get(o)])
    print(json.dumps({'info': info, 'scores': {k: ({kk: vv for kk, vv in v.items() if kk != 'rows'}) for k, v in scores.items()}}, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('refs'); r.add_argument('captures', nargs='+'); r.add_argument('--out', type=Path, required=True)
    q = sub.add_parser('run')
    q.add_argument('--refs', required=True); q.add_argument('--costmap', nargs='+', required=True, metavar='SEED=costmap.npz')
    q.add_argument('--train-segments', required=True); q.add_argument('--test-segments', required=True)
    q.add_argument('--test-drives', required=True); q.add_argument('--geometry'); q.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    {'refs': cmd_refs, 'run': cmd_run}[a.cmd](a)


if __name__ == '__main__':
    main()
