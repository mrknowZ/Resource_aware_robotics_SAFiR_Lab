#!/usr/bin/env python3
"""Plain drone top view (no overlays) of the held-out track, the same area as the cost maps / drive plans on slide 3 and 8.
Stitched from the 9 nadir drone frames at 20 m (results/20260926_test_track_heldout/frames) with the same homography and
nearest-frame-centre rule as results/20260930_costmap_heldout/make_figures.py, but at 0.05 m per pixel instead of 0.25 m.
North is up. Output: heldout_track_topview.png (+ _axes.png with East/North metres) and
heldout_track_topview_64px_per_1p5m.png (training resolution, for features_patches.py).
Run: .venv-terrain/bin/python results/20261005_week08_presentation/topview/make_topview.py"""
import json, math, pathlib, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
from ml.costmap.costmap import nadir_world_to_pixel
OUT = pathlib.Path(__file__).parent
C = R / 'results/20260930_costmap_heldout/seed0/resnet18'
x0, y0, cell, rows, cols = np.load(C / 'costmap.npz')['grid']
E0, E1, N0, N1 = x0, x0 + int(cols) * cell, y0, y0 + int(rows) * cell
def mosaic(res):
    gx, gy = np.meshgrid(np.arange(E0, E1, res) + res / 2, np.arange(N1, N0, -res) - res / 2)   # row 0 = north
    mos = np.zeros(gx.shape + (3,), np.uint8); best = np.full(gx.shape, np.inf)
    for f in json.loads((C / 'patches.json').read_text())['frames']:
        im = np.asarray(Image.open(R / f['path']).convert('RGB')); n0, e0 = f['drone_husky_frame_ned'][:2]
        H = nadir_world_to_pixel((e0, n0), math.radians(f['yaw_deg']), f['m_per_px'], im.shape[1], im.shape[0])
        q = H @ np.stack([gx.ravel(), gy.ravel(), np.ones(gx.size)]); u = (q[0] / q[2]).reshape(gx.shape); v = (q[1] / q[2]).reshape(gx.shape)
        ok = (u >= 0) & (v >= 0) & (u < im.shape[1] - 1) & (v < im.shape[0] - 1)
        d = np.hypot(gx - e0, gy - n0); take = ok & (d < best)
        mos[take] = im[v[take].astype(int), u[take].astype(int)]; best[take] = d[take]
        print('frame', f['path'], 'm/px', round(f['m_per_px'], 4))
    return mos, best


mos, best = mosaic(0.05)
Image.fromarray(mos).save(OUT / 'heldout_track_topview.png')
fig, ax = plt.subplots(figsize=(6, 6 * (N1 - N0) / (E1 - E0)))
ax.imshow(mos, extent=[E0, E1, N0, N1]); ax.set_xlabel('East (m)'); ax.set_ylabel('North (m)')
ax.set_title('Drone top view, held-out track (20 m, stitched)', fontsize=10)
fig.savefig(OUT / 'heldout_track_topview_axes.png', dpi=150, bbox_inches='tight', facecolor='white')
hi, _ = mosaic(1.5 / 64)          # training resolution: 64 px per 1.5 m patch (used by features_patches.py)
Image.fromarray(hi).save(OUT / 'heldout_track_topview_64px_per_1p5m.png')
print('wrote', mos.shape, hi.shape, 'extent E', E0, E1, 'N', N0, N1, 'empty px', int((best == np.inf).sum()))
