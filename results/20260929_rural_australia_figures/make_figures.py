"""Figures for the Rural Australia Example_01 road run (2026-09-24). Reads the capture and its check file only.
Run: .venv-terrain/bin/python results/20260929_rural_australia_figures/make_figures.py"""
import json, pathlib
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]
E = R / 'experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture'
OUT = pathlib.Path(__file__).parent
chk = json.load(open(E / 'check_20260926_013725.json'))  # label-default Welch, 1-15 Hz
BOUND = 8.0  # section boundary, measured on the 60 m survey (+-1 m)
C_A, C_B = '#1B8FD2', '#CEA434'

# distance along the track = cumulative horizontal path (same rule as check_capture.py)
p = np.loadtxt(E / 'Husky1/pose_world_frame.txt')
st = np.hypot(np.diff(p[:, 1]), np.diff(p[:, 2])); st[st < 1e-3] = 0
dist = np.concatenate([[0], np.cumsum(st)])
imu = np.loadtxt(E / 'Husky1/imu.txt')
keep = np.concatenate([[True], np.any(np.diff(imu[:, 1:], axis=0) != 0, axis=1)])  # genuine updates only
imu = imu[keep]
d_imu = np.interp(imu[:, 0], p[:, 0], dist)
m = (d_imu > 0.3) & (d_imu < dist[-1] - 0.3)

# 1: raw signals along the road
fig, ax = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True)
for a, y, lab in [(ax[0], imu[m, 3] - np.median(imu[m, 3]), 'vertical accel.\n(m/s², mean removed)'),
                  (ax[1], imu[m, 5], 'pitch rate (rad/s)')]:
    a.axvspan(0, BOUND, color=C_A, alpha=.08); a.axvspan(BOUND, dist[-1], color=C_B, alpha=.10)
    a.plot(d_imu[m], y, lw=.8, color='#0E1F33'); a.set_ylabel(lab); a.grid(alpha=.25)
    a.axvline(BOUND, color='grey', ls='--', lw=1)
ax[0].text(3.5, ax[0].get_ylim()[1]*.8, 'south-east section', ha='center', color=C_A, fontweight='bold')
ax[0].text(15, ax[0].get_ylim()[1]*.8, 'north-west section', ha='center', color='#8a6a10', fontweight='bold')
ax[1].set_xlabel('distance along the road (m)')
fig.suptitle('Rural Australia road run: what the Husky felt (IMU, genuine updates)', fontweight='bold')
fig.tight_layout(); fig.savefig(OUT / 'ra_imu_along_road.png', dpi=160); plt.close(fig)

# 2: Mz per 2 m window
w = [(k, v) for k, v in chk['segments'].items() if k.startswith('win_') and v['end_m'] <= 22]
x = [(v['start_m'] + v['end_m']) / 2 for _, v in w]; mz = [v['Mz'] for _, v in w]
col = ['#bbbbbb' if (v['start_m'] == 0 or v['end_m'] >= 22) else (C_A if v['end_m'] <= BOUND else C_B) for _, v in w]
fig, a = plt.subplots(figsize=(10, 4.2))
a.bar(x, mz, width=1.7, color=col)
a.set_yscale('log'); a.axvline(BOUND, color='grey', ls='--', lw=1)
a.set_xlabel('distance along the road (m)'); a.set_ylabel('Mz = ln(1 + band power), log scale')
a.set_title('Vibration label Mz per 2 m  (grey = start / stop, excluded)', fontweight='bold')
sA, sB = chk['segments']['asphalt_1_7m']['Mz'], chk['segments']['gravel_9_21m']['Mz']
a.text(.01, .95, f'south-east 1–7 m: Mz {sA:.5f}\nnorth-west 9–21 m: Mz {sB:.5f}  ({sB/sA:.1f}×)',
       transform=a.transAxes, va='top', fontsize=10, bbox=dict(fc='white', ec='#cccccc'))
a.grid(alpha=.25, axis='y'); fig.tight_layout(); fig.savefig(OUT / 'ra_mz_per_2m.png', dpi=160); plt.close(fig)

# 3: scale compared with the rock track (same 1-15 Hz label; medians from results/20260928_momega_eval/RESULTS.md)
lab = ['RA south-east', 'RA north-west', 'Rock track\nsmooth', 'Rock track\nfine gravel', 'Rock track\ncoarse rock']
val = [sA, sB, 0.012, 0.715, 1.619]
fig, a = plt.subplots(figsize=(10, 4.2))
b = a.bar(lab, val, color=[C_A, C_B, '#9fb3c8', '#6c8aa8', '#0E1F33'])
a.set_yscale('log'); a.set_ylabel('Mz (log scale)')
for r, v in zip(b, val): a.text(r.get_x() + r.get_width()/2, v*1.25, f'{v:.4f}' if v < .01 else f'{v:.3f}', ha='center', fontsize=10)
a.set_ylim(1e-4, 5); a.grid(alpha=.25, axis='y')
a.set_title('Rural Australia vs the rock track: the whole RA road is smoother than "smooth"', fontweight='bold')
fig.tight_layout(); fig.savefig(OUT / 'ra_vs_rock_track_mz.png', dpi=160); plt.close(fig)

# 4: what the camera saw
ims = [(R/'results/20260924_ra01_test/evidence/spawn_check_60m.jpg', '60 m: road looks pale (far-distance render)'),
       (R/'results/20260924_ra01_test/evidence/spawn_check_40m.jpg', '40 m: same spot, dark asphalt'),
       (R/'results/20260924_ra01_test/evidence/frame_20m_start_section.jpg', '20 m capture: south-east section'),
       (R/'results/20260924_ra01_test/evidence/frame_20m_end_section.jpg', '20 m capture: north-west section')]
fig, ax = plt.subplots(1, 4, figsize=(16, 4.5))
for a, (f, t) in zip(ax, ims):
    a.imshow(Image.open(f)); a.set_title(t, fontsize=10); a.axis('off')
fig.suptitle('What the drone saw: both sections look like the same asphalt at capture height', fontweight='bold')
fig.tight_layout(); fig.savefig(OUT / 'ra_camera_views.png', dpi=130); plt.close(fig)
print('ok', int(m.sum()), 'IMU updates; track', round(dist[-1], 2), 'm')
