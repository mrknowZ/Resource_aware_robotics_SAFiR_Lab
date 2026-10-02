#!/usr/bin/env python3
"""Make a drone dataset and its front-camera (BEV) twin contain EXACTLY the same samples with the same labels.

  pair_view_datasets.py DRONE_NAME FRONT_NAME DRONE_OUT FRONT_OUT

Names are folders under datasets/ (layout of pc_exclude_samples.py: <name>/dataset/dataset.json, patches/,
surface_labels.json). Kept: patch_ids present in both (build_front_dataset.py gives a point the same id in both).
Labels: both outputs carry the DRONE dataset's Mz/Momega (and Mp_sim, if present) for every kept sample. Why: labels are Gaussian-smoothed
over contiguous accepted points, and a point rejected in one view only (e.g. no view in its image window) changes
the smoothing of its neighbours there, so the two builds can differ slightly; the size of that difference is
reported in pairing.json. The front patches and every other front field are kept as built. Surface labels come from
the drone dataset (same patch ids, same positions). Patches are copied (trainers reject symlinks).
"""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent


def write(src, out, samples, labels, adaptation, extra):
    (out / 'dataset' / 'patches').mkdir(parents=True)
    d = json.loads((src / 'dataset' / 'dataset.json').read_text())
    for s in samples:
        for img in {s['image'], *[v['image'] for v in s.get('views', [])]}:
            shutil.copy2(src / 'dataset' / img, out / 'dataset' / img)
    d['samples'] = samples
    d.setdefault('adaptations', []).append(adaptation)
    (out / 'dataset' / 'dataset.json').write_text(json.dumps(d, indent=2, allow_nan=False) + '\n')
    keep = {s['patch_id'] for s in samples}
    labels = dict(labels, labels={k: v for k, v in labels['labels'].items() if k in keep}, derived_from=extra)
    (out / 'surface_labels.json').write_text(json.dumps(labels, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('drone', 'front', 'drone_out', 'front_out'):
        ap.add_argument(k)
    a = ap.parse_args()
    D, F = REPO / 'datasets' / a.drone, REPO / 'datasets' / a.front
    DO, FO = REPO / 'datasets' / a.drone_out, REPO / 'datasets' / a.front_out
    for o in (DO, FO):
        if o.exists():
            raise SystemExit(f'refusing to overwrite {o}')
    dd = {s['patch_id']: s for s in json.loads((D / 'dataset/dataset.json').read_text())['samples']}
    fd = {s['patch_id']: s for s in json.loads((F / 'dataset/dataset.json').read_text())['samples']}
    common = sorted(set(dd) & set(fd), key=lambda k: (dd[k]['run_id'], dd[k]['t']))
    diffs = {m: np.array([fd[k][m] - dd[k][m] for k in common if m in fd[k] and m in dd[k]])
             for m in ('Mz', 'Momega', 'Mp_sim')}
    for k in common:
        if abs(fd[k]['t'] - dd[k]['t']) > 1e-9 or fd[k]['run_id'] != dd[k]['run_id']:
            raise SystemExit(f'patch {k}: run/time differ between views -- not the same point')
    labels = json.loads((D / 'surface_labels.json').read_text())
    drone_s = [dd[k] for k in common]
    front_s = []
    for k in common:
        f = dict(fd[k], Mz=dd[k]['Mz'], Momega=dd[k]['Momega'], Mz_front_build=fd[k]['Mz'],
                 Momega_front_build=fd[k]['Momega'])
        # Mp_sim (control-log proxy) follows the same rule: the drone build's value, or absent if it has none.
        f.pop('Mp_sim', None); f.pop('Mp_sim_absent', None)
        if 'Mp_sim' in fd[k]:
            f['Mp_sim_front_build'] = fd[k]['Mp_sim']
        for key in ('Mp_sim', 'Mp_sim_absent'):
            if key in dd[k]:
                f[key] = dd[k][key]
        front_s.append(f)
    write(D, DO, drone_s, labels, f'paired with {a.front}: {len(common)} common patch ids (pair_view_datasets.py)',
          str(D / 'surface_labels.json'))
    write(F, FO, front_s, labels, f'paired with {a.drone}: {len(common)} common patch ids; labels = drone build',
          str(D / 'surface_labels.json'))
    rep = {'drone': str(D), 'front': str(F), 'n_drone': len(dd), 'n_front': len(fd), 'n_common': len(common),
           'only_drone': len(set(dd) - set(fd)), 'only_front': len(set(fd) - set(dd)),
           'label_difference_front_minus_drone': {m: {'max_abs': float(np.abs(v).max()) if len(v) else None,
                                                      'n_nonzero': int((np.abs(v) > 1e-12).sum())}
                                                  for m, v in diffs.items()},
           'per_surface': dict(Counter(labels['labels'][k]['surface'] for k in common)),
           'per_run': dict(Counter(dd[k]['run_id'] for k in common))}
    for o in (DO, FO):
        (o / 'pairing.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != 'per_run'}, indent=1))


if __name__ == '__main__':
    raise SystemExit(main())
