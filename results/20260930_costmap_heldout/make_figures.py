"""Figures + strip-interior scores for the held-out cost maps. Reads only this folder's outputs, the frames and layout.
Run: .venv-terrain/bin/python results/20260930_costmap_heldout/make_figures.py"""
import json, math, pathlib, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from ml.costmap.costmap import nadir_world_to_pixel
D = pathlib.Path(__file__).parent
MODELS = ['resnet18', 'dinov2', 'dinov3']; NAMES = {'resnet18': 'ResNet18', 'dinov2': 'DINOv2', 'dinov3': 'DINOv3'}
STRIPS = ['smooth', 'fine_gravel', 'coarse_rock']
layout = json.loads((R/'results/20260926_test_track_heldout/layout.json').read_text())

def load(seed, m):
    z = np.load(D/f'seed{seed}/{m}/costmap.npz', allow_pickle=False)
    x0, y0, cell, rows, cols = z['grid']; return z, (x0, y0, cell, int(rows), int(cols))

# strip interiors: 2.5 m (half a patch) inside each strip edge, so no footprint reaches the neighbour
interior = {}
for seed in (0, 1, 2):
    for m in MODELS:
        z, (x0, y0, cell, rows, cols) = load(seed, m)
        gx, gy = np.meshgrid(x0 + (np.arange(cols) + .5) * cell, y0 + (np.arange(rows) + .5) * cell)
        for s in layout['strips']:
            n = [p[0] for p in s['polygon_ne_m']]; e = [p[1] for p in s['polygon_ne_m']]
            msk = (gy >= min(n) + 2.5) & (gy <= max(n) - 2.5) & (gx >= min(e) + 2.5) & (gx <= max(e) - 2.5) & np.isfinite(z['mean'])
            interior.setdefault(m, {}).setdefault(s['surface'], []).append(float(z['mean'][msk].mean()))
truth = json.loads((D/'seed0/dinov2/map_scores.json').read_text())['truth']
out = {m: {s: {'seeds': v, 'mean': float(np.mean(v)), 'measured_median': truth[s]['median']} for s, v in d.items()} for m, d in interior.items()}
(D/'interior_scores.json').write_text(json.dumps(out, indent=1))
for m in MODELS: print(m, {s: round(out[m][s]['mean'], 3) for s in STRIPS})

# aerial mosaic on the same grid (nearest frame centre)
pa = json.loads((D/'seed0/dinov2/patches.json').read_text())
z, (x0, y0, cell, rows, cols) = load(0, 'dinov2')
gx, gy = np.meshgrid(x0 + (np.arange(cols) + .5) * cell, y0 + (np.arange(rows) + .5) * cell)
mos = np.zeros((rows, cols, 3), np.uint8); best = np.full((rows, cols), np.inf)
for f in pa['frames']:
    im = np.asarray(Image.open(R/f['path']).convert('RGB')); n0, e0 = f['drone_husky_frame_ned'][:2]
    H = nadir_world_to_pixel((e0, n0), math.radians(f['yaw_deg']), f['m_per_px'], im.shape[1], im.shape[0])
    q = H @ np.stack([gx.ravel(), gy.ravel(), np.ones(gx.size)]); u = (q[0]/q[2]).reshape(gx.shape); v = (q[1]/q[2]).reshape(gx.shape)
    ok = (u >= 0) & (v >= 0) & (u < im.shape[1] - 1) & (v < im.shape[0] - 1)
    d = np.hypot(gx - e0, gy - n0); take = ok & (d < best)
    mos[take] = im[v[take].astype(int), u[take].astype(int)]; best[take] = d[take]
ext = [x0, x0 + cols * cell, y0, y0 + rows * cell]
COL = {'coarse_rock': '#B03A2E', 'fine_gravel': '#CEA434', 'smooth': '#1B8FD2'}
def outline(a):
    for s in layout['strips']:
        n = [p[0] for p in s['polygon_ne_m']]; e = [p[1] for p in s['polygon_ne_m']]
        a.add_patch(Rectangle((min(e), min(n)), max(e) - min(e), max(n) - min(n), fill=False, ec=COL[s['surface']], lw=1.6))
def paths(a, m, seed=0):
    pl = json.loads((D/f'seed{seed}/{m}/plans.json').read_text())
    for k, st, lab in [('straight', 'w--', 'straight line'), ('dijkstra_w0.1', 'c-', 'planned (w = 0.1)')]:
        xy = np.array(pl['paths'][k]['xy_en']); a.plot(xy[:, 0], xy[:, 1], st, lw=2.2, label=lab)
    a.plot(*pl['start_xy_en'], 'o', c='lime', ms=8, mec='k'); a.plot(*pl['goal_xy_en'], '*', c='yellow', ms=14, mec='k')
robot = pa['robot_xy_en']

fig, ax = plt.subplots(1, 4, figsize=(17, 5.6))
ax[0].imshow(mos, origin='lower', extent=ext); outline(ax[0])
ax[0].plot(*robot, 'x', c='w', ms=10, mew=2); ax[0].set_title('Drone view (held-out track, 20 m)\nred rock · gold gravel · blue smooth', fontsize=10)
for a, m in zip(ax[1:], MODELS):
    z, _ = load(0, m); im = a.imshow(np.ma.masked_invalid(z['mean']), origin='lower', extent=ext, cmap='magma', vmin=0, vmax=1.6)
    outline(a); paths(a, m); a.set_title(f'{NAMES[m]}: predicted Mz (seed 0)', fontsize=10)
ax[1].legend(loc='lower right', fontsize=8)
for a in ax: a.set_xlabel('East (m)'); a.set_aspect('equal')
ax[0].set_ylabel('North (m)')
fig.colorbar(im, ax=ax, shrink=.7, label='predicted Mz (roughness)')
fig.suptitle('Cost maps on the held-out track (never seen in training) and Dijkstra paths', fontweight='bold', y=0.98)
fig.savefig(D/'costmaps_heldout.png', dpi=140, bbox_inches='tight'); plt.close(fig)

fig, a = plt.subplots(figsize=(9, 4.6)); w = .2; xs = np.arange(3)
a.bar(xs - 1.5 * w, [truth[s]['median'] for s in STRIPS], w, color='#0E1F33', label='measured (median of driven patches)')
for i, m in enumerate(MODELS):
    v = [out[m][s]['mean'] for s in STRIPS]; lo = [min(out[m][s]['seeds']) for s in STRIPS]; hi = [max(out[m][s]['seeds']) for s in STRIPS]
    a.bar(xs + (i - .5) * w, v, w, color=['#1B8FD2', '#CEA434', '#7A9CC6'][i], label=f'{NAMES[m]} map (strip interior, 3 seeds)',
          yerr=[np.subtract(v, lo), np.subtract(hi, v)], capsize=3)
a.set_xticks(xs, ['smooth', 'fine gravel', 'coarse rock']); a.set_ylabel('Mz'); a.legend(fontsize=8); a.grid(axis='y', alpha=.3)
a.set_title('Map value inside each strip vs what the robot measured', fontweight='bold')
fig.tight_layout(); fig.savefig(D/'map_vs_measured.png', dpi=150); plt.close(fig)
