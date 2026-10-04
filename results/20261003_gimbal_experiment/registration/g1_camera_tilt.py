#!/usr/bin/env python3
"""E5 G1: render-time residual camera tilt from nadir over ALL drone images of the VALID gimballed captures.

Selection = build_datasets.sh's rule (experiments/20261003_*_pg{L}_run*_capture, check.json without gate failures,
metadata drone_camera starts with 'software gimbal', latest attempt per run index). Reads Drone1/camera_pose.txt:
column 9 (1-based) = camera tilt from nadir at render time (from the ImageResponse), column 10 = drone tilt.
Also lists the captures that were NOT selected (and why) and their tilt, for transparency. Read-only.
usage: g1_camera_tilt.py [--out g1_camera_tilt.json]   (run from the repo root)"""
import glob, json, os, sys
import numpy as np

out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
res = {'rule': 'G1 holds if median < 0.5 deg and p95 < 1.5 deg over all drone images', 'locations': {}, 'not_selected': []}
allcam, alldrone = [], []
for L in 'DCA':
    best = {}
    for d in sorted(glob.glob(f'experiments/20261003_*_pg{L}_run*_capture')):
        run = os.path.basename(d).split('_', 2)[2].rsplit('_capture', 1)[0]
        why = None
        try:
            c = json.load(open(f'{d}/check.json'))
            if c.get('gate_failures'):
                why = f'gate failures {c["gate_failures"]}'
        except FileNotFoundError:
            why = 'no check.json'
        if why is None:
            m = json.load(open(f'{d}/metadata.json'))
            if not str(m.get('drone_camera', '')).startswith('software gimbal'):
                why = 'not gimballed'
        if why:
            res['not_selected'].append({'capture': d, 'reason': why}); continue
        if run in best:
            res['not_selected'].append({'capture': best[run], 'reason': f'superseded by later attempt {d}'})
        best[run] = d
    cam, drone, per_run = [], [], {}
    for run, d in sorted(best.items()):
        a = np.loadtxt(f'{d}/Drone1/camera_pose.txt', ndmin=2)
        n_img = len(glob.glob(f'{d}/Drone1/rgb/*'))
        per_run[run] = {'capture': d, 'n_rows': int(len(a)), 'n_rgb_files': n_img,
                        'cam_tilt_median': float(np.median(a[:, 8])), 'cam_tilt_p95': float(np.percentile(a[:, 8], 95)),
                        'cam_tilt_max': float(a[:, 8].max()), 'drone_tilt_median': float(np.median(a[:, 9])),
                        'drone_tilt_max': float(a[:, 9].max())}
        cam += list(a[:, 8]); drone += list(a[:, 9])
    if not cam:
        continue
    cam, drone = np.array(cam), np.array(drone)
    allcam += list(cam); alldrone += list(drone)
    res['locations'][L] = {'n_runs': len(best), 'n_images': int(cam.size), 'cam_tilt_median': float(np.median(cam)),
                           'cam_tilt_p95': float(np.percentile(cam, 95)), 'cam_tilt_max': float(cam.max()),
                           'drone_tilt_median': float(np.median(drone)), 'drone_tilt_p95': float(np.percentile(drone, 95)),
                           'drone_tilt_max': float(drone.max()), 'frac_drone_tilt_gt3': float(np.mean(drone > 3)),
                           'spearman_cam_vs_drone_tilt': float(__import__('scipy.stats', fromlist=['x']).spearmanr(cam, drone)[0]),
                           'runs': per_run}
c, dr = np.array(allcam), np.array(alldrone)
res['overall'] = {'n_images': int(c.size), 'cam_tilt_median': float(np.median(c)), 'cam_tilt_p95': float(np.percentile(c, 95)),
                  'cam_tilt_max': float(c.max()), 'drone_tilt_median': float(np.median(dr)),
                  'drone_tilt_p95': float(np.percentile(dr, 95)), 'drone_tilt_max': float(dr.max())}
res['G1_holds'] = bool(res['overall']['cam_tilt_median'] < 0.5 and res['overall']['cam_tilt_p95'] < 1.5)
res['G1_holds_every_location'] = all(v['cam_tilt_median'] < 0.5 and v['cam_tilt_p95'] < 1.5 for v in res['locations'].values())
print(f"{'loc':4} {'runs':>4} {'imgs':>5} | cam tilt med/p95/max | drone tilt med/p95/max (>3deg)")
for L, v in res['locations'].items():
    print(f"{L:4} {v['n_runs']:4d} {v['n_images']:5d} | {v['cam_tilt_median']:.3f} / {v['cam_tilt_p95']:.3f} / {v['cam_tilt_max']:.3f} | "
          f"{v['drone_tilt_median']:.2f} / {v['drone_tilt_p95']:.2f} / {v['drone_tilt_max']:.2f} ({100*v['frac_drone_tilt_gt3']:.0f}%)")
o = res['overall']
print(f"all  {'':4} {o['n_images']:5d} | {o['cam_tilt_median']:.3f} / {o['cam_tilt_p95']:.3f} / {o['cam_tilt_max']:.3f} | "
      f"{o['drone_tilt_median']:.2f} / {o['drone_tilt_p95']:.2f} / {o['drone_tilt_max']:.2f}")
print('G1 holds (overall):', res['G1_holds'], ' at every location:', res['G1_holds_every_location'])
for n in res['not_selected']:
    print('not selected:', n['capture'], '-', n['reason'])
if out:
    json.dump(res, open(out, 'w'), indent=1)
