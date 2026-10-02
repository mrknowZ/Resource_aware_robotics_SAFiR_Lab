"""W5: tables + plots from tiltcheck_*.json (scripts/drone_tilt_registration_check.py). Interpreter: .venv-terrain.
usage: aggregate_tiltcheck.py  (reads and writes this folder)"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SETS = [('Region A seed0', '20261002_paper_regA_seed0_drone_p15w2'),
        ('Region A held-out', '20261002_paper_regA_heldout_drone_p15w2'),
        ('Location A', '20261002_paper_locA_drone_p15w2'),
        ('Location C', '20261002_paper_locC_drone_p15w2'),
        ('Location D (4 runs)', '20261002_paper_locD_drone_p15w2'),
        ('Location D r7 (7 runs)', '20261002_paper_locD_r7_drone_p15w2')]
V = ('level_plane', 'level_track', 'tilt_plane', 'tilt_track')


def slope(fr):
    eL = np.array([[r['level_plane']['along_m'], r['level_plane']['lateral_m']] for r in fr])
    eT = np.array([[r['tilt_plane']['along_m'], r['tilt_plane']['lateral_m']] for r in fr])
    sh = eL - eT
    out = {}
    for k, nm in ((0, 'along'), (1, 'lateral')):
        X = np.column_stack([sh[:, k], np.ones(len(sh))])
        b, *_ = np.linalg.lstsq(X, eL[:, k], rcond=None)
        out[nm] = {'slope': float(b[0]), 'intercept_m': float(b[1]), 'r': float(np.corrcoef(sh[:, k], eL[:, k])[0, 1])}
    return out


rows, data = [], {}
for label, name in SETS:
    p = HERE / f'tiltcheck_{name}.json'
    if not p.exists():
        continue
    d = json.loads(p.read_text()); data[label] = d
    s = d['summary']
    fr = [r for r in d['frames'] if r.get('detected') and min(r[v]['err_m'] for v in V) <= 5.0]
    s['gimbal_test_slope'] = slope(fr)
    rows.append((label, name, s))

L = ['# W5 drone registration: level vs tilt-aware projection (bumper fiducial, independent test)', '',
     'Error = ground point of the detected Husky bumper (mapped with each homography) minus the Husky pose at the',
     'image time (m). Same frames for every column. Frames whose error exceeds 5 m under EVERY projection are',
     'detector failures (another yellow object) and are excluded (count given). `level_plane` = the projection of',
     'every earlier dataset; `tilt_track` = the W5 `*_tiltreg` datasets. Produced by',
     '`scripts/drone_tilt_registration_check.py` + `aggregate_tiltcheck.py`.', '']
for key, title in (('all_frames', 'All detected frames of the dataset runs'),
                   ('patch_source_frames_per_sample', 'Patch-source frames, one row per sample of the LEVEL dataset (as pc_registration_check)'),
                   ('tilt_gt_3deg', 'Frames with drone tilt > 3 deg'),
                   ('tilt_le_1deg', 'Frames with drone tilt <= 1 deg')):
    L += [f'## {title}', '', '| set | n (det. fail) | ' + ' | '.join(f'{v} med / p90 / p95 / max' for v in V) + ' |',
          '|---|---|' + '---|' * len(V)]
    for label, name, s in rows:
        x = s[key]
        n = x['level_plane'].get('n', 0)
        cells = [f"{x[v]['median']:.2f} / {x[v]['p90']:.2f} / {x[v]['p95']:.2f} / {x[v]['max']:.2f}" if x[v].get('n') else '-' for v in V]
        L.append(f"| {label} | {n} ({x['level_plane'].get('n_detector_fail_gt5m_all_variants', 0)}) | " + ' | '.join(cells) + ' |')
    L.append('')
L += ['## Systematic offset (mean along-track / lateral error in the Husky frame, all frames)', '',
      '| set | ' + ' | '.join(V) + ' |', '|---|' + '---|' * len(V)]
for label, name, s in rows:
    L.append(f'| {label} | ' + ' | '.join(f"{s['all_frames'][v]['along_mean_m']:+.2f} / {s['all_frames'][v]['lateral_mean_m']:+.2f}" for v in V) + ' |')
L += ['', '## Gimbal test: level error regressed on the shift the tilt model predicts (slope 1 = body-fixed camera, 0 = gimbal)', '',
      '| set | along slope (r) | lateral slope (r) |', '|---|---|---|']
for label, name, s in rows:
    g = s['gimbal_test_slope']
    L.append(f"| {label} | {g['along']['slope']:.2f} ({g['along']['r']:.2f}) | {g['lateral']['slope']:.2f} ({g['lateral']['r']:.2f}) |")
L += ['', '## Time alignment (diagnostic only; NOT used to build)', '',
      'Drone pose rows are logged after each image: ' + '; '.join(
          f"{label}: +{s['pose_dt_next_s']['median']:.3f} s ({s['pose_dt_next_s']['min']:.3f}-{s['pose_dt_next_s']['max']:.3f}), previous row {s['pose_dt_prev_s']['median']:.2f} s before"
          for label, name, s in rows) + '.', '',
      'Median tilt_track error when the drone pose (position + attitude) or the attitude alone is evaluated at image time + delta:', '',
      '| set | ' + ' | '.join(f'{d:+.2f}' for d in (-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4)) + ' | nearest row (no interp.) med / p95 |',
      '|---|' + '---|' * 9]
for label, name, s in rows:
    a = s['delta_scan_tilt_track']['median_err_m']; b = s['delta_scan_attitude_only']['median_err_m']
    nr = s['tilt_track_nearest_row']
    L.append(f'| {label} pose | ' + ' | '.join(f"{a[str(d)]:.2f}" for d in (-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4)) + f" | {nr['median']:.2f} / {nr['p95']:.2f} |")
    L.append(f'| {label} attitude only | ' + ' | '.join(f"{b[str(d)]:.2f}" for d in (-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4)) + ' | |')
(HERE / 'validation_table.md').write_text('\n'.join(L) + '\n')
(HERE / 'validation_summary.json').write_text(json.dumps({lab: s for lab, _, s in rows}, indent=1))

# plots: CDF per set (level vs tilt), error vs tilt, delta scan
fig, axs = plt.subplots(2, 3, figsize=(15, 8.5)); axs = axs.ravel()
for ax, (label, d) in zip(axs, data.items()):
    fr = [r for r in d['frames'] if r.get('detected') and min(r[v]['err_m'] for v in V) <= 5.0]
    for v, c in (('level_plane', 'C3'), ('tilt_plane', 'C0'), ('tilt_track', 'C2')):
        e = np.sort([r[v]['err_m'] for r in fr]); ax.plot(e, np.arange(1, len(e) + 1) / len(e), c, label=v)
    ax.set_title(f'{label} (n={len(fr)} frames)'); ax.set_xlabel('bumper frame error (m)'); ax.set_xlim(0, 3.5); ax.grid(alpha=.3)
axs[0].set_ylabel('CDF'); axs[0].legend()
fig.tight_layout(); fig.savefig(HERE / 'cdf_level_vs_tilt.png', dpi=110); plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(13, 5))
for v, c in (('level_plane', 'C3'), ('tilt_track', 'C2')):
    t = [r['tilt_deg'] for d in data.values() for r in d['frames'] if r.get('detected') and min(r[w]['err_m'] for w in V) <= 5]
    e = [r[v]['err_m'] for d in data.values() for r in d['frames'] if r.get('detected') and min(r[w]['err_m'] for w in V) <= 5]
    axs[0].scatter(t, e, s=5, c=c, alpha=.4, label=v)
axs[0].set_xlabel('drone tilt at image time (deg, interpolated)'); axs[0].set_ylabel('frame error (m)'); axs[0].legend(); axs[0].grid(alpha=.3)
for label, d in data.items():
    sc = d['summary']['delta_scan_tilt_track']['median_err_m']
    axs[1].plot([float(k) for k in sc], list(sc.values()), label=label)
axs[1].axvline(0, c='k', lw=.8); axs[1].set_xlabel('delta (s): drone pose evaluated at image time + delta'); axs[1].set_ylabel('median error (m), tilt_track')
axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
fig.tight_layout(); fig.savefig(HERE / 'error_vs_tilt_and_time.png', dpi=110); plt.close(fig)
print('\n'.join(L))
