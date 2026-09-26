#!/usr/bin/env python3
"""Merge positive-control datasets into one folder for a transfer test (workstream E, 2026-09-26).

  pc_merge_datasets.py OUT_NAME SRC_NAME [SRC_NAME ...]

Each SRC is ``datasets/<name>/`` as written by scripts/positive_control_pipeline.py
(``dataset/dataset.json`` + ``patches/`` + ``surface_labels.json``). The trainers need
every patch under one dataset directory, so patches are COPIED into
``datasets/<OUT_NAME>/dataset/patches``; samples, surface labels and provenance
(source dataset path and sha256 per sample) are concatenated. Refuses duplicate
run_ids or patch_ids across sources and mixed domains. Sources are not modified.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('srcs', nargs='+')
    a = ap.parse_args()
    out = REPO / 'datasets' / a.out
    if out.exists():
        sys.exit(f'refusing to overwrite {out}')
    merged, labels, prov, runs_seen = None, {}, [], {}
    for name in a.srcs:
        src = REPO / 'datasets' / name
        dj = src / 'dataset' / 'dataset.json'
        d = json.loads(dj.read_text())
        lab = json.loads((src / 'surface_labels.json').read_text())
        runs = {s['run_id'] for s in d['samples']}
        clash = runs & set(runs_seen)
        if clash:
            sys.exit(f'run ids {sorted(clash)} appear in {name} and {runs_seen[next(iter(clash))]}')
        runs_seen.update({r: name for r in runs})
        prov.append({'source': str(src), 'dataset_sha256': hashlib.sha256(dj.read_bytes()).hexdigest(),
                     'n_samples': len(d['samples']), 'runs': sorted(runs),
                     'layout': lab.get('layout_path'), 'derived_from': lab.get('derived_from')})
        for s in d['samples']:
            s['source_dataset'] = name
        if merged is None:
            merged = {k: v for k, v in d.items() if k not in ('samples', 'rejected', 'inputs_sha256')}
            merged['samples'] = []
        elif d['domain'] != merged['domain']:
            sys.exit('mixed domains')
        merged['samples'] += d['samples']
        for pid, rec in lab['labels'].items():
            if pid in labels:
                sys.exit(f'duplicate patch id {pid}')
            labels[pid] = dict(rec, source_dataset=name)
    ids = [s['patch_id'] for s in merged['samples']]
    if len(ids) != len(set(ids)) or set(ids) != set(labels):
        sys.exit('patch ids duplicated or labels do not match samples')
    merged['adaptations'] = merged.get('adaptations', []) + [f'merged from {a.srcs}']
    merged['merged_from'] = prov
    (out / 'dataset' / 'patches').mkdir(parents=True)
    for s in merged['samples']:
        shutil.copy2(REPO / 'datasets' / s['source_dataset'] / 'dataset' / s['image'], out / 'dataset' / s['image'])
    (out / 'dataset' / 'dataset.json').write_text(json.dumps(merged, indent=2, allow_nan=False) + '\n')
    (out / 'surface_labels.json').write_text(json.dumps({'labels': labels, 'merged_from': prov}, indent=2))
    print(f'{a.out}: {len(ids)} samples, runs {sorted(runs_seen)}')


if __name__ == '__main__':
    raise SystemExit(main())
