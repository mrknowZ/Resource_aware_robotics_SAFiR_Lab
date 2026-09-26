#!/usr/bin/env python3
"""Derive a dataset with listed samples removed, recording why (workstream E, 2026-09-26).

  pc_exclude_samples.py SRC_NAME OUT_NAME --exclude-from REGISTRATION_JSON --reason TEXT

SRC_NAME and OUT_NAME are folder names under datasets/ in the layout written by
scripts/positive_control_pipeline.py (``<name>/dataset/dataset.json``, ``patches/``,
``surface_labels.json``, ``acceptance.json``). The excluded ids are the
``summary.husky_in_patch_ids`` of a scripts/pc_registration_check.py output (the Husky
visible inside the patch although its pose was >= 5 m away -- a drone-tilt
registration error). The source dataset is not modified; kept patches are COPIED
(the trainers reject symlinks); ``exclusions.json`` lists every removed sample with
its run, label and reason. Label-blind: the ids come from an image/pose check only.
"""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--exclude-from', type=Path, required=True)
    ap.add_argument('--reason', required=True)
    a = ap.parse_args()
    src, out = REPO / 'datasets' / a.src, REPO / 'datasets' / a.out
    if out.exists():
        raise SystemExit(f'refusing to overwrite {out}')
    reg = json.loads(a.exclude_from.read_text())
    if reg['summary']['dataset'] != a.src:
        raise SystemExit(f'{a.exclude_from} was computed on {reg["summary"]["dataset"]}, not {a.src}')
    drop = set(reg['summary']['husky_in_patch_ids'])
    d = json.loads((src / 'dataset' / 'dataset.json').read_text())
    labels = json.loads((src / 'surface_labels.json').read_text())
    removed = [s for s in d['samples'] if s['patch_id'] in drop]
    if len(removed) != len(drop):
        raise SystemExit('some excluded ids are not in the source dataset')
    d['samples'] = [s for s in d['samples'] if s['patch_id'] not in drop]
    d.setdefault('adaptations', []).append(f'{len(removed)} samples excluded: {a.reason}')
    (out / 'dataset' / 'patches').mkdir(parents=True)
    for s in d['samples']:
        shutil.copy2(src / 'dataset' / s['image'], out / 'dataset' / s['image'])
    (out / 'dataset' / 'dataset.json').write_text(json.dumps(d, indent=2, allow_nan=False) + '\n')
    labels['labels'] = {k: v for k, v in labels['labels'].items() if k not in drop}
    labels['derived_from'] = str(src / 'surface_labels.json')
    by = {}
    for rec in labels['labels'].values():
        by.setdefault(rec['surface'], []).append(rec['Mz'])
    import numpy as np
    labels['summary'] = {k: {'count': len(v), 'mz_mean': float(np.mean(v)), 'mz_std': float(np.std(v))}
                         for k, v in by.items()}
    (out / 'surface_labels.json').write_text(json.dumps(labels, indent=2))
    shutil.copy2(src / 'acceptance.json', out / 'acceptance_of_source.json')
    (out / 'exclusions.json').write_text(json.dumps({
        'source': str(src), 'reason': a.reason, 'check': str(a.exclude_from),
        'removed': [{'patch_id': s['patch_id'], 'run_id': s['run_id'], 'Mz': s['Mz'],
                     'surface': json.loads((src / 'surface_labels.json').read_text())['labels'][s['patch_id']]['surface']}
                    for s in removed]}, indent=2))
    per_run = Counter(s['run_id'] for s in d['samples'])
    print(f'{a.out}: kept {len(d["samples"])}, removed {len(removed)}; per run min {min(per_run.values())}; '
          f'per surface {dict(Counter(v["surface"] for v in labels["labels"].values()))}')


if __name__ == '__main__':
    raise SystemExit(main())
