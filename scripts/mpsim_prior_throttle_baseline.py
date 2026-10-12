#!/usr/bin/env python3
"""Score Mp_sim (SIMULATOR PROXY, never measured Mp) models against a prior-throttle baseline (W6, 2026-10-02).

  mpsim_prior_throttle_baseline.py --eval DIR [DIR ...] --dataset DATASET_JSON --imports IMPORTS_JSON [...]
        --out DIR [--surfaces surface_labels.json] [--prior-s 5] [--n-boot 5000]

Why: Mp_sim = commanded tractive energy over the label window (throttle * speed * dt, Husky1/control.txt). W2 showed it
follows the PI speed controller (Spearman with the mean throttle of the 5 s BEFORE the window 0.72-0.99), not the patch.
An image model can beat the training-mean constant just by recognising the location/slope that sets the controller
state. So model skill counts only if it beats a baseline that knows the controller state but not the image.

Baseline (fixed before any Mp_sim model result was read): per sample, prior = mean of max(throttle, 0) over
[t - alpha - prior_s, t - alpha) from the sample's own capture control log (same definition as W2's
results/.../datasets/mpsim_profile.py). Per fold of the evaluation (folds.json of paper_protocol_cv.py), an ordinary
least-squares line Mp_sim ~ a + b * prior is fitted on the fold's TRAINING groups (train + val keys; never test) and
predicts the fold's test samples. A sample with no control ticks in its prior window gets the fold's training mean
(counted and reported).

Reported per eval dir, model (seeds averaged per sample) and row (whole, location, surface), with 95 % cluster-bootstrap
CIs by run: RMSE model, RMSE prior baseline, RMSE constant, model - prior, model - constant, prior - constant.
Model skill on Mp_sim = (model - prior) CI entirely below 0.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bootstrap_eval import MODELS, collect  # noqa: E402


def rmse(p, a):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(a)) ** 2)))


def prior_throttle(samples, captures, prior_s):
    cache, out = {}, {}
    for s in samples:
        cap = captures[s['run_id']]
        if cap not in cache:
            c = np.loadtxt(Path(cap) / 'Husky1/control.txt', comments='#', ndmin=2)
            cache[cap] = c
        c = cache[cap]
        t0 = float(s['t']) - float(s['alpha_s'])
        m = (c[:, 0] >= t0 - prior_s) & (c[:, 0] < t0)
        out[s['patch_id']] = float(np.clip(c[m, 9], 0, None).mean()) if m.any() else float('nan')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--eval', type=Path, nargs='+', required=True, help='paper_protocol_cv.py work dirs (Mp_sim)')
    ap.add_argument('--dataset', type=Path, required=True)
    ap.add_argument('--imports', type=Path, nargs='+', required=True, help='imports.json files: run_id -> capture')
    ap.add_argument('--surfaces', type=Path, default=None)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--prior-s', type=float, default=5.0)
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--seed', type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)

    data = json.loads(a.dataset.read_text())
    samples = {s['patch_id']: s for s in data['samples']}
    captures = {}
    for f in a.imports:
        captures.update({i['run_id']: i['capture'] for i in json.loads(f.read_text())})
    missing = sorted({s['run_id'] for s in samples.values()} - set(captures))
    if missing:
        sys.exit(f'no capture for runs {missing}')
    prior = prior_throttle(samples.values(), captures, a.prior_s)
    surf = {}
    if a.surfaces:
        surf = {k: v['surface'] for k, v in json.loads(a.surfaces.read_text())['labels'].items()}

    report = {'what': 'Mp_sim (simulator commanded-energy proxy, NOT measured Mp) vs prior-throttle baseline',
              'dataset': str(a.dataset), 'prior_s': a.prior_s, 'n_boot': a.n_boot, 'evals': {}}
    lines = ['# Mp_sim (simulator proxy) — models vs the prior-throttle baseline', '',
             f'Prior throttle = mean max(throttle,0) over the {a.prior_s:g} s before each label window '
             '(Husky1/control.txt); linear fit per fold on the training groups only. Cluster bootstrap by run, '
             f'{a.n_boot} resamples, paired. Skill on Mp_sim requires (model − prior) CI below 0.', '']
    for ev in a.eval:
        folds = json.loads((ev / 'folds.json').read_text())
        gf = folds[0]['group_field']
        run_of = {p: s['run_id'] for p, s in samples.items()}
        P = collect(ev, run_of)
        pids = sorted(P)
        if any(p not in samples for p in pids):
            sys.exit(f'{ev}: predictions for samples not in the dataset')
        base, nan_fallback, fits = {}, 0, []
        by_group = {}
        for p, s in samples.items():
            by_group.setdefault(str(s[gf]), []).append(p)
        for f in folds:
            tr = [p for k in f['train_keys'] + f['val_keys'] for p in by_group.get(k, [])]
            te = [p for k in f['test_keys'] for p in by_group.get(k, [])]
            x = np.array([prior[p] for p in tr]); y = np.array([float(samples[p]['Mp_sim']) for p in tr])
            ok = np.isfinite(x)
            b, a0 = np.polyfit(x[ok], y[ok], 1)
            ymean = float(y.mean())
            fits.append({'fold': f['name'], 'n_train': int(ok.sum()), 'intercept': float(a0), 'slope': float(b),
                         'train_r2': float(1 - np.sum((y[ok] - (a0 + b * x[ok])) ** 2) / np.sum((y[ok] - y[ok].mean()) ** 2))})
            for p in te:
                if np.isfinite(prior[p]):
                    base[p] = float(a0 + b * prior[p])
                else:
                    base[p] = ymean; nan_fallback += 1
        if set(base) != set(pids):
            sys.exit(f'{ev}: baseline does not cover the tested samples')
        t = np.array([P[p]['target'] for p in pids])
        if any(abs(P[p]['target'] - float(samples[p]['Mp_sim'])) > 1e-9 for p in pids):
            sys.exit(f'{ev}: targets differ from the dataset Mp_sim')
        bpred = np.array([base[p] for p in pids]); cpred = np.array([P[p]['constant'] for p in pids])
        runs = sorted({P[p]['run'] for p in pids})
        idx = {u: np.array([i for i, p in enumerate(pids) if P[p]['run'] == u]) for u in runs}
        rng = np.random.default_rng(a.seed)
        boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(a.n_boot)]
        groups = {'whole': np.ones(len(pids), bool)}
        locs = sorted({str(samples[p].get('location')) for p in pids})
        if len(locs) > 1:
            for L in locs:
                groups[f'location: {L}'] = np.array([str(samples[p].get('location')) == L for p in pids])
        if surf:
            for S in sorted({surf[p] for p in pids}):
                groups[f'surface: {S}'] = np.array([surf[p] == S for p in pids])
        res = {'n': len(pids), 'n_runs': len(runs), 'prior_nan_fallback': nan_fallback, 'fits': fits,
               'label_sd': float(np.std(t)), 'rows': {}}
        models = [m for m in MODELS if all(m in P[p] for p in pids)]
        lines += [f'## {ev}', '', f'{len(pids)} samples, {len(runs)} runs, label sd {np.std(t):.3f}; prior missing → '
                  f'training mean for {nan_fallback} samples. Per-fold prior fit train R² '
                  f'{min(x["train_r2"] for x in fits):.2f}–{max(x["train_r2"] for x in fits):.2f}.', '',
                  '| model | row | n | RMSE const | RMSE prior | RMSE model | model − const [CI] | prior − const [CI] | '
                  'model − prior [CI] | skill vs prior |', '|---|---|---|---|---|---|---|---|---|---|']
        for m in models:
            pm = np.array([P[p][m] for p in pids])
            res['rows'][m] = {}
            for g, mask in groups.items():
                d = {'mc': [], 'pc': [], 'mp': []}
                for bb in boots:
                    bb = bb[mask[bb]]
                    if len(bb) < 2:
                        continue
                    rm, rp, rc = rmse(pm[bb], t[bb]), rmse(bpred[bb], t[bb]), rmse(cpred[bb], t[bb])
                    d['mc'].append(rm - rc); d['pc'].append(rp - rc); d['mp'].append(rm - rp)
                ci = {k: np.percentile(v, [2.5, 97.5]).tolist() for k, v in d.items()}
                rm, rp, rc = rmse(pm[mask], t[mask]), rmse(bpred[mask], t[mask]), rmse(cpred[mask], t[mask])
                r = {'n': int(mask.sum()), 'rmse_model': rm, 'rmse_prior': rp, 'rmse_const': rc,
                     'model_minus_const': rm - rc, 'model_minus_const_ci': ci['mc'],
                     'prior_minus_const': rp - rc, 'prior_minus_const_ci': ci['pc'],
                     'model_minus_prior': rm - rp, 'model_minus_prior_ci': ci['mp'],
                     'skill_vs_prior': bool(ci['mp'][1] < 0)}
                res['rows'][m][g] = r
                fm = lambda v, c: f'{v:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}]'  # noqa: E731
                lines.append(f'| {m} | {g} | {r["n"]} | {rc:.3f} | {rp:.3f} | {rm:.3f} | {fm(rm - rc, ci["mc"])} | '
                             f'{fm(rp - rc, ci["pc"])} | {fm(rm - rp, ci["mp"])} | '
                             f'{"YES" if r["skill_vs_prior"] else "no"} |')
        lines.append('')
        report['evals'][str(ev)] = res
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / 'prior_baseline.json').write_text(json.dumps(report, indent=1))
    (a.out / 'PRIOR_BASELINE.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
