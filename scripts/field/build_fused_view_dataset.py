#!/usr/bin/env python3
"""Fused drone | front-camera dataset (PROTOCOL.md Addendum E, B2). REAL data.

For each sample of the paired datasets (same patch, labels, blocks): image = [drone patch | front patch] side by side
(each resized to --px × --px), so one ResNet sees both views. Canonical image = canonical drone view | nearest front
view; `views` = up to --max-views random (drone view, front view) pairs (fixed seed). source_image_sha256 of a fused
image = SHA-256 of both source identities, so it cannot cross splits unless both do.
Usage: build_fused_view_dataset.py PAIR_DRONE_DIR PAIR_FRONT_DIR OUT_DIR [--px 128] [--max-views 6]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ml.data_readiness.boundaries import validate_samples


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('drone', type=Path); ap.add_argument('front', type=Path); ap.add_argument('out', type=Path)
    ap.add_argument('--px', type=int, default=128); ap.add_argument('--max-views', type=int, default=6)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    D = json.load(open(a.drone / 'dataset.json')); F = json.load(open(a.front / 'dataset.json'))
    validate_samples(D['samples'], metric='Mz'); validate_samples(F['samples'], metric='Mz')
    Fr = {s['patch_id']: s for s in F['samples']}
    if {s['patch_id'] for s in D['samples']} != set(Fr):
        raise ValueError('paired sample IDs disagree')
    for row in D['samples']:
        if any(row.get(k) != Fr[row['patch_id']].get(k) for k in ('Mz', 'run_id', 'site_id', 'split')):
            raise ValueError('paired labels or split identities disagree')
    (a.out / 'patches_fused').mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(0); S = []
    rd = lambda base, im: cv2.resize(cv2.imread(str(base / im)), (a.px, a.px), interpolation=cv2.INTER_AREA)
    for s in D['samples']:
        f = Fr[s['patch_id']]
        dv = [v for v in s['views']] or [s]; fv = [v for v in f['views']] or [f]
        pairs = [(s, f)] + [(dv[i], fv[j]) for i, j in rng.permutation([(i, j) for i in range(len(dv)) for j in range(len(fv))])[:a.max_views]]
        views, seen = [], set()
        for k, (d, g) in enumerate(pairs):
            key = (d['image'], g['image'])
            if key in seen:
                continue
            seen.add(key)
            img = np.hstack([rd(a.drone, d['image']), rd(a.front, g['image'])])
            fn = f"patches_fused/{s['patch_id']}_{k:02d}.png"; cv2.imwrite(str(a.out / fn), img)
            views.append(dict(image=fn, patch_sha256=hashlib.sha256((a.out / fn).read_bytes()).hexdigest(),
                              source_image_sha256=hashlib.sha256((d['source_image_sha256'] + g['source_image_sha256']).encode()).hexdigest(),
                              drone_image=d['image'], front_image=g['image'], front_distance_m=g.get('distance_m', g.get('camera_distance_m'))))
        s2 = copy.deepcopy(s); c = views[0]
        s2.update(image=c['image'], patch_sha256=c['patch_sha256'], source_image_sha256=c['source_image_sha256'], views=views,
                  view_source='fused_uav_left_ugv_right')
        S.append(s2)
    out = dict(D, samples=S, adaptations=D.get('adaptations', []) + ['fused drone|front side-by-side images (addendum E, B2)'])
    (a.out / 'dataset.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(samples=len(S), views=sum(len(x['views']) for x in S))))


if __name__ == '__main__':
    main()
