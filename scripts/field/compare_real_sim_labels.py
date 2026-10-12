#!/usr/bin/env python3
"""Compare REAL Jackal patch labels (build_outdoor_patch_labels.py) with the SIMULATION labels of the Fortin
reproduction (HERCULES Husky on spawned rock/gravel/smooth strips), per surface.

What this can and cannot say: the real session has ONE surface (asphalt), so it cannot test terrain discrimination;
the robots differ (simulated Husky: 500 kg, 0.9 m/s, IMU resampled to 100 Hz; real Jackal: ~17 kg, 0.54 m/s, 50 Hz
IMU), so absolute values are context only, not a validation. Like-for-like label definition: Mz = ln(1 + band
power of a_z, 1-15 Hz) over the patch window (the simulation's band); Momega = mean roll/pitch-rate norm.
Usage: compare_real_sim_labels.py --real <patches.csv> --sim <dataset dir> [<dataset dir> ...] --out <dir>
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
import json
from pathlib import Path

import numpy as np


def q(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return dict(n=int(v.size), median=round(float(np.median(v)), 4), p10=round(float(np.percentile(v, 10)), 4),
                p90=round(float(np.percentile(v, 90)), 4)) if v.size else dict(n=0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--real', required=True)
    ap.add_argument('--sim', nargs='+', required=True, help='dataset dirs with dataset/dataset.json + surface_labels.json')
    ap.add_argument('--out', required=True, type=Path)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    real = list(csv.DictReader(open(a.real)))
    out = {'caveat': 'one real surface (asphalt) -> no terrain-discrimination claim; different robot, speed, IMU rate',
           'real': {}, 'sim': {}}
    for surf in sorted({r['surface'] for r in real}):
        R = [r for r in real if r['surface'] == surf]
        out['real'][surf] = {k: q([float(r[k]) for r in R]) for k in ('Mz_1_15', 'Mz', 'Momega', 'speed')}
    for d in a.sim:
        d = Path(d)
        ds = json.load(open(d / 'dataset/dataset.json'))
        lab = json.load(open(d / 'surface_labels.json')); lab = lab.get('labels', lab)
        groups = {}
        for s in ds['samples']:
            v = lab.get(s['patch_id']); v = v.get('surface') if isinstance(v, dict) else v
            groups.setdefault(v or 'unknown', []).append(s)
        bands = {tuple(s.get('label_band_hz') or ()) for s in ds['samples']}
        out['sim'][d.name] = {'label_band_hz': [list(b) for b in bands], 'speed_m_s': q([s.get('speed_m_s', np.nan) for s in ds['samples']]),
                              'surfaces': {g: {k: q([s.get(k, np.nan) for s in S]) for k in ('Mz', 'Momega')}
                                           for g, S in sorted(groups.items())}}
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(a.out / 'real_vs_sim_labels.json', 'w'), indent=1)
    lines = ['| Source | Surface | n | Mz (1–15 Hz) median [p10, p90] | Momega median [p10, p90] |', '|---|---|---|---|---|']
    for surf, v in out['real'].items():
        lines.append(f"| real Jackal | {surf} | {v['Mz_1_15']['n']} | {v['Mz_1_15']['median']} [{v['Mz_1_15']['p10']}, {v['Mz_1_15']['p90']}] | "
                     f"{v['Momega']['median']} [{v['Momega']['p10']}, {v['Momega']['p90']}] |")
    for name, v in out['sim'].items():
        for surf, w in v['surfaces'].items():
            lines.append(f"| sim `{name}` | {surf} | {w['Mz']['n']} | {w['Mz']['median']} [{w['Mz']['p10']}, {w['Mz']['p90']}] | "
                         f"{w['Momega']['median']} [{w['Momega']['p10']}, {w['Momega']['p90']}] |")
    (a.out / 'real_vs_sim_labels.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
