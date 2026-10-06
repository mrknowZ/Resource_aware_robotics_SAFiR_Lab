#!/usr/bin/env python3
"""Stall analysis (results/20261006_stall_analysis/). SIMULATION ONLY. Offline: reads labels, captures, cost maps.

  events  -> stall_events.csv   every stall with location, surface, v_ref, speed before the stall, throttle
  crossings -> crossings.csv    every rough-strip crossing on the strip tracks (stalled or not) with entry speed/throttle
  classify -> classify.json, segment_predictions.csv   pre-registered classifier (WORKLOG.md) vs constant baseline

Interpreter: /home/holetown/ros2_env/bin/python3 (numpy). Run from the repository root.
Reuses ref_segments/CostMap/drive_key from scripts/trajectory_test.py (imported, unchanged).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, 'scripts')
from trajectory_test import CostMap, drive_key, ref_segments  # noqa: E402

OUT = Path('results/20261006_stall_analysis')
LAB = ['results/20261006_trajectory_test/labels_new', 'results/20261006_trajectory_captures_prep/labels_existing']
CM = {'0': 'results/20261006_trajectory_test/costmap_train_seed0/dinov2/costmap.npz',
      '1': 'results/20260930_costmap_heldout/seed0/dinov2/costmap.npz',
      '3': 'results/20261002_third_location/costmap/seed0/dinov2/costmap.npz'}
REFS = json.loads(Path('results/20261006_trajectory_test/refs/refs.json').read_text())


def load():
    D, S = [], []
    for f in LAB:
        D += list(csv.DictReader(open(f + '/drives.csv')))
        S += list(csv.DictReader(open(f + '/segments.csv')))
    return D, S


def control(cap):
    p = Path(cap) / 'Husky1' / 'control.txt'
    if not p.exists():
        return None
    a = np.loadtxt(p, comments='#', ndmin=2)
    cols = 't n e yaw ref_n ref_e ref_yaw v_ref speed throttle brake steering rpm xte coll'.split()
    return {c: a[:, i] for i, c in enumerate(cols[:a.shape[1]])}


def along(c, route):
    n0, e0 = route['start_ne_actual'] if route.get('start_ne_actual') else (c['n'][0], c['e'][0])
    ds = np.hypot(np.diff(c['n']), np.diff(c['e']))
    return np.r_[0, np.cumsum(ds)]


def stall_info(d):
    """Stall position s* (m along driven track) for a non-completed drive, else None. Timeout stalls flagged."""
    if d['completed'] == 'True':
        return None
    route = json.loads((Path(d['capture']) / 'route.json').read_text())
    return float(route.get('travel_m') or d['L_m'])


def cmd_events():
    D, S = load()
    rows = []
    for d in D:
        if d['completed'] == 'True':
            continue
        cap = d['capture']; route = json.loads((Path(cap) / 'route.json').read_text())
        segs = sorted([s for s in S if s['drive'] == d['drive']], key=lambda s: float(s['a_m']))
        last = segs[-1]
        c = control(cap)
        r = dict(drive=d['drive'], kind='detector' if d['stuck'] else 'timeout(no detector; fixed throttle)',
                 layout_seed=d['layout_seed'] or 'none', path=d['path'] or 'lane', v_ref=d['v_ref'],
                 fixed_throttle=d['fixed_throttle'] or 'PI', s_stall_m=float(route.get('travel_m') or d['L_m']),
                 L_route_m=float(route.get('length_m') or np.nan), n=last['n_mid'], e=last['e_mid'],
                 surface_last_window=last['surface'], Mz_last_window=last['Mz'], grade_deg_last=last['grade_deg'],
                 pitch_mean_last=last['pitch_mean'], kappa_ref_last=last['kappa_ref'],
                 strip_at_stall='', strip_entry_m='', depth_into_strip_m='')
        for st in route.get('strips_crossed', []):
            a0, b0 = st['along_track_m']
            if a0 <= r['s_stall_m'] + 0.05 and abs(b0 - r['s_stall_m']) < 0.1:
                r.update(strip_at_stall=st['surface'], strip_entry_m=a0, depth_into_strip_m=round(r['s_stall_m'] - a0, 2))
        if c is not None:
            t, v, th = c['t'], c['speed'], c['throttle']
            vm = np.array([v[(t > ti - 1) & (t <= ti)].mean() for ti in t])   # 1 s trailing mean speed
            moving = np.where(vm > 0.15)[0]
            i0 = moving[-1] if len(moving) else 0          # last time the 1 s mean speed was > 0.15 m/s = stall onset
            t0 = t[i0]
            if 'coll' in c:
                r.update(collisions_flagged_drive=int(np.nansum(c['coll'] > 0)),
                         collisions_within_2s_of_onset=int(np.nansum(c['coll'][(t >= t0 - 2) & (t <= t0 + 2)] > 0)))
            w1 = (t >= t0 - 1) & (t <= t0); w2 = (t >= t0 - 3) & (t <= t0 - 1)
            r.update(t_onset_s=round(t0 - t[0], 2), v_1s_before=round(float(v[w1].mean()), 3),
                     v_3to1s_before=round(float(v[w2].mean()), 3) if w2.any() else '',
                     thr_3s_before=round(float(th[(t >= t0 - 3) & (t <= t0)].mean()), 3),
                     thr_max_after=round(float(th[t > t0].max()), 3) if (t > t0).any() else '',
                     v_cmd_mean_drive=round(float(np.nanmean(v[v > 0.1])), 3))
            if r['strip_entry_m'] != '':
                s = along(c, route); k = int(np.searchsorted(s, float(r['strip_entry_m'])))
                k = min(k, len(t) - 1)
                r.update(v_at_strip_entry=round(float(v[k]), 3),
                         thr_at_strip_entry=round(float(th[max(0, k - 10):k + 1].mean()), 3))
        rows.append(r)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT / 'stall_events.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
    for r in rows:
        print({k: r.get(k) for k in ('drive', 'kind', 'v_ref', 'fixed_throttle', 's_stall_m', 'strip_at_stall',
                                      'depth_into_strip_m', 'v_at_strip_entry', 'thr_at_strip_entry', 'v_1s_before',
                                      'thr_3s_before', 'thr_max_after', 'grade_deg_last', 'pitch_mean_last')})


def cmd_crossings():
    """Every rough-strip crossing (coarse_rock / fine_gravel) on the strip tracks: entry speed/throttle, stalled or not."""
    D, _ = load()
    rows = []
    for d in D:
        route = json.loads((Path(d['capture']) / 'route.json').read_text())
        strips = route.get('strips_crossed') or []
        if not strips:
            continue
        c = control(d['capture'])
        s_stall = stall_info(d)
        s = along(c, route) if c is not None else None
        order = sorted(strips, key=lambda q: q['along_track_m'][0])
        for idx, st in enumerate(order):
            if st['surface'] not in ('coarse_rock', 'fine_gravel'):
                continue
            a0, b0 = st['along_track_m']
            stalled = s_stall is not None and abs(b0 - s_stall) < 0.1
            r = dict(drive=d['drive'], layout_seed=d['layout_seed'] or 'none', v_ref=d['v_ref'],
                     fixed_throttle=d['fixed_throttle'] or 'PI', surface=st['surface'], entry_m=a0, exit_m=b0,
                     strip_order=idx, first_rough=int(all(o['surface'] not in ('coarse_rock', 'fine_gravel')
                                                          for o in order[:idx])),
                     stalled=int(stalled))
            if c is not None:
                k = min(int(np.searchsorted(s, a0)), len(s) - 1)
                r.update(v_entry=round(float(c['speed'][k]), 3),
                         thr_entry=round(float(c['throttle'][max(0, k - 10):k + 1].mean()), 3))
            rows.append(r)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT / 'crossings.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
    print(len(rows), 'rough-strip crossings,', sum(r['stalled'] for r in rows), 'stalled')


# ---------------- classifier ----------------
def logit_fit(X, y, lam=1.0, iters=200):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    w = np.zeros(Z.shape[1]); R = lam * np.eye(Z.shape[1]); R[0, 0] = 0
    for _ in range(iters):                                   # Newton / IRLS with L2 (intercept not penalised)
        p = 1 / (1 + np.exp(-Z @ w)); g = Z.T @ (p - y) + R @ w
        H = Z.T @ (Z * (p * (1 - p))[:, None]) + R
        w -= np.linalg.solve(H, g)
    return (lambda Xn: 1 / (1 + np.exp(-(np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w)))), w


def strat_fit(X, y):
    """M2: empirical rate per cell {cm_max >= 0.5} x {v_reach < 0.85}, Jeffreys-style (k+0.5)/(n+1)."""
    cell = lambda X: (X[:, 0] >= 0.5).astype(int) * 2 + (X[:, 1] < 0.85 - 1e-9).astype(int)
    c = cell(X); tab = {k: ((y[c == k].sum() + 0.5) / ((c == k).sum() + 1), int((c == k).sum()), int(y[c == k].sum()))
                        for k in range(4)}
    return (lambda Xn: np.array([tab[k][0] for k in cell(Xn)])), tab


def seg_rows():
    D, _ = load()
    cmaps = {k: CostMap(v) for k, v in CM.items()}
    rows = []
    for d in D:
        ref = REFS[drive_key(d['capture'])]
        seed = str(ref['layout_seed'])
        segs = ref_segments(ref['ref_en'], ref['v_ref'], ref['fixed_throttle'], cmaps.get(seed))
        s_star = stall_info(d)
        for q in segs:
            if s_star is not None and q['a_m'] > s_star:
                y = None                                          # never driven
            elif s_star is not None and q['a_m'] <= s_star < q['b_m'] + (1e-6 if q['last'] else 0):
                y = 1
            else:
                y = 0
            rows.append(dict(drive=d['drive'], seed=seed, test=seed == '1', a_m=q['a_m'], b_m=q['b_m'],
                             cm_max=q['cm_max'], cm_mean=q['cm_mean'], v_reach=q['v_reach'], kappa=q['kappa'],
                             fixed=q['fixed'], y=y))
        if s_star is not None and not any(r['y'] == 1 for r in rows if r['drive'] == d['drive']):
            # stall past the reference end (driven longer than the reference): mark the last segment
            last = [r for r in rows if r['drive'] == d['drive']][-1]; last['y'] = 1
    return rows


def brier(p, y): return float(np.mean((p - y) ** 2))
def logloss(p, y): p = np.clip(p, 1e-6, 1 - 1e-6); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def cmd_classify():
    rows = seg_rows()
    F = ['cm_max', 'v_reach', 'fixed']
    def arr(R): return np.array([[r[f] for f in F] for r in R], float), np.array([r['y'] for r in R], float)
    tr = [r for r in rows if not r['test'] and r['y'] is not None and np.isfinite(r['cm_max'])]
    tr_all = [r for r in rows if not r['test'] and r['y'] is not None]
    te_all = [r for r in rows if r['test']]                    # every reference segment (for drive-level P)
    te = [r for r in te_all if r['y'] is not None and np.isfinite(r['cm_max'])]
    out = {'n_train_segments_with_costmap': len(tr), 'n_train_events_with_costmap': int(sum(r['y'] for r in tr)),
           'n_train_drives_with_costmap': len({r['drive'] for r in tr}),
           'n_train_segments_all': len(tr_all), 'n_train_events_all': int(sum(r['y'] for r in tr_all)),
           'n_test_segments': len(te), 'n_test_events': int(sum(r['y'] for r in te)),
           'n_test_drives': len({r['drive'] for r in te_all}),
           'test_segments_without_costmap': int(sum(1 for r in te_all if r['y'] is not None and not np.isfinite(r['cm_max'])))}
    Xtr, ytr = arr(tr); Xte, yte = arr(te)
    # leave-one-drive-out CV on training (M1, M2, M0)
    G = np.array([r['drive'] for r in tr]); cv = {'M0': [], 'M1': [], 'M2': []}; ycv = []
    for g in np.unique(G):
        m = G == g
        cv['M0'].append(np.full(m.sum(), ytr[~m].mean()))
        cv['M1'].append(logit_fit(Xtr[~m], ytr[~m])[0](Xtr[m]))
        cv['M2'].append(strat_fit(Xtr[~m], ytr[~m])[0](Xtr[m])); ycv.append(ytr[m])
    ycv = np.concatenate(ycv)
    out['lodo_cv_train'] = {k: dict(brier=brier(np.concatenate(v), ycv), logloss=logloss(np.concatenate(v), ycv))
                            for k, v in cv.items()}
    m1, w1 = logit_fit(Xtr, ytr); m2, tab = strat_fit(Xtr, ytr); base = float(ytr.mean())
    out['M1_coef_standardised'] = dict(zip(['intercept'] + F, map(float, w1)))
    out['M2_table'] = {['smooth,v>=0.85', 'smooth,v<0.85', 'rough,v>=0.85', 'rough,v<0.85'][k]:
                       dict(p=round(v[0], 4), segments=v[1], stalls=v[2]) for k, v in tab.items()}
    out['M0_base_rate'] = base
    P = {'M0': np.full(len(yte), base), 'M1': m1(Xte), 'M2': m2(Xte)}
    out['test_segment'] = {k: dict(brier=brier(p, yte), logloss=logloss(p, yte)) for k, p in P.items()}
    # bootstrap by drive: logloss(M) - logloss(M0) on test segments
    Gt = np.array([r['drive'] for r in te]); ug = np.unique(Gt); rng = np.random.default_rng(0)
    for k in ('M1', 'M2'):
        d = []
        for _ in range(5000):
            sel = np.concatenate([np.where(Gt == g)[0] for g in rng.choice(ug, len(ug))])
            d.append(logloss(P[k][sel], yte[sel]) - logloss(P['M0'][sel], yte[sel]))
        out['test_segment'][k]['logloss_minus_M0_ci95'] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    # drive level: P(stall somewhere on the route) from ALL reference segments (pre-drive); missing cost map -> M0 rate
    drv = {}
    for r in te_all:
        x = np.array([[r[f] for f in F]], float)
        ok = np.isfinite(x).all()
        ps = {'M0': base, 'M1': float(m1(x)[0]) if ok else base, 'M2': float(m2(x)[0]) if ok else base}
        e = drv.setdefault(r['drive'], {'stalled': 0, **{k: 1.0 for k in ps}})
        for k, p in ps.items():
            e[k] *= (1 - p)
        e['stalled'] |= int(r['y'] == 1)
    for e in drv.values():
        for k in ('M0', 'M1', 'M2'):
            e[k] = round(1 - e[k], 4)
    ys = np.array([e['stalled'] for e in drv.values()])
    out['test_drive'] = {k: dict(brier=brier(np.array([e[k] for e in drv.values()]), ys)) for k in ('M0', 'M1', 'M2')}
    out['test_drive_constant_drive_rate'] = None
    # constant drive-level baseline: training stall rate among track drives with a cost map
    trd = {}
    for r in tr:
        trd[r['drive']] = max(trd.get(r['drive'], 0), r['y'])
    rate = float(np.mean(list(trd.values())))
    out['test_drive_constant_drive_rate'] = dict(rate=rate, brier=brier(np.full(len(ys), rate), ys))
    out['test_drives'] = drv
    (OUT / 'classify.json').write_text(json.dumps(out, indent=1))
    with open(OUT / 'segment_predictions.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['drive', 'a_m', 'b_m', 'cm_max', 'v_reach', 'fixed', 'y', 'p_M0', 'p_M1', 'p_M2'])
        for i, r in enumerate(te):
            w.writerow([r['drive'], round(r['a_m'], 2), round(r['b_m'], 2), round(r['cm_max'], 3), r['v_reach'],
                        r['fixed'], int(r['y']), round(base, 4), round(float(P['M1'][i]), 4), round(float(P['M2'][i]), 4)])
    print(json.dumps({k: v for k, v in out.items() if k != 'test_drives'}, indent=1))
    for k, e in sorted(drv.items()):
        print(k, e)


if __name__ == '__main__':
    {'events': cmd_events, 'crossings': cmd_crossings, 'classify': cmd_classify}[sys.argv[1]]()
