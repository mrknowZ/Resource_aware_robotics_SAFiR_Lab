#!/usr/bin/env python3
"""Per-sample registration and robot-in-patch check using the Husky as a fiducial (offline).

Workstream E, 2026-09-26. The nadir homography (``ml/aerial_features/hercules_import.py``)
assumes level flight; at 20 m AGL the glide-controlled drone pitches up to ~7 deg, which
moves the view by ~2 m. This script measures that error on the stored frames, without
touching the simulator:

  1. For every aerial frame that is the source of a dataset patch, find the Husky's
     yellow bumper (largest connected component with R>150, G>130, B<80, G>0.8R;
     >= 30 px) -- the only saturated yellow in the RA01 test-track scene.
  2. Map its pixel to the ground with the patch's own ``world_to_pixel`` (the same
     homography the patch was cut with) and compare with the Husky pose interpolated
     at the image time -> ``frame_err_m`` (seen - pose, ENU east/north).
  3. Express the seen bumper in the patch's own frame (centre ``xy_yaw``, rotated by
     yaw) -> ``husky_in_patch`` if the bumper lies within the patch square grown by
     ``--margin-m`` (default 1.2 m: Husky body ~1 m beyond the bumper plus its shadow).

Also reports the drone tilt (angle of body-down from world-down) at the nearest logged
drone pose. Output: ``<out>/registration_<name>.json`` (per-sample + summary).
Nothing is modified; the check is label-blind.
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parent.parent


def tilt_deg(q):
    qw, qx, qy, qz = q
    return math.degrees(math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * (qx * qx + qy * qy)))))


def detect_bumper(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    yel = (r > 150) & (g > 130) & (b < 80) & (g > 0.8 * r)
    lab, n = ndimage.label(yel)
    if n == 0:
        return None
    sizes = ndimage.sum(yel, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    if sizes[k - 1] < 30:
        return None
    ys, xs = np.nonzero(lab == k)
    return float(xs.mean()), float(ys.mean()), int(sizes[k - 1])


def check_one(s, run, img_t, manifests, poses, dposes, cache, margin_m):
    """Bumper check of one sample in the frame taken at img_t (the frame its patch was cut from)."""
    im = min(manifests[run]['images'], key=lambda i: abs(i['t'] - img_t))
    if abs(im['t'] - img_t) > 1e-4:
        raise SystemExit(f'no manifest frame at image time {img_t} for {s["patch_id"]}')
    key = im['path']
    if key not in cache:
        cache[key] = detect_bumper(im['path'])
    det = cache[key]
    P, D = poses[run], dposes[run]
    j = int(np.argmin(np.abs(D[:, 0] - im['t'])))
    rec = {'patch_id': s['patch_id'], 'run_id': run, 'image_t': im['t'],
           'drone_tilt_deg': tilt_deg(D[j, 4:8]), 'drone_pose_dt_s': float(D[j, 0] - im['t'])}
    if det is None:
        rec.update(detected=False, frame_err_m=None, husky_in_patch=None)
    else:
        u, v, npx = det
        H = np.array(im['world_to_pixel'])
        g = np.linalg.solve(H, np.array([u, v, 1.0]))
        ge, gn = g[0] / g[2], g[1] / g[2]
        pe = float(np.interp(im['t'], P[:, 0], P[:, 1]))
        pn = float(np.interp(im['t'], P[:, 0], P[:, 2]))
        cx, cy, yaw = s['xy_yaw']
        dx, dy = ge - cx, gn - cy
        along = dx * math.cos(yaw) + dy * math.sin(yaw)
        lat = -dx * math.sin(yaw) + dy * math.cos(yaw)
        half = s['patch_size_m'] / 2.0 + margin_m
        rec.update(detected=True, bumper_px=npx, frame_err_e_m=ge - pe, frame_err_n_m=gn - pn,
                   frame_err_m=float(math.hypot(ge - pe, gn - pn)),
                   seen_husky_along_m=along, seen_husky_lateral_m=lat,
                   husky_in_patch=bool(abs(along) < half and abs(lat) < half))
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name', help='datasets/<name>')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--margin-m', type=float, default=1.2)
    ap.add_argument('--views', action='store_true',
                    help='multi-view datasets (sample["views"]): also check every listed view; the per-sample '
                         'record and husky_in_patch_ids stay those of the single (best) view, flagged extra views '
                         'are listed in summary.husky_in_view (patch_id, view image) for pc_exclude_samples.py')
    add_overwrite_argument(ap)
    a = ap.parse_args()
    guard_outputs([a.out], overwrite=a.overwrite)
    ds_dir = REPO / 'datasets' / a.name
    data = json.loads((ds_dir / 'dataset' / 'dataset.json').read_text())
    manifests, poses, dposes, cache = {}, {}, {}, {}
    per, view_flags, n_views = [], [], 0
    for s in data['samples']:
        run = s['run_id']
        if run not in manifests:
            m = json.loads((ds_dir / 'imports' / run / 'run_manifest.json').read_text())
            manifests[run] = m
            poses[run] = np.array([[float(r['t']), float(r['x']), float(r['y'])]
                                   for r in csv.DictReader(open(ds_dir / 'imports' / run / 'poses.csv'))])
            cap = Path(m['images'][0]['path']).parents[2]
            dposes[run] = np.loadtxt(cap / 'Drone1' / 'pose_world_frame.txt')
        targets = [(s['image_time_mapped'], None)]
        if a.views:
            targets += [(v['image_time_mapped'], v['image']) for v in s.get('views', []) if not v['best']]
        for img_t, view_image in targets:
            rec = check_one(s, run, img_t, manifests, poses, dposes, cache, a.margin_m)
            if view_image is None:
                per.append(rec)
            else:
                n_views += 1
                if rec['husky_in_patch']:
                    view_flags.append([s['patch_id'], view_image])
    det = [r for r in per if r['detected']]
    err = np.array([r['frame_err_m'] for r in det])
    flagged = [r['patch_id'] for r in det if r['husky_in_patch']]
    summary = {'dataset': a.name, 'n_samples': len(per), 'n_detected': len(det),
               'margin_m': a.margin_m,
               'frame_err_m': {'median': float(np.median(err)), 'p90': float(np.percentile(err, 90)),
                               'p95': float(np.percentile(err, 95)), 'max': float(err.max()),
                               'frac_gt_1m': float(np.mean(err > 1)), 'frac_gt_2m': float(np.mean(err > 2))},
               'n_husky_in_patch': len(flagged), 'husky_in_patch_ids': flagged,
               'undetected_ids': [r['patch_id'] for r in per if not r['detected']]}
    if a.views:
        summary.update(n_extra_views_checked=n_views, n_husky_in_view=len(view_flags), husky_in_view=view_flags)
    a.out.mkdir(parents=True, exist_ok=True)
    out = a.out / f'registration_{a.name}.json'
    out.write_text(json.dumps({'summary': summary, 'samples': per}, indent=2))
    print(json.dumps(summary, indent=2)[:1500])
    print(f'wrote {out}')


if __name__ == '__main__':
    raise SystemExit(main())
