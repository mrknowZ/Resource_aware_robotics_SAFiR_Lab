#!/usr/bin/env python3
"""Extract PRE-TRAVERSAL VLP-16 geometry at saved 1.5 m Jackal patch locations.

This is an offline input-table builder, not a LiDAR->Mz evaluation. The nominal
TF is base_link -> lidar3d_0_laser = (0, 0, 0.0377) m, identity rotation in the
session-2 saved URDF/TF. The planar association uses odometry x/y/yaw; slope
and motion-compensation errors remain unknown. Refuses an existing output.
All missing/invalid geometry remains missing with a validity flag; no synthetic
feature values are generated. No ROS process or robot is touched.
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
import gzip
import json
from pathlib import Path

import numpy as np


FEATURES = ('mean_ground_height_m', 'std_ground_height_m', 'height_range_m',
            'slope_along_deg', 'slope_cross_deg', 'plane_residual_m',
            'roughness_m', 'step_obstacle_height_m', 'point_density_m2',
            'validity_ratio', 'local_clearance_m')


def rows(path):
    opener = gzip.open if str(path).endswith('.gz') else open
    with opener(path, 'rt', newline='') as f:
        return list(csv.DictReader(f))


def geometry(points, centre_xy, patch_yaw, *, patch_m=1.5, cell_m=0.25, min_points=30):
    """Features for a patch footprint in the scan's sensor frame (x forward, y left)."""
    p = np.asarray(points, float)
    p = p[np.isfinite(p).all(axis=1)]
    c, s = np.cos(patch_yaw), np.sin(patch_yaw)
    dx = p[:, 0] - centre_xy[0]; dy = p[:, 1] - centre_xy[1]
    f = c * dx + s * dy; l = -s * dx + c * dy
    inside = (np.abs(f) <= patch_m / 2) & (np.abs(l) <= patch_m / 2)
    q, f, l = p[inside], f[inside], l[inside]
    out = dict(n_points=int(len(q)), valid=0, reason='too_few_points')
    out.update({k: None for k in FEATURES})
    if len(q) < min_points:
        return out
    # Lower returns approximate the ground and reject tall grass/objects. This
    # is a fixed geometric heuristic, not tuned on Mz. Validate visually.
    ground = q[:, 2] <= np.quantile(q[:, 2], 0.65)
    if ground.sum() < min_points // 2:
        out['reason'] = 'too_few_ground_candidates'; return out
    X = np.c_[f[ground], l[ground], np.ones(int(ground.sum()))]
    z = q[ground, 2]
    if np.linalg.matrix_rank(X) < 3:
        out['reason'] = 'unidentifiable_plane'; return out
    beta = np.linalg.lstsq(X, z, rcond=None)[0]
    resid = z - X @ beta
    # Trim high residuals once, with an absolute floor so flat fixtures work.
    keep = np.abs(resid) <= max(0.08, np.quantile(np.abs(resid), 0.85))
    if keep.sum() >= min_points // 2 and np.linalg.matrix_rank(X[keep]) == 3:
        beta = np.linalg.lstsq(X[keep], z[keep], rcond=None)[0]
        resid = z[keep] - X[keep] @ beta
    nz = int(np.ceil(patch_m / cell_m))
    ix = np.clip(((f + patch_m / 2) / cell_m).astype(int), 0, nz - 1)
    iy = np.clip(((l + patch_m / 2) / cell_m).astype(int), 0, nz - 1)
    coverage = len(np.unique(ix * nz + iy)) / (nz * nz)
    ground_z = z[keep] if keep.sum() >= min_points // 2 else z
    ground_pred_all = np.c_[f, l, np.ones(len(q))] @ beta
    obstacle = q[:, 2] - ground_pred_all
    obs = obstacle > 0.25
    out.update(valid=1, reason='',
               mean_ground_height_m=float(np.mean(ground_z)),
               std_ground_height_m=float(np.std(ground_z)),
               height_range_m=float(np.quantile(ground_z, 0.95) - np.quantile(ground_z, 0.05)),
               slope_along_deg=float(np.degrees(np.arctan(beta[0]))),
               slope_cross_deg=float(np.degrees(np.arctan(beta[1]))),
               plane_residual_m=float(np.sqrt(np.mean(resid ** 2))),
               roughness_m=float(np.median(np.abs(resid))),
               step_obstacle_height_m=float(max(0, np.quantile(obstacle, 0.95))),
               point_density_m2=float(len(q) / patch_m ** 2),
               validity_ratio=float(coverage),
               local_clearance_m=float(np.min(np.hypot(f[obs], l[obs]))) if obs.any() else None)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--labels', required=True, type=Path)
    ap.add_argument('--index', required=True, type=Path)
    ap.add_argument('--clouds', required=True, type=Path)
    ap.add_argument('--odom', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--lead-s', type=float, default=3.0)
    ap.add_argument('--max-scan-gap-s', type=float, default=0.4)
    ap.add_argument('--max-rows', type=int, default=0, help='diagnostic subset; 0 means all')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    if a.out.exists() and not a.overwrite:
        ap.error(f'output exists: {a.out}; refusing to overwrite')
    if a.lead_s <= a.max_scan_gap_s or a.max_scan_gap_s <= 0:
        ap.error('lead time must exceed scan tolerance, both positive')
    lab = rows(a.labels)
    if a.max_rows:
        lab = lab[:a.max_rows]
    index = rows(a.index)
    odom = rows(a.odom)
    st = np.array([float(r['t']) for r in index]); order = np.argsort(st)
    st = st[order]; index = [index[i] for i in order]
    ot = np.array([float(r['t']) for r in odom]); ox = np.array([float(r['x']) for r in odom]); oy = np.array([float(r['y']) for r in odom])
    ow = np.unwrap(np.array([float(r['yaw']) for r in odom]))
    fields = ('session','run','surface','direction','unit','patch_id','t_start','scan_t','lead_s',
              'scan_file','scan_frame','Mz','n_points','valid','reason') + FEATURES
    output = []
    for row in lab:
        t0 = float(row['t_start']); target = t0 - a.lead_s
        k = int(np.searchsorted(st, target)); candidates = [j for j in (k-1,k) if 0 <= j < len(st)]
        chosen = min(candidates, key=lambda j: abs(st[j]-target)) if candidates else None
        base = {key: row.get(key, '') for key in ('session','run','surface','direction','unit','t_start','Mz')}
        base['patch_id'] = f"{row['session']}_{row['run']}_{int(row['unit']):05d}"
        base.update(scan_t='', lead_s='', scan_file='', scan_frame='', n_points=0, valid=0, reason='no_pretraversal_scan')
        base.update({key: '' for key in FEATURES})
        if chosen is None or abs(st[chosen] - target) > a.max_scan_gap_s or st[chosen] >= t0:
            output.append(base); continue
        scan = index[chosen]; path = a.clouds / f"{scan['file']}.npz"
        if not path.exists():
            base['reason'] = 'missing_cloud_file'; output.append(base); continue
        with np.load(path) as arr:
            frame = str(arr['frame_id'])
            if frame != 'lidar3d_0_laser':
                base['reason'] = 'unexpected_scan_frame'; base['scan_frame'] = frame; output.append(base); continue
            p = arr['xyz'].copy()
        sx = np.interp(st[chosen], ot, ox); sy = np.interp(st[chosen], ot, oy)
        syaw = np.interp(st[chosen], ot, ow)
        dx = float(row['x']) - sx; dy = float(row['y']) - sy
        centre = (np.cos(syaw)*dx + np.sin(syaw)*dy, -np.sin(syaw)*dx + np.cos(syaw)*dy)
        rel_yaw = float(row['yaw']) - syaw
        feat = geometry(p, centre, rel_yaw)
        base.update(scan_t=st[chosen], lead_s=t0-st[chosen], scan_file=str(path), scan_frame=frame)
        base.update(feat); output.append(base)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(output)
    valid = sum(int(r['valid']) for r in output)
    print(json.dumps(dict(rows=len(output), valid=valid, invalid=len(output)-valid, out=str(a.out))))


if __name__ == '__main__':
    main()
