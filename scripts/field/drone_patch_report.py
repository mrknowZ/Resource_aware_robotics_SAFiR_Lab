#!/usr/bin/env python3
"""Gate report for a finished paper_protocol_cv.py run on a REAL drone-patch dataset (results/20261008_jackal_s3_drone_patches/PROTOCOL.md).

Per sample: model predictions averaged over seeds; constant = the fold's own constant (from predictions.json);
surface ORACLE = mean label of the sample's surface over every NON-test sample of the fold (training + validation,
slightly more data than the models' training split: conservative for the models), falling back to the constant
for 'transition' / 'unannotated' / a surface absent from the fold's non-test samples.
Cluster bootstrap by block (run_id), paired: RMSE(model) − RMSE(constant), RMSE(model) − RMSE(oracle),
RMSE(dinov2|dinov3) − RMSE(resnet18). Gates G1/G2 as preregistered. Also per-surface RMSE and label statistics.

Usage: drone_patch_report.py EVAL_DIR DATASET_JSON --metric Mz [--n-boot 5000]
Writes EVAL_DIR/gate_report.json and EVAL_DIR/GATE_REPORT.md.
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
from collections import defaultdict
from pathlib import Path

import numpy as np

MODELS = ('resnet18', 'dinov2', 'dinov3')
FALLBACK = {'transition', 'unannotated', '', None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('eval_dir', type=Path); ap.add_argument('dataset', type=Path)
    ap.add_argument('--metric', required=True); ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--partial', action='store_true', help='folds test only part of the data (e.g. train R1, test R2): '
                    'report on the tested samples; oracle means come from every untested sample')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.eval_dir / 'gate_report.json', a.eval_dir / 'GATE_REPORT.md'], overwrite=a.overwrite)
    D = json.load(open(a.dataset)); S = {s['patch_id']: s for s in D['samples']}
    preds = defaultdict(dict); const = {}; fold_of = {}
    for f in sorted(glob.glob(str(a.eval_dir / 'fold_*' / '*_ev' / 'predictions.json'))):
        fold = Path(f).parent.parent.name; model = Path(f).parent.name.rsplit('_s', 1)[0]
        for r in json.load(open(f)):
            pid = r['patch_id']
            preds[pid].setdefault(model, []).append(r[model]); const[pid] = r['constant']; fold_of[pid] = fold
            if not np.isclose(r['target'], S[pid][a.metric]):
                raise SystemExit(f'target mismatch {pid}')
    ids = sorted(preds)
    if set(ids) != set(S) and not a.partial:
        raise SystemExit(f'coverage: {len(ids)} predicted vs {len(S)} samples')
    models = [m for m in MODELS if all(m in preds[i] for i in ids)]
    y = np.array([S[i][a.metric] for i in ids]); blk = np.array([S[i]['run_id'] for i in ids])
    surf = np.array([S[i]['terrain'] for i in ids]); fo = np.array([fold_of[i] for i in ids])
    P = {m: np.array([np.mean(preds[i][m]) for i in ids]) for m in models}
    P['constant'] = np.array([const[i] for i in ids])
    orc = P['constant'].copy()
    allS = list(S.values()); ya = np.array([s[a.metric] for s in allS]); sa = np.array([s['terrain'] for s in allS])
    pa = np.array([s['patch_id'] for s in allS])
    for fold in np.unique(fo):
        te = fo == fold; tr = ~np.isin(pa, np.array(ids)[te])        # every sample not tested in this fold
        means = {t: ya[tr & (sa == t)].mean() for t in np.unique(sa[tr]) if t not in FALLBACK}
        for k in np.flatnonzero(te):
            if surf[k] in means:
                orc[k] = means[surf[k]]
    P['oracle'] = orc
    names = list(P)
    rmse = lambda p, idx: float(np.sqrt(np.mean((p[idx] - y[idx]) ** 2)))
    allidx = np.arange(len(y)); ub = np.unique(blk); members = {b: np.flatnonzero(blk == b) for b in ub}
    rng = np.random.default_rng(0)
    boots = defaultdict(list)
    pairs = [(m, 'constant') for m in models + ['oracle']] + [(m, 'oracle') for m in models] + \
            [(m, 'resnet18') for m in models if m != 'resnet18' and 'resnet18' in models]
    for _ in range(a.n_boot):
        idx = np.concatenate([members[b] for b in rng.choice(ub, len(ub))])
        r = {n: rmse(P[n], idx) for n in names}
        for x, z in pairs:
            boots[(x, z)].append(r[x] - r[z])
    out = dict(metric=a.metric, n=len(y), n_blocks=len(ub), label_mean=float(y.mean()), label_sd=float(y.std()),
               rmse={n: rmse(P[n], allidx) for n in names},
               spearman={n: float(np.corrcoef(np.argsort(np.argsort(P[n])), np.argsort(np.argsort(y)))[0, 1])
                         if np.ptp(P[n]) > 0 else None for n in names},
               diffs={f'{x} - {z}': dict(point=rmse(P[x], allidx) - rmse(P[z], allidx),
                                         ci95=[float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))])
                      for (x, z), v in boots.items()},
               per_surface={s: dict(n=int((surf == s).sum()), label_mean=float(y[surf == s].mean()),
                                    **{n: rmse(P[n], np.flatnonzero(surf == s)) for n in names})
                            for s in np.unique(surf)})
    g = {}
    for m in models:
        d1, d2 = out['diffs'][f'{m} - constant'], out['diffs'][f'{m} - oracle']
        g[m] = dict(G1_beats_constant=d1['ci95'][1] < 0, G2_beats_oracle=d2['ci95'][1] < 0)
    out['gates'] = g
    (a.eval_dir / 'gate_report.json').write_text(json.dumps(out, indent=1))
    L = [f'# Gate report — {a.metric} ({len(y)} REAL patches, {len(ub)} blocks)', '',
         f'Label mean {y.mean():.3f}, sd {y.std():.3f}. Cluster bootstrap by block, {a.n_boot} resamples, paired.', '',
         '| predictor | RMSE | Spearman |', '|---|---|---|']
    L += [f"| {n} | {out['rmse'][n]:.4f} | {out['spearman'][n] if out['spearman'][n] is None else round(out['spearman'][n], 3)} |" for n in names]
    L += ['', '| difference (RMSE) | point | 95 % CI |', '|---|---|---|']
    L += [f"| {k} | {v['point']:+.4f} | [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] |" for k, v in out['diffs'].items()]
    L += ['', '| model | G1 beats constant | G2 beats surface oracle |', '|---|---|---|']
    L += [f"| {m} | {'PASS' if v['G1_beats_constant'] else 'FAIL'} | {'PASS' if v['G2_beats_oracle'] else 'FAIL'} |" for m, v in g.items()]
    L += ['', '| surface | n | label mean | ' + ' | '.join(names) + ' |', '|---' * (3 + len(names)) + '|']
    L += [f"| {s} | {v['n']} | {v['label_mean']:.3f} | " + ' | '.join(f"{v[n]:.3f}" for n in names) + ' |'
          for s, v in out['per_surface'].items()]
    (a.eval_dir / 'GATE_REPORT.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
