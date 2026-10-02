#!/usr/bin/env python3
"""One sample per (patch, frame) from a multi-view dataset (paper Fig. 3: error vs camera distance).

  expand_views.py SRC_NAME OUT_NAME

SRC_NAME/OUT_NAME are folders under datasets/. SRC must be a multi-view build (samples carry ``views``, e.g.
scripts/build_front_dataset.py --multi-view --camera-distance-range 1 10). Every view becomes its own row with
all labels of its physical patch:

  patch_id          <physical patch_id>_f<frame index>   (unique per row; trainers key predictions by it)
  physical_patch_id the physical patch (all rows of one patch share labels; keep them in one fold!)
  image, patch_sha256, image_time_mapped, image_lead_s, robot_clearance_m, source_image_sha256: the view's
  camera_distance_m, distance_bin_m = floor(camera_distance_m)  (1 = [1, 2) m ... 9 = [9, 10] m)

The ``views`` list itself is dropped from the rows. Patches are copied (trainers reject symlinks). Nothing is
recomputed: labels are exactly the source sample's. Interpreter: any python3.
"""
import argparse
import json
import math
import shutil
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VIEW_KEYS = ('image', 'patch_sha256', 'image_time_mapped', 'image_lead_s', 'robot_clearance_m',
             'source_image_sha256', 'camera_distance_m', 'centre_offset_px')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('out')
    a = ap.parse_args()
    src, out = REPO / 'datasets' / a.src, REPO / 'datasets' / a.out
    if out.exists():
        raise SystemExit(f'refusing to overwrite {out}')
    d = json.loads((src / 'dataset' / 'dataset.json').read_text())
    if not d['samples'] or not all('views' in s for s in d['samples']):
        raise SystemExit('source is not a multi-view dataset (samples without "views")')
    rows = []
    for s in d['samples']:
        base = {k: v for k, v in s.items() if k != 'views'}
        for v in s['views']:
            r = dict(base, **{k: v[k] for k in VIEW_KEYS if k in v})
            r['physical_patch_id'] = s['patch_id']
            r['patch_id'] = f"{s['patch_id']}_f{Path(v['image']).stem.split('_f')[-1] if '_f' in Path(v['image']).stem else 'best'}"
            r['best_view'] = bool(v['best'])
            if 'camera_distance_m' in v:
                r['distance_bin_m'] = int(math.floor(v['camera_distance_m']))
            rows.append(r)
    ids = [r['patch_id'] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit('duplicate per-view ids')
    (out / 'dataset' / 'patches').mkdir(parents=True)
    for r in rows:
        shutil.copy2(src / 'dataset' / r['image'], out / 'dataset' / r['image'])
    d['samples'] = rows
    d.setdefault('adaptations', []).append(
        f'expanded by view (expand_views.py from {a.src}): one row per (patch, frame); physical_patch_id groups rows')
    (out / 'dataset' / 'dataset.json').write_text(json.dumps(d, indent=2, allow_nan=False) + '\n')
    for f in ('surface_labels.json',):
        if (src / f).exists():
            shutil.copy2(src / f, out / f)
    rep = {'source': str(src), 'n_physical_patches': len({r['physical_patch_id'] for r in rows}), 'n_rows': len(rows),
           'rows_per_distance_bin_m': dict(sorted(Counter(r.get('distance_bin_m') for r in rows).items(),
                                                  key=lambda kv: (kv[0] is None, kv[0])))}
    (out / 'expansion.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))


if __name__ == '__main__':
    main()
