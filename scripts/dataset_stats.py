#!/usr/bin/env python3
"""Per-dataset statistics for a W2 (paper-completion) dataset: counts and label profiles (read-only).

  dataset_stats.py NAME [NAME ...] [--out JSON] [--md MD]

NAME is a folder under datasets/ (``<name>/dataset/dataset.json``; ``surface_labels.json`` if present).
Reports: samples per run and per surface; per metric (Mz, Momega, Mp_sim) n / mean / std / min / max overall,
per run and per surface; samples lacking each metric; views per sample (multi-view datasets); camera
distance per sample/view (front datasets); rejection reasons; acceptance.json (or acceptance_of_source.json).
Interpreter: any python3 with numpy.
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
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
METRICS = ('Mz', 'Momega', 'Mp_sim')


def prof(v):
    v = np.asarray(v, dtype=float)
    if not v.size:
        return {'n': 0}
    return {'n': int(v.size), 'mean': float(v.mean()), 'std': float(v.std()), 'min': float(v.min()),
            'max': float(v.max())}


def stats(name):
    root = REPO / 'datasets' / name
    d = json.loads((root / 'dataset' / 'dataset.json').read_text())
    S = d['samples']
    lab = {}
    if (root / 'surface_labels.json').exists():
        lab = json.loads((root / 'surface_labels.json').read_text())['labels']
    surf = {s['patch_id']: lab.get(s.get('physical_patch_id', s['patch_id']), {}).get('surface', 'unlabelled') for s in S}
    out = {'name': name, 'n_samples': len(S), 'per_run': dict(sorted(Counter(s['run_id'] for s in S).items())),
           'per_surface': dict(Counter(surf.values())), 'metrics': {},
           'rejected': dict(Counter(r['reason'] for r in d.get('rejected', [])).most_common())}
    for m in METRICS:
        have = [s for s in S if m in s]
        out['metrics'][m] = {'all': prof([s[m] for s in have]), 'missing': len(S) - len(have),
                             'per_run': {r: prof([s[m] for s in have if s['run_id'] == r]) for r in out['per_run']},
                             'per_surface': {k: prof([s[m] for s in have if surf[s['patch_id']] == k])
                                             for k in out['per_surface']}}
    if any('views' in s for s in S):
        nv = [len(s.get('views', [])) for s in S]
        out['views_per_sample'] = prof(nv)
        out['views_total'] = int(sum(nv))
    cd = [s['camera_distance_m'] for s in S if 'camera_distance_m' in s]
    if cd:
        out['camera_distance_m_single_view'] = prof(cd)
        vd = [v['camera_distance_m'] for s in S for v in s.get('views', []) if 'camera_distance_m' in v]
        if vd:
            out['camera_distance_m_all_views'] = prof(vd)
            out['views_per_1m_bin'] = dict(sorted(Counter(int(np.floor(x)) for x in vd).items()))
    lw = [s['label_window_s'] for s in S if 'label_window_s' in s]
    if lw:
        out['label_window_s'] = prof(lw)
    out['speed_m_s'] = prof([s['speed_m_s'] for s in S if 'speed_m_s' in s])
    for f in ('acceptance.json', 'acceptance_of_source.json'):
        if (root / f).exists():
            out[f.replace('.json', '')] = json.loads((root / f).read_text())
    for f in ('pairing.json', 'exclusions.json'):
        if (root / f).exists():
            x = json.loads((root / f).read_text())
            out[f.replace('.json', '')] = {k: (len(v) if isinstance(v, list) else v) for k, v in x.items()}
    return out


def md(o):
    L = [f"### {o['name']}", f"- samples: **{o['n_samples']}**; per run: " +
         ', '.join(f"{k} {v}" for k, v in o['per_run'].items()),
         f"- per surface: {o['per_surface']}"]
    for m, x in o['metrics'].items():
        a = x['all']
        if a['n']:
            L.append(f"- {m}: n {a['n']} (missing {x['missing']}), mean {a['mean']:.4f}, std {a['std']:.4f}, "
                     f"min {a['min']:.4f}, max {a['max']:.4f}; per surface means " +
                     ', '.join(f"{k} {v['mean']:.3f}" for k, v in x['per_surface'].items() if v['n']))
        else:
            L.append(f"- {m}: absent on all {x['missing']} samples")
    if 'views_per_sample' in o:
        v = o['views_per_sample']
        L.append(f"- views per sample: mean {v['mean']:.1f}, min {v['min']:.0f}, max {v['max']:.0f} (total {o['views_total']})")
    if 'camera_distance_m_all_views' in o:
        L.append(f"- camera distance (all views) {o['camera_distance_m_all_views']['min']:.2f}-"
                 f"{o['camera_distance_m_all_views']['max']:.2f} m; views per 1 m bin {o['views_per_1m_bin']}")
    elif 'camera_distance_m_single_view' in o:
        c = o['camera_distance_m_single_view']
        L.append(f"- camera distance (single view) {c['min']:.2f}-{c['max']:.2f} m, mean {c['mean']:.2f}")
    if 'label_window_s' in o:
        w = o['label_window_s']
        L.append(f"- label window {w['min']:.2f}-{w['max']:.2f} s (mean {w['mean']:.2f})")
    acc = o.get('acceptance') or o.get('acceptance_of_source')
    if acc:
        L.append(f"- acceptance{'' if 'acceptance' in o else ' (of source)'}: accepted={acc.get('accepted')} {acc.get('checks')}"
                 f" spearman(Mz,speed)={acc.get('spearman_mz_vs_speed', float('nan')):.3f}")
    if o['rejected']:
        L.append(f"- rejections: {o['rejected']}")
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='+')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--md', type=Path)
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([p for p in (a.out,a.md) if p is not None], overwrite=a.overwrite)
    res = [stats(n) for n in a.names]
    text = '\n\n'.join(md(o) for o in res)
    print(text)
    if a.out:
        a.out.write_text(json.dumps(res, indent=1))
    if a.md:
        a.md.write_text(text + '\n')


if __name__ == '__main__':
    main()
