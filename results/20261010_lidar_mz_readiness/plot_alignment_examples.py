"""Visual check of pre-traversal LiDAR patch association; no model fit."""
import csv
import gzip
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


CASES = [
    ('s1', 'P1', 45, 'datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables/platform__odom.csv.gz'),
    ('s1', 'P2', 60, 'datasets/field/20260926_jackal_outdoor_s1/clean_v1/tables/platform__odom.csv.gz'),
    ('s2', 'P1', 45, 'datasets/field/20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables/platform__odom.csv.gz'),
    ('s2', 'P2', 60, 'datasets/field/20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables/platform__odom.csv.gz'),
]


def read(path):
    op = gzip.open if str(path).endswith('.gz') else open
    with op(path, 'rt') as f:
        return list(csv.DictReader(f))


fig, axes = plt.subplots(2, 2, figsize=(10, 9), constrained_layout=True)
for ax, (session, run, unit, odom_path) in zip(axes.flat, CASES):
    data = read(Path(__file__).parent / f'{session}_features_EXPLORATORY.csv')
    row = next(r for r in data if r['run'] == run and int(r['unit']) == unit)
    assert row['valid'] == '1'
    with np.load(row['scan_file']) as a:
        p = a['xyz'].copy()
    od = read(odom_path); ot = np.array([float(r['t']) for r in od])
    x = np.array([float(r['x']) for r in od]); y = np.array([float(r['y']) for r in od])
    yaw = np.unwrap(np.array([float(r['yaw']) for r in od])); ts = float(row['scan_t'])
    sx, sy, sw = np.interp(ts, ot, x), np.interp(ts, ot, y), np.interp(ts, ot, yaw)
    labels_path = Path('results/20261004_jackal_s1_s2_labels') / ('s1_asphalt_patch_1p5m.csv' if session == 's1' else 's2_grass_patch_1p5m.csv')
    lab = next(r for r in read(labels_path) if r['run'] == run and int(r['unit']) == unit)
    dx, dy = float(lab['x'])-sx, float(lab['y'])-sy
    cx = np.cos(sw)*dx + np.sin(sw)*dy; cy = -np.sin(sw)*dx + np.cos(sw)*dy
    a = float(lab['yaw'])-sw; c, s = np.cos(a), np.sin(a)
    corners = np.array([[-.75,-.75],[.75,-.75],[.75,.75],[-.75,.75],[-.75,-.75]])
    xy = corners @ np.array([[c,-s],[s,c]]).T + [cx,cy]
    near = np.hypot(p[:,0]-cx,p[:,1]-cy)<3
    ax.scatter(p[near,0],p[near,1],c=p[near,2],s=.8,cmap='terrain',vmin=-.5,vmax=.1,rasterized=True)
    ax.plot(xy[:,0],xy[:,1],'r-',lw=2,label='future 1.5 m patch')
    ax.plot([0],[0],'kx',label='LiDAR origin')
    ax.set_aspect('equal');ax.set_xlim(cx-3,cx+3);ax.set_ylim(cy-3,cy+3)
    ax.set_title(f'{session} {run} #{unit}: lead {float(row["lead_s"]):.2f}s, {row["n_points"]} points')
    ax.set_xlabel('sensor x / m');ax.set_ylabel('sensor y / m')
axes.flat[0].legend(loc='lower left',fontsize=8)
out=Path(__file__).parent/'alignment_examples.png'
fig.savefig(out,dpi=140)
print(out)
