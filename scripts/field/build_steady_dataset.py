#!/usr/bin/env python3
"""Addendum J: keep only STEADY label windows of a prior-map dataset (v5 → v6). REAL data.
Steady = v_cv < 0.10, acc_max < 0.5 m/s², yaw rate < 10 °/s, joystick (cmd) range < 0.05 m/s, from the
verify_label_windows.py readings. Adds block40 = <recording>_<stretch>_<40 m block> for spatial folds within s3.
Writes <out>/dataset.json, patches/ (copied), folds_cross_day.json and folds_s3_blocks5.json.
Usage: build_steady_dataset.py --src datasets/20261011_prior_map_v5 --out datasets/20261011_prior_map_v6_steady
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
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RD = {'s1': 'results/20261011_independent_sites/labels/readings_s1.csv', 's2': 'results/20261011_independent_sites/labels/readings_s2.csv',
      's3r1': 'results/20261009_s3_verification/readings_s3r1.csv', 's3r2': 'results/20261009_s3_verification/readings_s3r2.csv'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    (a.out / 'patches').mkdir(parents=True, exist_ok=True)
    R = {}
    for f in RD.values():
        R.update({r['patch_id']: r for r in csv.DictReader(open(ROOT / f))})
    D = json.load(open(a.src / 'dataset.json')); S = []; drop = {}
    for s in D['samples']:
        r = R.get(s['patch_id'])
        if r is None:
            drop[s['patch_id']] = 'no reading'; continue
        why = [k for k, ok in (('speed', float(r['v_cv']) < 0.10), ('accel', float(r['acc_max']) < 0.5), ('turn', float(r['yawrate_max_dps']) < 10),
                                ('joystick', float(r['cmd_max']) - float(r['cmd_min']) < 0.05)) if not ok]
        if why:
            drop[s['patch_id']] = 'not steady: ' + '+'.join(why); continue
        shutil.copy2(a.src / s['image'], a.out / s['image'])
        parts = s['site_id'].split('_'); s = dict(s, block40=f"{parts[0]}_{parts[1]}_{int(parts[2]) // 4:02d}")
        S.append(s)
    cnt = {}
    for s in S:
        cnt.setdefault(s['recording'], {}).setdefault(s['terrain'], 0); cnt[s['recording']][s['terrain']] += 1
    out = dict(D, samples=S, rejected=drop, counts=cnt, split_counts=dict(train=len(S), val=0, test=0),
               config=dict(D.get('config', {}), steady_rule='v_cv<0.10, acc_max<0.5, yawrate<10 deg/s, cmd range<0.05', source=str(a.src)))
    (a.out / 'dataset.json').write_text(json.dumps(out, indent=1))
    (a.out / 'folds_cross_day.json').write_text(json.dumps([dict(name='s3_to_s1s2', field='session', test=['s1', 's2'], train=['s3'])], indent=1))
    blocks = sorted({s['block40'] for s in S if s['session'] == 's3'})
    key = lambda b: hashlib.sha256(b.encode()).hexdigest()
    order = sorted(blocks, key=key); folds = []
    for k in range(5):
        test = order[k::5]
        folds.append(dict(name=f'block40_fold{k}', field='block40', test=test, train=[b for b in blocks if b not in test]))
    (a.out / 'folds_s3_blocks5.json').write_text(json.dumps(folds, indent=1))
    print(json.dumps(cnt, indent=1), len(S), 'kept;', len(drop), 'dropped;', len(blocks), 's3 blocks')


if __name__ == '__main__':
    main()
