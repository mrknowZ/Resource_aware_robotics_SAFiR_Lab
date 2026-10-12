#!/usr/bin/env python3
"""Addendum N: ResNet18 vs DINOv2 vs DINOv3 in every test, side by side. REAL data, GPU (heads only).

1. Collected from earlier result files (each already ran all three models on the same split):
   patches within s3 and R1 -> R2 (results/20261010_s3_figures/scores.json), steady labels J1/J2
   (results/20261011_clean_label_retrain), drone map on other days (results/20261011_prior_map_cross_day), paired drone
   vs front patches = Table I (results/20261010_s3_front_camera/table1.json), battery energy per path
   (results/20261012_battery_mp_training/paths_predicted.json), appearance clusters (results/20261012_dino_token_clusters).
2. Recomputed here with PAIRED statistics (same points, same folds, same paper head, 3 seeds; cluster bootstrap over
   10 m stretches, 5000): whole drone frame (Addendum L features of each backbone; J1, J2) and the raw-image dataset
   (Addendum M: drone, front 2–5 m; J1 and J3 = new field). Every pair of backbones gets a 95 % CI of the RMSE
   difference; "best" only where both of its CIs exclude 0.
Writes results/20261012_backbone_comparison/{COMPARISON.md, comparison.json, comparison.png}.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dino_whole_frame import mlp_head, boot  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261012_backbone_comparison'
BB = ('resnet18', 'dinov2', 'dinov3'); NAME = {'resnet18': 'ResNet18', 'dinov2': 'DINOv2', 'dinov3': 'DINOv3'}
WF = {'dinov2': ROOT / 'results/20261012_dino_whole_frame', 'dinov3': ROOT / 'results/20261012_whole_frame_dinov3', 'resnet18': ROOT / 'results/20261012_whole_frame_resnet18'}
RD = {'dinov2': ROOT / 'datasets/20261012_raw_image_dataset', 'dinov3': ROOT / 'datasets/20261012_raw_image_dataset_dinov3', 'resnet18': ROOT / 'datasets/20261012_raw_image_dataset_resnet18'}
J = lambda p: json.load(open(ROOT / p))


def paired(y, preds, cl):
    """RMSE per backbone + CI of every pairwise difference; winner only if it beats both others (CI < 0)."""
    R = {b: float(np.sqrt(np.mean((preds[b] - y) ** 2))) for b in preds}; d = {}
    for i, a in enumerate(BB):
        for b in BB[i + 1:]:
            if a in preds and b in preds:
                d[f'{a} - {b}'] = boot(y, preds[a], preds[b], cl)
    win = None
    for a in preds:
        others = [b for b in preds if b != a]
        ok = all((d.get(f'{a} - {b}', {}).get('ci', [0, 0])[1] < 0) or (d.get(f'{b} - {a}', {}).get('ci', [0, 0])[0] > 0) for b in others)
        if ok and others:
            win = a
    return R, d, win


def whole_frame():
    S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261011_prior_map_v6_steady/dataset.json'))['samples']}
    F = {b: dict(zip(*(lambda z: (z['patch_id'], z['whole']))(np.load(WF[b] / 'features.npz')))) for b in BB if (WF[b] / 'features.npz').exists()}
    ids = sorted(set.intersection(*[set(v) for v in F.values()])); Sk = [S[i] for i in ids]; out = {}
    folds = {'J1': J('datasets/20261011_prior_map_v6_steady/folds_s3_blocks5.json'), 'J2': J('datasets/20261011_prior_map_v6_steady/folds_cross_day.json')}
    for t, FD in folds.items():
        for m in ('Mz', 'Momega'):
            y = np.array([s[m] for s in Sk]); P = {b: np.full(len(Sk), np.nan) for b in F}
            for fd in FD:
                te = np.array([s[fd['field']] in set(fd['test']) for s in Sk]); tr = np.array([s[fd['field']] in set(fd['train']) for s in Sk])
                if tr.sum() < 30 or not te.any():
                    continue
                for b in F:
                    X = np.array([F[b][i] for i in ids]); P[b][te] = mlp_head(X[tr], y[tr], X[te])
            ok = np.all([np.isfinite(v) for v in P.values()], 0); cl = np.array([s['site_id'] for s in Sk])[ok]
            out[f'{t}|{m}'] = dict(n=int(ok.sum()), **dict(zip(('rmse', 'diff', 'best'), paired(y[ok], {b: v[ok] for b, v in P.items()}, cl))))
    return out


def raw_image():
    P0 = {p['point_id']: p for p in csv.DictReader(open(RD['dinov2'] / 'points.csv'))}
    F = {}
    for b in BB:
        if (RD[b] / 'features.npz').exists():
            z = np.load(RD[b] / 'features.npz', allow_pickle=True); F[b] = {k: dict(zip(z[k + '_id'], z[k])) for k in ('drone', 'near')}
    use = [p for p in P0.values() if int(p['steady']) and p['surface']]
    blocks = sorted({p['block40'] for p in use}); fold_of = {bk: i % 5 for i, bk in enumerate(blocks)}; out = {}
    for view in ('drone', 'near'):
        Q = [p for p in use if all(p['point_id'] in F[b][view] for b in F)]
        for t in ('J1', 'J3'):
            tests = [(lambda p, f=f: fold_of[p['block40']] == f) for f in range(5)] if t == 'J1' else [lambda p: p['rec'] == 's3r2']
            for m in ('Mz', 'Momega'):
                y = np.array([float(p[m]) for p in Q]); P = {b: np.full(len(Q), np.nan) for b in F}
                for ft in tests:
                    te = np.array([ft(p) for p in Q]); tr = ~te if t == 'J1' else np.array([p['rec'] == 's3r1' for p in Q])
                    for b in F:
                        X = np.array([F[b][view][p['point_id']] for p in Q]); P[b][te] = mlp_head(X[tr], y[tr], X[te])
                ok = np.all([np.isfinite(v) for v in P.values()], 0); cl = np.array([p['stretch10'] for p in Q])[ok]
                out[f'{view}|{t}|{m}'] = dict(n=int(ok.sum()), **dict(zip(('rmse', 'diff', 'best'), paired(y[ok], {b: v[ok] for b, v in P.items()}, cl))))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True); rows = []
    sc = J('results/20261010_s3_figures/scores.json')
    for key, lab in (('Mz | area folds (5 × 20 m blocks)', 'Patches, within s3 — vibration'), ('Momega | area folds (5 × 20 m blocks)', 'Patches, within s3 — bumpiness'),
                     ('Mz | new field (train R1 → test R2 grass)', 'Patches, new field — vibration'), ('Momega | new field (train R1 → test R2 grass)', 'Patches, new field — bumpiness')):
        s = sc[key]['scores']; rows.append((lab, {b: s[b]['RMSE']['value'] for b in BB}, s['constant']['RMSE']['value'], s['oracle']['RMSE']['value'], None, 'RMSE'))
    cl = J('results/20261011_clean_label_retrain/results.json')
    for key, lab in (('J1|Mz', 'Steady labels, within s3 — vibration'), ('J2|Mz', 'Steady labels, other days — vibration'), ('J1|Momega', 'Steady labels, within s3 — bumpiness'), ('J2|Momega', 'Steady labels, other days — bumpiness')):
        r = cl[key]['rmse']; rows.append((lab, {b: r[b] for b in BB}, r['constant'], r['surface_oracle'], None, 'RMSE'))
    pm = J('results/20261011_prior_map_cross_day/results.json')
    for key, lab in (('Mz', 'Drone map on other days — vibration'), ('Momega', 'Drone map on other days — bumpiness'), ('E_motor_J', 'Drone map on other days — motor energy')):
        r = pm[key]['rmse']; rows.append((lab, {b: r[b] for b in BB}, r['constant'], r['surface_oracle'], None, 'RMSE'))
    t1 = J('results/20261010_s3_front_camera/table1.json')['table1']
    for m, lab in (('Mz', 'vibration'), ('Momega', 'bumpiness'), ('E_motor_J', 'motor energy')):
        if all(f'{m}|{b}' in t1 for b in BB):
            rows.append((f'Paired patches, DRONE — {lab}', {b: t1[f'{m}|{b}']['whole']['uav'] for b in BB}, None, None, None, 'RMSE'))
            rows.append((f'Paired patches, FRONT camera — {lab}', {b: t1[f'{m}|{b}']['whole']['ugv'] for b in BB}, None, None, None, 'RMSE'))
    bp = J('results/20261012_battery_mp_training/paths_predicted.json')
    for key, lab in (('J1|E_batt_J', 'Battery energy per path, within s3'), ('J2|E_batt_J', 'Battery energy per path, other days')):
        r = bp[key]['mape']; rows.append((lab, {b: r[b] for b in BB}, r['constant'], r['surface_oracle'], None, 'error %'))
    kc = J('results/20261012_dino_token_clusters/results.json')
    for t in ('J1', 'J2'):
        rows.append((f'Appearance clusters (k = 8) + surface, {"within s3" if t == "J1" else "other days"} — vibration',
                     {b: kc[f'{b}|k8|{t}|Mz']['rmse_B'] for b in BB if f'{b}|k8|{t}|Mz' in kc}, None, kc[f'dinov2|k8|{t}|Mz']['rmse_A'], None, 'RMSE'))
    wf = whole_frame(); ri = raw_image()
    for key, lab in (('J1|Mz', 'WHOLE drone frame, within s3 — vibration'), ('J2|Mz', 'WHOLE drone frame, other days — vibration'),
                     ('J1|Momega', 'WHOLE drone frame, within s3 — bumpiness'), ('J2|Momega', 'WHOLE drone frame, other days — bumpiness')):
        r = wf[key]; rows.append((lab, r['rmse'], None, None, r, 'RMSE'))
    for key, lab in (('drone|J1|Mz', 'Own raw-image dataset, DRONE, within s3 — vibration'), ('drone|J1|Momega', 'Own raw-image dataset, DRONE, within s3 — bumpiness'),
                     ('drone|J3|Mz', 'Own raw-image dataset, DRONE, NEW FIELD — vibration'), ('drone|J3|Momega', 'Own raw-image dataset, DRONE, NEW FIELD — bumpiness'),
                     ('near|J1|Mz', 'Own raw-image dataset, FRONT 2–5 m, within s3 — vibration'), ('near|J3|Momega', 'Own raw-image dataset, FRONT 2–5 m, NEW FIELD — bumpiness')):
        r = ri[key]; rows.append((lab, r['rmse'], None, None, r, 'RMSE'))
    json.dump(dict(whole_frame=wf, raw_image=ri, table=[dict(test=a, rmse=b, constant=c, surface=d, unit=u) for a, b, c, d, _, u in rows]), open(OUT / 'comparison.json', 'w'), indent=1, default=float)
    wins = {b: 0 for b in BB}; proven = {b: 0 for b in BB}
    L = ['# ResNet18 vs DINOv2 vs DINOv3 — every test (REAL Jackal data)', '',
         'Lower is better. ★ = lowest of the three in that row. **Proven** = beats BOTH other models with 95 % CI excluding 0',
         '(paired tests only: whole frame and raw-image rows). Patch rows: ResNet18 fine-tuned (paper); DINO frozen + head.',
         'Whole-image rows: all three FROZEN + the same paper head (ResNet18 = ImageNet layer3 features).', '',
         '| test | guess | surface type | ResNet18 | DINOv2 | DINOv3 | proven best |', '|---|---|---|---|---|---|---|']
    f3 = lambda v: '–' if v is None else (f'{v:.1f}' if v > 5 else (f'{v:.4f}' if v < 0.1 else f'{v:.3f}'))
    for lab, r, c, s, pr, u in rows:
        best = min(r, key=r.get); wins[best] += 1; pb = pr['best'] if pr else None
        if pb:
            proven[pb] += 1
        L.append(f'| {lab} | {f3(c)} | {f3(s)} | ' + ' | '.join((('**' + f3(r[b]) + ' ★**') if b == best else f3(r.get(b))) for b in BB) + f" | {NAME[pb] if pb else ('–' if pr is None else 'none')} |")
    L += ['', f"Lowest error per row: " + ', '.join(f'{NAME[b]} {wins[b]}' for b in BB) + f" (of {len(rows)} rows). Proven best (paired CIs): "
          + ', '.join(f'{NAME[b]} {proven[b]}' for b in BB) + f" (of {sum(1 for r in rows if r[4])} paired rows).", '']
    L += ['## Paired differences (whole-image tests)', '', '| test | pair | Δ RMSE [95 % CI] | verdict |', '|---|---|---|---|']
    for name, res in (('whole frame', wf), ('raw-image', ri)):
        for k, r in res.items():
            for pair, d in r['diff'].items():
                L.append(f"| {name} {k} | {pair} | {d['point']:+.4f} [{d['ci'][0]:+.4f}, {d['ci'][1]:+.4f}] | {d['verdict']} |")
    (OUT / 'COMPARISON.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L[:len(rows) + 12]))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(13, 0.42 * len(rows) + 2), constrained_layout=True)
    M = np.array([[r[b] / min(r.values()) for b in BB] for _, r, *_ in rows])
    im = ax.imshow(M, cmap='Blues_r', vmin=1, vmax=1.4, aspect='auto')
    for i in range(len(rows)):
        for j, b in enumerate(BB):
            ax.text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', fontsize=9, color='white' if M[i, j] < 1.15 else 'black')
    ax.set_xticks(range(3)); ax.set_xticklabels([NAME[b] for b in BB]); ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.set_title('Error relative to the best model in each test (1.00 = best; lower is better)'); fig.colorbar(im, ax=ax, fraction=0.03)
    fig.savefig(OUT / 'comparison.png', dpi=90)


if __name__ == '__main__':
    main()
