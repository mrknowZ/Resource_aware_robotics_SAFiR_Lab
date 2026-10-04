#!/usr/bin/env python3
"""E5 read-only dataset profile: samples per run and per surface, label stats per run and per surface (Mz, Momega,
Mp_sim), per-run outlier flags (run mean of a surface > 2 SD of the other runs' means of that surface), acceptance,
rejections, views. usage: dataset_stats.py OUT.json NAME [NAME ...]   (writes OUT.json and OUT.md)"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
REPO = Path('/home/holetown/resource_aware_exploration')
out = Path(sys.argv[1]); res = {}; md = []
for name in sys.argv[2:]:
    ds = REPO / 'datasets' / name
    d = json.loads((ds / 'dataset/dataset.json').read_text()); S = d['samples']
    sl = ds / 'surface_labels.json'
    lab = json.loads(sl.read_text())['labels'] if sl.exists() else {}
    surf = {s['patch_id']: lab.get(s['patch_id'], {}).get('surface', 'unlabelled') for s in S}
    r = {'n': len(S), 'domain': Counter(s.get('domain') for s in S), 'per_run': Counter(s['run_id'] for s in S),
         'per_surface': Counter(surf.values()), 'run_x_surface': defaultdict(Counter), 'labels': {}, 'outliers': []}
    for s in S:
        r['run_x_surface'][s['run_id']][surf[s['patch_id']]] += 1
    for m in ('Mz', 'Momega', 'Mp_sim'):
        v = np.array([s.get(m, np.nan) if s.get(m) is not None else np.nan for s in S], float)
        ok = ~np.isnan(v)
        if not ok.any():
            r['labels'][m] = {'n': 0}; continue
        e = {'n': int(ok.sum()), 'missing': int((~ok).sum()), 'mean': float(v[ok].mean()), 'std': float(v[ok].std()),
             'min': float(v[ok].min()), 'max': float(v[ok].max()), 'n_unique': int(len(np.unique(np.round(v[ok], 9))))}
        e['per_surface_mean'] = {k: float(np.nanmean([s.get(m, np.nan) or np.nan for s in S if surf[s['patch_id']] == k]))
                                 for k in r['per_surface']}
        e['per_run'] = {}
        for run in sorted(r['per_run']):
            x = np.array([s[m] for s in S if s['run_id'] == run and s.get(m) is not None])
            e['per_run'][run] = {'n': int(x.size), 'mean': float(x.mean()) if x.size else None, 'std': float(x.std()) if x.size else None}
        # outlier: per (surface, run) mean vs the other runs' means for that surface
        for k in r['per_surface']:
            means = {}
            for run in r['per_run']:
                x = [s[m] for s in S if s['run_id'] == run and surf[s['patch_id']] == k and s.get(m) is not None]
                if len(x) >= 3:
                    means[run] = float(np.mean(x))
            for run, mu in means.items():
                oth = [w for q, w in means.items() if q != run]
                if len(oth) >= 3 and np.std(oth) > 0 and abs(mu - np.mean(oth)) > 2 * np.std(oth) + 0.1 * abs(np.mean(oth)):
                    r['outliers'].append({'metric': m, 'surface': k, 'run': run, 'run_mean': mu,
                                          'others_mean': float(np.mean(oth)), 'others_sd': float(np.std(oth))})
        r['labels'][m] = e
    sp = [(s['Mz'], s['speed_m_s']) for s in S if s.get('Mz') is not None and s.get('speed_m_s') is not None]
    r['spearman_Mz_speed'] = float(spearmanr(*zip(*sp))[0]) if len(sp) > 2 else None
    nv = [len(s.get('views', [])) for s in S]
    r['views'] = {'mean': float(np.mean(nv)), 'min': int(min(nv)), 'max': int(max(nv)), 'total': int(sum(nv))} if nv else None
    r['label_window_s'] = [float(min(s['label_window_s'] for s in S)), float(max(s['label_window_s'] for s in S))] if S else None
    acc = ds / 'acceptance.json'
    r['acceptance'] = json.loads(acc.read_text()) if acc.exists() else None
    r['rejections'] = Counter(x.get('reason', '?') for x in d.get('rejected', []))
    res[name] = r
    md += [f'### {name}', f"- samples **{r['n']}** (domain {dict(r['domain'])}); per run: " +
           ', '.join(f'{k} {v}' for k, v in sorted(r['per_run'].items())),
           f"- per surface: {dict(r['per_surface'])}"]
    for m, e in r['labels'].items():
        if e.get('n'):
            md.append(f"- {m}: n {e['n']} (missing {e['missing']}, unique {e['n_unique']}), mean {e['mean']:.4f}, std {e['std']:.4f}, "
                      f"min {e['min']:.4f}, max {e['max']:.4f}; per surface " +
                      ', '.join(f'{k} {v:.3f}' for k, v in e['per_surface_mean'].items()))
            md.append(f"  - per-run mean: " + ', '.join(f"{k[-2:]} {v['mean']:.3f}" for k, v in e['per_run'].items() if v['mean'] is not None))
    md.append(f"- Spearman(Mz, speed) {r['spearman_Mz_speed']}")
    if r['views']:
        md.append(f"- views per sample mean {r['views']['mean']:.1f}, min {r['views']['min']}, max {r['views']['max']} (total {r['views']['total']})")
    md.append(f"- label window {r['label_window_s']} s")
    if r['acceptance']:
        md.append(f"- acceptance: checks {r['acceptance'].get('checks')} spearman {r['acceptance'].get('spearman_mz_vs_speed')}")
    md.append(f"- outlier (run, surface) means: {r['outliers'] if r['outliers'] else 'none'}")
    md.append(f"- rejections: {dict(r['rejections'])}")
    md.append('')
out.write_text(json.dumps(res, indent=1, default=dict))
out.with_suffix('.md').write_text('\n'.join(md))
print('\n'.join(md))
