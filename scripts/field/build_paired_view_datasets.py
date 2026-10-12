#!/usr/bin/env python3
"""Paired drone / front-camera datasets for the paper's Table I (REAL data). Same patches, labels, blocks, folds.

From a drone dataset (build_drone_patch_dataset.py) and front_views.json (cut_front_camera_patches.py), keep the patches
that have at least one front view ≤ --max-dist (paper: 5 m) and write:
  OUT_drone/dataset.json   drone image + drone views (unchanged)
  OUT_front/dataset.json   front views ≤ --max-dist as `views`, canonical = nearest view; source_image_sha256 per
                           camera frame (front frames are never shared across blocks: they are seconds apart)
  OUT_front_all/dataset.json  all front views up to 10 m with distance (paper Fig. 3; evaluate per distance bin)
Patch PNGs are hard-linked (no extra disk). Labels, run_id/site_id and every other field are copied unchanged.
Usage: build_paired_view_datasets.py DRONE_DATASET_DIR OUT_PREFIX [--max-dist 5]
"""
import argparse
import copy
import hashlib
import json
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ml.data_readiness.boundaries import validate_samples


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def link_tree(src, dst, rel):
    s, d = Path(src) / rel, Path(dst) / rel
    d.parent.mkdir(parents=True, exist_ok=True)
    if not d.exists():
        os.link(s, d)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src', type=Path); ap.add_argument('out'); ap.add_argument('--max-dist', type=float, default=5.0)
    a = ap.parse_args()
    destinations = {kind: Path(f'{a.out}_{kind}') for kind in ('drone', 'front', 'front_all')}
    existing = [str(p) for p in destinations.values() if p.exists() or p.is_symlink()]
    if existing:
        ap.error(f'output exists: {existing}; refusing to overwrite; choose a new output prefix')
    D = json.load(open(a.src / 'dataset.json')); FV = json.load(open(a.src / 'front_views.json'))['views']
    validate_samples(D['samples'], metric='Mz')
    keep = [s for s in D['samples'] if any(v['distance_m'] <= a.max_dist for v in FV.get(s['patch_id'], []))]
    outs = {}
    for kind in ('drone', 'front', 'front_all'):
        od = destinations[kind]; od.mkdir(parents=True, exist_ok=False); S = []
        for s in keep:
            s2 = copy.deepcopy(s)
            if kind != 'drone':
                fv = sorted(FV[s['patch_id']], key=lambda v: v['distance_m'])
                if kind == 'front':
                    fv = [v for v in fv if v['distance_m'] <= a.max_dist]
                views = []
                for v in fv:
                    link_tree(a.src, od, v['image'])
                    views.append(dict(image=v['image'], patch_sha256=sha(od / v['image']), distance_m=v['distance_m'],
                                      frame=v['frame'], source_image_sha256=hashlib.sha256(f"d435:{s['patch_id'][:4]}:{v['frame']}".encode()).hexdigest()))
                c = views[0]
                s2.update(image=c['image'], patch_sha256=c['patch_sha256'], source_image_sha256=c['source_image_sha256'],
                          camera_distance_m=c['distance_m'], views=views, view_source='ugv_front_d435_bev')
            else:
                for v in [s2] + s2['views']:
                    link_tree(a.src, od, v['image'])
                s2['view_source'] = 'uav_drone'
            S.append(s2)
        out = dict(D, samples=S, split_counts=dict(train=len(S), val=0, test=0),
                   adaptations=D.get('adaptations', []) + [f'paired drone/front subset ({kind}); front views <= {a.max_dist} m' if kind != 'front_all' else 'all front views 1-10 m (Fig. 3)'])
        (od / 'dataset.json').write_text(json.dumps(out, indent=1)); outs[kind] = len(S)
    print(json.dumps(dict(paired_patches=len(keep), **outs)))


if __name__ == '__main__':
    main()
