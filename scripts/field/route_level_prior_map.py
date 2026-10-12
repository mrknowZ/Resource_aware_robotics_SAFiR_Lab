#!/usr/bin/env python3
"""Route-level outcomes with the drone PRIOR MAP (Addendum I, route part). REAL data; light (numpy).

The professor's model at route level: before driving, the s3 drone map (7 Oct) + the reference route → time T,
motor energy E and mean vibration Mz for routes driven on OTHER days (s1 26 Sep, s2 4 Oct).
- Chunks: consecutive test patches of one recording and stretch (0.3 m spacing; a gap > 2 m ends a chunk), cut into
  10 m and 20 m pieces.
- Measured: T = t_end(last) − t_start(first); E = sum of NON-overlapping 1.5 m patches (every 5th); Mz = mean.
- Predicted, pre-drive:
  - T = length / mean commanded speed v_ref;
  - E and Mz from the model's patch predictions (seeds averaged) on the same non-overlapping / all patches.
- Baselines: constant (s3 mean per patch), surface oracle (s3 mean per surface).
- Statistics: bootstrap over 10 m stretches (5000); RMSE and MAPE.
Writes results/20261011_prior_map_cross_day/ROUTE_LEVEL.md and route_level.json.
Usage: route_level_prior_map.py [--model resnet18]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import csv
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261011_prior_map_cross_day'
LAB = {'s1': ROOT / 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv',
       's2': ROOT / 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv'}


def preds(model, metric):
    P = {}
    for f in glob.glob(str(O / f'{model}_{metric}' / 'fold_0_*' / f'{model}_s*_ev' / 'predictions.json')):
        for r in json.load(open(f)):
            P.setdefault(r['patch_id'], []).append(r[model])
    return {k: float(np.mean(v)) for k, v in P.items()}


def boot(ea, eb, blk, nb=5000, seed=0):
    rng = np.random.default_rng(seed); ub = np.unique(blk); mem = {b: np.flatnonzero(blk == b) for b in ub}; d = []
    for _ in range(nb):
        ix = np.concatenate([mem[b] for b in rng.choice(ub, len(ub))]); d.append(np.sqrt(np.mean(ea[ix] ** 2)) - np.sqrt(np.mean(eb[ix] ** 2)))
    pt = float(np.sqrt(np.mean(ea ** 2)) - np.sqrt(np.mean(eb ** 2))); ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    return dict(point=pt, ci=ci, verdict='PASS' if ci[1] < 0 else ('FAIL' if ci[0] > 0 else 'INCONCLUSIVE'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--model', default='resnet18'); add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([O / f'ROUTE_LEVEL_{a.model}.md', O / f'route_level_{a.model}.json'], overwrite=a.overwrite)
    S = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261011_prior_map_v5/dataset.json'))['samples']}
    tr = [s for s in S.values() if s['session'] == 's3']
    cE = np.mean([s['E_motor_J'] for s in tr]); cZ = np.mean([s['Mz'] for s in tr])
    oE = {t: np.mean([s['E_motor_J'] for s in tr if s['terrain'] == t]) for t in ('asphalt', 'grass')}
    oZ = {t: np.mean([s['Mz'] for s in tr if s['terrain'] == t]) for t in ('asphalt', 'grass')}
    PE, PZ = preds(a.model, 'E_motor_J'), preds(a.model, 'Mz')
    ratio = float(np.median([s['v_wheel'] / s['v_ref'] for s in tr if s.get('v_ref', 0) > 0.1]))   # learned on s3 only
    res = {}; L = [f'# Route-level outcomes from the drone prior map — model {a.model} (REAL, Addendum I)', '',
                   'Train s3 (map flown 7 Oct) → routes driven 26 Sep (s1, asphalt) and 4 Oct (s2, grass) on the same ground.', '']
    for Lm in (10.0, 20.0):
        rows = []
        for ses, f in LAB.items():
            lab = [r for r in csv.DictReader(open(f)) if r['kind'] == 'motion']
            by = {}
            for r in lab:
                pid = f"{r['session']}_{r['run']}_{int(r['unit']):05d}"
                if pid in S and pid in PE and pid in PZ:
                    by.setdefault(r['run'], []).append((float(r['s0_m']), pid, r))
            for run, v in by.items():
                v.sort(); cur = []
                for k, (s0, pid, r) in enumerate(v + [(1e9, None, None)]):
                    if cur and (pid is None or s0 - cur[-1][0] > 2.0 or s0 - cur[0][0] >= Lm):
                        if cur[-1][0] - cur[0][0] + 1.5 >= 0.9 * Lm:
                            ids = [c[1] for c in cur]; non = ids[::5]; rr = [c[2] for c in cur]; terr = S[ids[0]]['terrain']
                            length = cur[-1][0] - cur[0][0] + 1.5; vref = np.nanmean([float(x['v_ref'] or 'nan') for x in rr])
                            rows.append(dict(ses=ses, blk=S[ids[0]]['site_id'], length=length, T=float(rr[-1]['t_end']) - float(rr[0]['t_start']),
                                             T_pred=length / vref if vref > 0.1 else np.nan, T_pred_r=length / (ratio * vref) if vref > 0.1 else np.nan, t0=float(rr[0]['t_start']), E=sum(S[i]['E_motor_J'] for i in non),
                                             E_model=sum(PE[i] for i in non), E_const=cE * len(non), E_oracle=oE[terr] * len(non),
                                             Mz=float(np.mean([S[i]['Mz'] for i in ids])), Mz_model=float(np.mean([PZ[i] for i in ids])),
                                             Mz_const=cZ, Mz_oracle=oZ[terr]))
                        cur = []
                    if pid is not None:
                        cur.append((s0, pid, r))
        R = {k: np.array([r[k] for r in rows]) for k in rows[0]}; blk = R['blk']; tag = f'{int(Lm)} m'
        rm = lambda k, t: float(np.sqrt(np.nanmean((R[k] - R[t]) ** 2))); mape = lambda k, t: float(np.nanmean(np.abs(R[k] - R[t]) / R[t]) * 100)
        ok = np.isfinite(R['T_pred'])
        r_ = dict(n=len(rows), n_s1=int((R['ses'] == 's1').sum()), n_s2=int((R['ses'] == 's2').sum()),
                  energy=dict(mean=float(R['E'].mean()), rmse={k: rm(k, 'E') for k in ('E_model', 'E_const', 'E_oracle')},
                              mape={k: mape(k, 'E') for k in ('E_model', 'E_const', 'E_oracle')},
                              model_vs_const=boot(R['E_model'] - R['E'], R['E_const'] - R['E'], blk), model_vs_oracle=boot(R['E_model'] - R['E'], R['E_oracle'] - R['E'], blk)),
                  vibration=dict(mean=float(R['Mz'].mean()), rmse={k: rm(k, 'Mz') for k in ('Mz_model', 'Mz_const', 'Mz_oracle')},
                                 model_vs_const=boot(R['Mz_model'] - R['Mz'], R['Mz_const'] - R['Mz'], blk), model_vs_oracle=boot(R['Mz_model'] - R['Mz'], R['Mz_oracle'] - R['Mz'], blk)),
                  time=dict(mean=float(R['T'][ok].mean()), rmse=float(np.sqrt(np.mean((R['T_pred'][ok] - R['T'][ok]) ** 2))),
                            mape=float(np.mean(np.abs(R['T_pred'][ok] - R['T'][ok]) / R['T'][ok]) * 100), bias=float(np.mean(R['T_pred'][ok] - R['T'][ok]))))
        r_['time_speed_ratio'] = dict(ratio_learned_on_s3=ratio, rmse=float(np.sqrt(np.mean((R['T_pred_r'][ok] - R['T'][ok]) ** 2))),
                                      mape=float(np.mean(np.abs(R['T_pred_r'][ok] - R['T'][ok]) / R['T'][ok]) * 100), bias=float(np.mean(R['T_pred_r'][ok] - R['T'][ok])))
        # EXPLORATORY day calibration: the first 2 chunks driven each day give the day's energy scale (measured / predicted);
        # evaluated on the LATER chunks only, against the uncalibrated model on the same chunks
        later = np.zeros(len(rows), bool); Ecal = np.full(len(rows), np.nan)
        for ses in ('s1', 's2'):
            ix = np.flatnonzero(R['ses'] == ses); ix = ix[np.argsort(R['t0'][ix])]
            if len(ix) < 4:
                continue
            k = R['E'][ix[:2]].sum() / R['E_model'][ix[:2]].sum(); later[ix[2:]] = True; Ecal[ix[2:]] = R['E_model'][ix[2:]] * k
        if later.sum() >= 4:
            E_, M_, C_ = R['E'][later], R['E_model'][later], Ecal[later]
            r_['energy_day_calibrated_EXPLORATORY'] = dict(n=int(later.sum()), mape_uncal=float(np.mean(np.abs(M_ - E_) / E_) * 100),
                                                           mape_cal=float(np.mean(np.abs(C_ - E_) / E_) * 100),
                                                           cal_vs_uncal=boot(C_ - E_, M_ - E_, blk[later]))
        res[tag] = r_; e, v, t = r_['energy'], r_['vibration'], r_['time']
        f3 = lambda d: f"{d['point']:+.3f} [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}] {d['verdict']}"; f0 = lambda d: f"{d['point']:+.0f} [{d['ci'][0]:+.0f}, {d['ci'][1]:+.0f}] {d['verdict']}"
        L += [f'## {tag} chunks — n = {r_["n"]} (s1 {r_["n_s1"]}, s2 {r_["n_s2"]})', '',
              '| output | measured mean | RMSE model | RMSE constant | RMSE surface oracle | model − constant | model − oracle |', '|---|---|---|---|---|---|---|',
              f"| Energy E (J) | {e['mean']:.0f} | {e['rmse']['E_model']:.0f} (MAPE {e['mape']['E_model']:.1f} %) | {e['rmse']['E_const']:.0f} ({e['mape']['E_const']:.1f} %) | "
              f"{e['rmse']['E_oracle']:.0f} ({e['mape']['E_oracle']:.1f} %) | {f0(e['model_vs_const'])} | {f0(e['model_vs_oracle'])} |",
              f"| Mean vibration Mz | {v['mean']:.3f} | {v['rmse']['Mz_model']:.3f} | {v['rmse']['Mz_const']:.3f} | {v['rmse']['Mz_oracle']:.3f} | {f3(v['model_vs_const'])} | {f3(v['model_vs_oracle'])} |",
              f"| Time T (s) = length / commanded speed | {t['mean']:.1f} | {t['rmse']:.2f} (MAPE {t['mape']:.1f} %, bias {t['bias']:+.2f} s) | – | – | – | – |",
              f"| Time T (s) = length / (speed ratio × commanded), ratio {r_['time_speed_ratio']['ratio_learned_on_s3']:.3f} learned on s3 | {t['mean']:.1f} | "
              f"{r_['time_speed_ratio']['rmse']:.2f} (MAPE {r_['time_speed_ratio']['mape']:.1f} %, bias {r_['time_speed_ratio']['bias']:+.2f} s) | – | – | – | – |", '']
        dc = r_.get('energy_day_calibrated_EXPLORATORY')
        if dc:
            L += [f"EXPLORATORY day calibration (first 2 chunks of each day set the energy scale; later {dc['n']} chunks): energy MAPE "
                  f"{dc['mape_uncal']:.1f} % → {dc['mape_cal']:.1f} %; RMSE difference {dc['cal_vs_uncal']['point']:+.0f} J "
                  f"[{dc['cal_vs_uncal']['ci'][0]:+.0f}, {dc['cal_vs_uncal']['ci'][1]:+.0f}] {dc['cal_vs_uncal']['verdict']}.", '']
    (O / f'ROUTE_LEVEL_{a.model}.md').write_text('\n'.join(L) + '\n'); json.dump(res, open(O / f'route_level_{a.model}.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
