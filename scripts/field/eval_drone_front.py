#!/usr/bin/env python3
"""ResNet18 (paper protocol) on drone vs front patches of the SAME 887 spots, front re-cut with the depth-measured mount.
REAL data, light (numpy). Reads results/20261012_SAFIR_dataset/resnet18_drone_front/<view>_<metric>/fold_*/resnet18_s*_ev/
predictions.json (seeds averaged). Baselines from each fold's training samples: constant, surface type. Paired cluster
bootstrap over site_id (5000): RMSE(front) − RMSE(drone) (> 0 = drone better) and the paper's 100·(front − drone)/front.
Per surface and whole. Old-mount numbers (results/20261010_s3_front_camera/table1.json) shown for comparison.
Writes RESULTS.md, results.json, drone_vs_front.png in that folder.
"""
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; O = ROOT / 'results/20261012_SAFIR_dataset/resnet18_drone_front'
D = ROOT / 'datasets/20261012_SAFIR_dataset/patches'; FOLDS = ROOT / 'results/20261008_jackal_s3_drone_patches/folds_pair_blocks5.json'
METRICS = (('Mz', 'vibration Mz'), ('Momega', 'bumpiness Mω'), ('E_batt_J', 'Mp battery energy (J)'), ('E_motor_J', 'motor energy (J)'))


def preds(run):
    acc = {}
    for f in glob.glob(str(O / run / 'fold_*' / 'resnet18_s*_ev' / 'predictions.json')):
        for r in json.load(open(f)):
            acc.setdefault(r['patch_id'], [r['target'], []])[1].append(r['resnet18'])
    return {k: (v[0], float(np.mean(v[1]))) for k, v in acc.items()}


def boot(y, a, b, cl, nb=5000, seed=0):
    rng = np.random.default_rng(seed); uc = np.unique(cl); mem = {c: np.flatnonzero(cl == c) for c in uc}
    rm = lambda p, ix: np.sqrt(np.mean((p[ix] - y[ix]) ** 2)); d, pc = [], []
    for _ in range(nb):
        ix = np.concatenate([mem[c] for c in rng.choice(uc, len(uc))]); x = rm(a, ix) - rm(b, ix); d.append(x); pc.append(100 * x / rm(a, ix))
    al = np.arange(len(y)); pt = rm(a, al) - rm(b, al)
    return dict(delta=float(pt), ci=[float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], pct=float(100 * pt / rm(a, al)),
                pct_ci=[float(np.percentile(pc, 2.5)), float(np.percentile(pc, 97.5))])


def main():
    S = {s['patch_id']: s for s in json.load(open(D / 'pair_drone/dataset.json'))['samples']}; folds = json.load(open(FOLDS))
    old = json.load(open(ROOT / 'results/20261010_s3_front_camera/table1.json'))['table1']
    res = {}; L = ['# ResNet18 like the paper: drone vs front camera, same 887 spots (REAL Jackal, session 3)', '',
                   'Front patches re-cut with the depth-measured mount (0.452 m, 3.7° up). Paper protocol: fine-tuned ResNet18,',
                   '256 px, batch 256, lr 5e-5, 100 epochs, 3 seeds, 5 spatial folds. Δ = RMSE(front) − RMSE(drone): > 0 = drone better.', '']
    rows_fig = []
    for m, lab in METRICS:
        pu, pg = preds(f'drone_{m}'), preds(f'front_{m}'); ids = sorted(set(pu) & set(pg))
        if not ids:
            continue
        y = np.array([pu[i][0] for i in ids]); a = np.array([pg[i][1] for i in ids]); b = np.array([pu[i][1] for i in ids])
        cl = np.array([S[i]['site_id'] for i in ids]); ter = np.array([S[i]['terrain'] for i in ids])
        const = np.zeros(len(ids)); orc = np.zeros(len(ids))
        for fd in folds:
            tr = [s for s in S.values() if s[fd['field']] not in set(fd['test'])]; ytr = np.array([s[m] for s in tr]); ttr = np.array([s['terrain'] for s in tr])
            for k, i in enumerate(ids):
                if S[i][fd['field']] in fd['test']:
                    const[k] = ytr.mean(); orc[k] = ytr[ttr == ter[k]].mean() if (ttr == ter[k]).any() and ter[k] != 'transition' else ytr.mean()
        rm = lambda p, msk: float(np.sqrt(np.mean((p[msk] - y[msk]) ** 2)))
        fm = (lambda v: f'{v:.4f}') if m == 'Momega' else ((lambda v: f'{v:.1f}') if m.startswith('E_') else (lambda v: f'{v:.3f}'))
        L += [f'## {lab} (n = {len(ids)})', '', '| subset | n | guess | surface type | DRONE | FRONT | front − drone [95 % CI] | paper % [CI] | verdict | old mount: drone / front |',
              '|---|---|---|---|---|---|---|---|---|---|']
        res[m] = {}
        for sub in ['whole'] + sorted(set(ter)):
            msk = np.ones(len(ids), bool) if sub == 'whole' else ter == sub
            if msk.sum() < 20:
                continue
            bt = boot(y[msk], a[msk], b[msk], cl[msk]); v = 'drone better' if bt['ci'][0] > 0 else ('front better' if bt['ci'][1] < 0 else 'no reliable difference')
            o = old.get(f'{m}|resnet18', {}).get(sub)
            res[m][sub] = dict(n=int(msk.sum()), guess=rm(const, msk), surface=rm(orc, msk), drone=rm(b, msk), front=rm(a, msk), **bt, verdict=v)
            L.append(f"| {sub} | {int(msk.sum())} | {fm(rm(const, msk))} | {fm(rm(orc, msk))} | {fm(rm(b, msk))} | {fm(rm(a, msk))} | {fm(bt['delta'])} [{fm(bt['ci'][0])}, {fm(bt['ci'][1])}] | "
                     f"{bt['pct']:+.1f} % [{bt['pct_ci'][0]:+.1f}, {bt['pct_ci'][1]:+.1f}] | {v} | " + (f"{fm(o['uav'])} / {fm(o['ugv'])}" if o else '–') + ' |')
        L.append(''); rows_fig.append((lab, res[m]['whole']))
    json.dump(res, open(O / 'results.json', 'w'), indent=1)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, len(rows_fig), figsize=(5 * len(rows_fig), 4.5), constrained_layout=True)
    for a_, (lab, r) in zip(np.atleast_1d(ax), rows_fig):
        vals = [r['guess'], r['surface'], r['drone'], r['front']]; a_.bar(range(4), vals, color=['#bbbbbb', '#555555', '#2f6fb2', '#d9822b'])
        for i, v_ in enumerate(vals):
            a_.text(i, v_, f'{v_:.3g}', ha='center', va='bottom', fontsize=9)
        a_.set_xticks(range(4)); a_.set_xticklabels(['guess', 'surface', 'drone', 'front'], fontsize=9); a_.set_title(f"{lab}\n{r['verdict']} ({r['pct']:+.1f} %)", fontsize=10)
    fig.suptitle('ResNet18 (paper protocol): error on the same 887 spots — lower is better'); fig.savefig(O / 'drone_vs_front.png', dpi=90)
    (O / 'RESULTS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
