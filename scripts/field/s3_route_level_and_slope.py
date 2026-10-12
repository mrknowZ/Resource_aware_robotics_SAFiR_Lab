#!/usr/bin/env python3
"""PROTOCOL.md Addendum F, parts 2 and 3 (REAL session-3 data). Light compute (numpy only, seconds).

Part 3, route-level model (the professor's input/output list): driven paths of the 885 paired patches are cut into
consecutive 10 m / 20 m chunks (per recording and stretch, consecutive labels; chunk ends at gaps > 2 m). Per chunk:
  measured: T (s), motor energy E (sum of non-overlapping 1.5 m patches = every 5th 0.3 m patch), mean Mz;
  predicted (pre-drive): T = length / mean commanded speed; E and Mz from OUT-OF-FOLD patch predictions (fused, drone),
  and baselines: length × training-fold mean energy per metre (image-free), surface oracle.
Part 2 (EXPLORATORY): ridge stacking on the paired folds — oracle(+slope) and fused(+slope) — 3 m slope features
from results/20261010_s3_geometry/{r1,r2}/patch_geometry.csv, |slope| > 30° set to missing (training-fold median).
Writes results/20261010_s3_route_level/{RESULTS.md, route_level.json}.
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FC = ROOT / 'results/20261010_s3_front_camera'; OUT = ROOT / 'results/20261010_s3_route_level'
LAB = ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05'
FALLBACK = {'transition', 'unannotated', ''}


def oof(run, metric, model='resnet18'):
    P = defaultdict(list); C = {}
    for f in glob.glob(str(FC / run / 'fold_*' / f'{model}_s*_ev' / 'predictions.json')):
        fold = Path(f).parent.parent.name
        for r in json.load(open(f)):
            P[r['patch_id']].append(r[model]); C[r['patch_id']] = (r['constant'], fold)
    return {k: float(np.mean(v)) for k, v in P.items()}, C


def boot_rmse_diff(err_a, err_b, blk, nb=5000, seed=0):
    rng = np.random.default_rng(seed); ub = np.unique(blk); mem = {b: np.flatnonzero(blk == b) for b in ub}; d = []
    for _ in range(nb):
        ix = np.concatenate([mem[b] for b in rng.choice(ub, len(ub))])
        d.append(np.sqrt(np.mean(err_a[ix] ** 2)) - np.sqrt(np.mean(err_b[ix] ** 2)))
    return float(np.sqrt(np.mean(err_a ** 2)) - np.sqrt(np.mean(err_b ** 2))), [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT], overwrite=overwrite)
    OUT.mkdir(parents=True, exist_ok=True)
    S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_pair_drone/dataset.json'))['samples']}
    lab = {}
    for ses in ('s3r1', 's3r2'):
        for r in csv.DictReader(open(LAB / f'{ses}_patch_1p5m.csv')):
            lab[f"{r['session']}_{r['run']}_{int(r['unit']):05d}"] = r
    res = {}; L = ['# Route-level predictions and exploratory drone slope (Addendum F, parts 2–3) — REAL data', '']
    # ---------------- part 3: chunks
    pf, cf = oof('pair_fused_E_motor_J', 'E_motor_J'); pd_, _ = oof('pair_drone_E_motor_J', 'E_motor_J')
    zf, cz = oof('pair_fused_Mz', 'Mz')
    ids = sorted(set(S) & set(pf) & set(zf))
    allS = list(S.values())
    def oracle_for(i, metric, C):
        fold = C[i][1]; tr = [s for s in allS if C.get(s['patch_id'], (0, None))[1] != fold]
        same = [s[metric] for s in tr if s['terrain'] == S[i]['terrain']]
        return float(np.mean(same)) if S[i]['terrain'] not in FALLBACK and same else C[i][0]
    orc_E = {i: oracle_for(i, 'E_motor_J', cf) for i in ids}; orc_Z = {i: oracle_for(i, 'Mz', cz) for i in ids}
    by_run = defaultdict(list)
    for i in ids:
        by_run[i.rsplit('_', 1)[0]].append(i)
    for L_m in (10.0, 20.0):
        rows = []
        for run, lst in by_run.items():
            lst = sorted(lst, key=lambda i: int(i.rsplit('_', 1)[1])); cur = []; start = None
            for i in lst:
                s0 = float(lab[i]['s0_m'])
                if cur and (s0 - float(lab[cur[-1]]['s0_m']) > 2.0):
                    cur = []
                if not cur:
                    start = s0
                cur.append(i)
                if s0 + 1.5 - start >= L_m:
                    nonov = cur[::5]                                   # non-overlapping 1.5 m patches
                    T = float(lab[cur[-1]]['t_end']) - float(lab[cur[0]]['t_start'])
                    vref = np.mean([float(lab[j].get('v_ref') or 'nan') for j in cur])
                    length = s0 + 1.5 - start
                    rows.append(dict(run=run, block=S[cur[0]]['run_id'], fold=cf[cur[0]][1], length=length, T=T,
                                     T_pred=length / vref if np.isfinite(vref) and vref > 0.1 else np.nan,
                                     E=sum(float(lab[j]['E_motor_J']) for j in nonov),
                                     E_fused=sum(pf[j] for j in nonov), E_drone=sum(pd_[j] for j in nonov),
                                     E_oracle=sum(orc_E[j] for j in nonov), E_const=sum(cf[j][0] for j in nonov),
                                     Mz=float(np.mean([S[j]['Mz'] for j in cur])), Mz_fused=float(np.mean([zf[j] for j in cur])),
                                     Mz_oracle=float(np.mean([orc_Z[j] for j in cur])), Mz_const=float(np.mean([cz[j][0] for j in cur]))))
                    cur = []
        R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
        blk = R['block']; tag = f'{int(L_m)} m'
        def cmp(pred, base, true):
            return boot_rmse_diff(R[pred] - R[true], R[base] - R[true], blk)
        rmse = lambda k, t: float(np.sqrt(np.nanmean((R[k] - R[t]) ** 2)))
        ok = np.isfinite(R['T_pred'])
        res[f'chunks_{tag}'] = dict(n=len(rows), blocks=int(len(np.unique(blk))),
            energy=dict(measured_mean_J=float(R['E'].mean()), rmse={k: rmse(k, 'E') for k in ('E_fused', 'E_drone', 'E_oracle', 'E_const')},
                        fused_minus_oracle=cmp('E_fused', 'E_oracle', 'E'), fused_minus_const=cmp('E_fused', 'E_const', 'E'),
                        mape_fused_pct=float(np.mean(np.abs(R['E_fused'] - R['E']) / R['E']) * 100), mape_const_pct=float(np.mean(np.abs(R['E_const'] - R['E']) / R['E']) * 100)),
            vibration=dict(rmse={k: rmse(k, 'Mz') for k in ('Mz_fused', 'Mz_oracle', 'Mz_const')}, fused_minus_oracle=cmp('Mz_fused', 'Mz_oracle', 'Mz')),
            time=dict(rmse_s=float(np.sqrt(np.mean((R['T_pred'][ok] - R['T'][ok]) ** 2))), mean_T_s=float(R['T'][ok].mean()),
                      mape_pct=float(np.mean(np.abs(R['T_pred'][ok] - R['T'][ok]) / R['T'][ok]) * 100)))
        e = res[f'chunks_{tag}']['energy']; v = res[f'chunks_{tag}']['vibration']; t = res[f'chunks_{tag}']['time']
        L += [f'## Route chunks of {tag} — n = {len(rows)} chunks in {res[f"chunks_{tag}"]["blocks"]} blocks (out-of-fold patch predictions)', '',
              '| output | measured mean | RMSE fused model | RMSE drone model | RMSE surface oracle | RMSE image-free | fused − oracle [CI] |', '|---|---|---|---|---|---|---|',
              f"| Energy E (J) | {e['measured_mean_J']:.0f} | {e['rmse']['E_fused']:.0f} | {e['rmse']['E_drone']:.0f} | {e['rmse']['E_oracle']:.0f} | {e['rmse']['E_const']:.0f} | "
              f"{e['fused_minus_oracle'][0]:+.0f} [{e['fused_minus_oracle'][1][0]:+.0f}, {e['fused_minus_oracle'][1][1]:+.0f}] |",
              f"| Vibration Mz (mean) | {R['Mz'].mean():.3f} | {v['rmse']['Mz_fused']:.3f} | – | {v['rmse']['Mz_oracle']:.3f} | {v['rmse']['Mz_const']:.3f} | "
              f"{v['fused_minus_oracle'][0]:+.3f} [{v['fused_minus_oracle'][1][0]:+.3f}, {v['fused_minus_oracle'][1][1]:+.3f}] |",
              f"| Time T (s), length / commanded speed | {t['mean_T_s']:.1f} | – | – | – | {t['rmse_s']:.2f} (MAPE {t['mape_pct']:.1f} %) | – |", '',
              f"Energy MAPE: fused {e['mape_fused_pct']:.1f} %, image-free {e['mape_const_pct']:.1f} %.", '']
    # ---------------- part 2: exploratory slope
    geo = {}
    for r_ in ('r1', 'r2'):
        for r in csv.DictReader(open(ROOT / f'results/20261010_s3_geometry/{r_}/patch_geometry.csv')):
            g = [r.get(k) for k in ('slope_along_deg_3m', 'slope_cross_deg_3m', 'rough_m_3m')]
            geo[r['patch_id']] = [float(x) if x not in (None, '') else np.nan for x in g]
    L += ['## EXPLORATORY — does the drone slope add information? (ridge stacking, paired folds, 3 m slope features)', '',
          '| target | base | RMSE base | RMSE base + slope | difference [CI] |', '|---|---|---|---|---|']
    for metric in ('Mz', 'Momega', 'E_motor_J'):
        pf_, cf_ = oof(f'pair_fused_{metric}', metric); ii = sorted(set(S) & set(pf_))
        y = np.array([S[i][metric] for i in ii]); fold = np.array([cf_[i][1] for i in ii]); blk = np.array([S[i]['run_id'] for i in ii])
        orc = np.array([oracle_for(i, metric, cf_) for i in ii]); fus = np.array([pf_[i] for i in ii])
        G = np.array([geo.get(i, [np.nan] * 3) for i in ii], float); G[np.abs(G[:, 0]) > 30, 0] = np.nan; G[np.abs(G[:, 1]) > 30, 1] = np.nan
        for name, base in (('surface oracle', orc), ('fused model', fus)):
            pred_b = np.zeros(len(y)); pred_s = np.zeros(len(y))
            for f in np.unique(fold):
                te = fold == f; tr = ~te
                Xg = G.copy(); med = np.nanmedian(G[tr], 0)
                for c in range(3):
                    Xg[np.isnan(Xg[:, c]), c] = med[c]
                for X, out in ((base[:, None], pred_b), (np.c_[base, Xg], pred_s)):
                    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; Xs = (X - mu) / sd
                    A = np.c_[np.ones(tr.sum()), Xs[tr]]; w = np.linalg.solve(A.T @ A + np.diag([0] + [1.0] * Xs.shape[1]), A.T @ y[tr])
                    out[te] = np.c_[np.ones(te.sum()), Xs[te]] @ w
            dpt, ci = boot_rmse_diff(pred_s - y, pred_b - y, blk)
            res[f'slope|{metric}|{name}'] = dict(rmse_base=float(np.sqrt(np.mean((pred_b - y) ** 2))), rmse_slope=float(np.sqrt(np.mean((pred_s - y) ** 2))), diff=dpt, ci=ci)
            f_ = (lambda v: f'{v:.1f}') if metric == 'E_motor_J' else (lambda v: f'{v:.4f}')
            L.append(f"| {metric} | {name} | {f_(res[f'slope|{metric}|{name}']['rmse_base'])} | {f_(res[f'slope|{metric}|{name}']['rmse_slope'])} | {f_(dpt)} [{f_(ci[0])}, {f_(ci[1])}] |")
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(OUT / 'route_level.json', 'w'), indent=1)
    print('\n'.join(L))


if __name__ == '__main__':
    main()
