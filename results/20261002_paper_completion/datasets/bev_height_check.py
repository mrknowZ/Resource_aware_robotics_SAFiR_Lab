"""Estimate the flat-ground BEV registration error of every front view (label-blind, read-only). W2, 2026-10-02.
usage: python3 bev_height_check.py BYVIEW_DATASET_NAME DRONE_DATASET_NAME OUT_JSON
The BEV plane of a frame = median vehicle z over +-1 s at the frame time + 0.389 m (front_bev.build_front_images).
The ground under the patch is estimated by the vehicle z when the robot later stands on it (sample t; includes wheel
bounce on rocks, so this OVERestimates on rough ground). A ground point dz above the plane, seen at horizontal distance
d from a camera h = 0.78 m above the plane, is drawn at d*(1 - dz/h), i.e. displaced by ~d*dz/h along the view."""
import json, sys
from collections import defaultdict
import numpy as np
R = '/home/holetown/resource_aware_exploration/datasets/'
d = json.load(open(R + sys.argv[1] + '/dataset/dataset.json'))
cap = {i['run_id']: i['capture'] for i in json.load(open(R + sys.argv[2] + '/imports.json'))}
veh = {r: np.loadtxt(c + '/Husky1/pose_world_frame.txt') for r, c in cap.items()}
H = 0.78
rows, by = [], defaultdict(list)
for r in d['samples']:
    v = veh[r['run_id']]
    zp = np.interp(r['t'], v[:, 0], v[:, 3])
    zplane = np.median(v[np.abs(v[:, 0] - r['image_time_mapped']) <= 1.0, 3])
    dz = float(-(zp - zplane)); shift = float(r['camera_distance_m'] * dz / H)
    rows.append({'patch_id': r['patch_id'], 'camera_distance_m': r['camera_distance_m'], 'ground_dz_est_m': dz,
                 'implied_shift_m': shift})
    by[r.get('distance_bin_m')].append(abs(shift))
summ = {str(k): {'n': len(a), 'median_abs_shift_m': float(np.median(a)), 'p90_abs_shift_m': float(np.percentile(a, 90))}
        for k, a in sorted(by.items())}
json.dump({'summary_per_distance_bin_m': summ, 'note': __doc__, 'views': rows}, open(sys.argv[3], 'w'), indent=1)
print(json.dumps(summ))
