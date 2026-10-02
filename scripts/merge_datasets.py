#!/usr/bin/env python3
"""Concatenate datasets (same view, same builder settings) into one, tagging each sample's origin.

  merge_datasets.py OUT_NAME SRC_NAME:LOCATION [SRC_NAME:LOCATION ...]

Names are folders under datasets/ (``<name>/dataset/dataset.json``, ``patches/``, optional
``surface_labels.json``). Each sample gains ``location`` (e.g. A, C, D) and ``source_dataset``; nothing else
changes (labels, patch ids, views). Refuses: duplicate patch ids or run ids across sources, mixed domains,
different patch size / spacing / band / label window settings. Patches (incl. every view) are copied.
Interpreter: any python3.
"""
import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SAME = ('patch_size_m', 'spacing_m', 'label_band_hz', 'smoothing_sigma_points', 'min_label_window_s', 'image_pixels')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('sources', nargs='+')
    ap.add_argument('--require-metric', default=None,
                    help='keep only samples that carry this label (e.g. Mp_sim); the dropped ones are counted in merge.json')
    a = ap.parse_args()
    out = REPO / 'datasets' / a.out
    if out.exists():
        raise SystemExit(f'refusing to overwrite {out}')
    merged, labels, cfg0, ids, runs, base, dropped = [], {}, None, set(), {}, None, []
    for spec in a.sources:
        name, _, loc = spec.partition(':')
        if not loc:
            raise SystemExit(f'{spec}: expected NAME:LOCATION')
        d = json.loads((REPO / 'datasets' / name / 'dataset' / 'dataset.json').read_text())
        cfg = {k: d['config'].get(k) for k in SAME}
        if cfg0 is None:
            cfg0, base = cfg, d
        elif cfg != cfg0:
            raise SystemExit(f'{name}: settings differ {cfg} vs {cfg0}')
        if d['domain'] != base['domain']:
            raise SystemExit('mixed domains')
        for s in d['samples']:
            if a.require_metric and a.require_metric not in s:
                dropped.append({'patch_id': s['patch_id'], 'run_id': s['run_id'], 'source': name,
                                'reason': s.get(f'{a.require_metric}_absent', 'field absent')})
                continue
            if s['patch_id'] in ids:
                raise SystemExit(f'duplicate patch id {s["patch_id"]}')
            if runs.setdefault(s['run_id'], name) != name:
                raise SystemExit(f'run {s["run_id"]} in two sources')
            ids.add(s['patch_id'])
            merged.append(dict(s, location=loc, source_dataset=name))
        lp = REPO / 'datasets' / name / 'surface_labels.json'
        if lp.exists():
            for k, v in json.loads(lp.read_text())['labels'].items():
                if k in ids:
                    labels[k] = dict(v, source_dataset=name, location=loc)
    (out / 'dataset' / 'patches').mkdir(parents=True)
    for s in merged:
        src = REPO / 'datasets' / s['source_dataset'] / 'dataset'
        for img in {s['image'], *[v['image'] for v in s.get('views', [])]}:
            shutil.copy2(src / img, out / 'dataset' / img)
    d = dict(base, samples=merged, rejected=[], inputs_sha256={})
    d['adaptations'] = list(base.get('adaptations', [])) + [f'merged (merge_datasets.py): {a.sources}']
    (out / 'dataset' / 'dataset.json').write_text(json.dumps(d, indent=2, allow_nan=False) + '\n')
    if labels:
        (out / 'surface_labels.json').write_text(json.dumps({'labels': labels, 'derived_from': a.sources}, indent=2))
    rep = {'sources': a.sources, 'n': len(merged), 'per_location': dict(Counter(s['location'] for s in merged)),
           'per_source': dict(Counter(s['source_dataset'] for s in merged)),
           'require_metric': a.require_metric, 'dropped': dropped}
    (out / 'merge.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != 'dropped'}), 'dropped', len(dropped))


if __name__ == '__main__':
    main()
