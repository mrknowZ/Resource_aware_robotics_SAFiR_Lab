"""Figures for the cost-map drive test (final set). Run: .venv-terrain/bin/python results/20260930_costmap_drive_test/make_figures.py"""
import json, pathlib
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R = pathlib.Path(__file__).resolve().parents[2]; D = pathlib.Path(__file__).parent
s = json.loads((D/'analysis_final/drive_test_summary.json').read_text())
z = np.load(R/'results/20260930_costmap_heldout/seed0/dinov2/costmap.npz'); x0, y0, cell, rows, cols = z['grid']
ob = np.load(D/'plan_dinov2_s0_inflate2p5/obstacles.npz')
ext = [x0, x0 + cols*cell, y0, y0 + rows*cell]
lay = json.loads((R/'results/20260926_test_track_heldout/layout.json').read_text())
COL = {'coarse_rock': '#B03A2E', 'fine_gravel': '#CEA434', 'smooth': '#1B8FD2'}
fig, ax = plt.subplots(1, 2, figsize=(14, 7.5), gridspec_kw={'width_ratios': [1, 1.25]})
a = ax[0]
a.imshow(np.ma.masked_invalid(z['mean']), origin='lower', extent=ext, cmap='magma', vmin=0, vmax=1.6)
over = np.zeros(z['mean'].shape + (4,)); over[ob['raw'] & ~ob['driven']] = [0, 1, 1, .8]; over[ob['fence']] = [1, 1, 1, .35]
a.imshow(over, origin='lower', extent=ext)
for st in lay['strips']:
    n = [p[0] for p in st['polygon_ne_m']]; e = [p[1] for p in st['polygon_ne_m']]
    a.add_patch(Rectangle((min(e), min(n)), max(e)-min(e), max(n)-min(n), fill=False, ec=COL[st['surface']], lw=1.5))
for d in s['drives']:
    p = np.loadtxt(R/d['capture']/'Husky1/pose_world_frame.txt')
    a.plot(p[:, 2], p[:, 1], '-', c='w' if d['path_name'] == 'straight' else 'c', lw=1.4, alpha=.9)
stuck = np.loadtxt(R/'experiments/20260930_233336_cmf_straight03_capture/Husky1/pose_world_frame.txt')
a.plot(stuck[-1, 2], stuck[-1, 1], 'X', c='red', ms=12, mec='k', label='straight run stuck in rock')
a.plot([], [], 'w-', label='straight drives (3)'); a.plot([], [], 'c-', label='planned drives (3)')
a.legend(loc='lower right', fontsize=8); a.set_xlabel('East (m)'); a.set_ylabel('North (m)'); a.set_aspect('equal')
a.set_title('Driven routes on the DINOv2 cost map\n(cyan blobs = obstacles from depth, white = fence zone)', fontsize=10)
b = ax[1]
names = [f"{d['path_name']}\n{pathlib.Path(d['capture']).name[9:15]}" for d in s['drives']]
meas = [d['measured_Mz_x_m'] for d in s['drives']]; pred = [d['predicted_Mz_x_m'] for d in s['drives']]
x = np.arange(len(names)); w = .38
b.bar(x - w/2, meas, w, color='#0E1F33', label='measured by the robot (IMU)')
b.bar(x + w/2, pred, w, color='#CEA434', label='predicted by the map along the same route')
for i, v in enumerate(meas): b.text(i - w/2, v + .3, f'{v:.1f}', ha='center', fontsize=9)
b.set_xticks(x, names, fontsize=8); b.set_ylabel('total roughness along the drive (Mz × m)')
b.legend(fontsize=9); b.grid(axis='y', alpha=.3)
sm = np.mean([d['measured_Mz_x_m'] for d in s['drives'] if d['path_name'] == 'straight'])
pm = np.mean([d['measured_Mz_x_m'] for d in s['drives'] if d['path_name'] == 'planned'])
ls = np.mean([d['track_length_m'] for d in s['drives'] if d['path_name'] == 'straight'])
lp = np.mean([d['track_length_m'] for d in s['drives'] if d['path_name'] == 'planned'])
b.set_title(f'Planned path: {pm:.1f} vs straight {sm:.1f} Mz × m measured ({100*(1-pm/sm):.0f} % less),\n'
            f'for a {100*(lp/ls-1):.0f} % longer drive', fontsize=10)
fig.suptitle('Drive test on the held-out track (simulation): does the planned path really avoid the rough ground?', fontweight='bold')
fig.tight_layout(); fig.savefig(D/'drive_test.png', dpi=130); plt.close(fig)
