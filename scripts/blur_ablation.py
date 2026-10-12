#!/usr/bin/env python3
"""E3 (Fortin et al. Fig. 4): how much does the ground camera's coarse far-field resolution cost?

Drone patches are blurred with a VERTICAL Gaussian (rows only, sigma_x = 0; patch top = robot forward, so the blur is
along the travel direction, like a ground camera's pixel footprint) whose sigma equals the front camera's ground-pixel
HEIGHT (along-track footprint of one image row) at a simulated distance d, converted to drone-patch pixels with the
patch's metres per stored pixel. A model is retrained per d with the paper protocol (scripts/paper_protocol_cv.py),
the same blur applied at test.

  blur_ablation.py table  --dataset DS.json --out DIR [--capture-glob ...]        # geometry only
  blur_ablation.py run    --dataset DS.json --out DIR [--distances 0 1 .. 10] [-- extra paper_protocol_cv args]
  blur_ablation.py report --out DIR [--n-boot 5000]

Geometry (flat ground, pinhole, square pixels): camera at height h, optical axis pitched down by p, focal length
f = (W/2)/tan(HFOV/2). A ground point at horizontal distance d is seen at depression phi = atan(h/d), image row
v = f tan(phi - p) below the centre. Ground distance of row v: D(v) = h / tan(p + atan(v/f)), so one row covers
|dD/dv| = (h^2 + d^2) cos^2(phi - p) / (h f) metres. d = 0 means "no blur" (the unblurred reference run).
"""

if __package__:
    from .field.output_safety import guard_outputs, add_overwrite_argument
else:
    try:
        from field.output_safety import guard_outputs, add_overwrite_argument
    except ModuleNotFoundError:  # file-based test imports from the repository root
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument
import argparse
import glob
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CAPTURE_GLOB = str(ROOT / 'experiments/20261001_*_bev_*_capture/Husky1')


def focal_px(hfov_deg, width_px):
    return (width_px / 2) / math.tan(math.radians(hfov_deg) / 2)


def ground_pixel_height(d, height_m, pitch_deg, hfov_deg, width_px, height_px):
    """Along-track ground footprint (m) of one image row at horizontal distance d (m) from the camera."""
    f = focal_px(hfov_deg, width_px)
    p = math.radians(-pitch_deg)  # pitch_deg < 0 means looking down
    phi = math.atan2(height_m, d)
    v = f * math.tan(phi - p)
    if abs(v) > height_px / 2:
        raise ValueError(f'd = {d} m is outside the image (row offset {v:.0f} px, half height {height_px / 2})')
    closed = (height_m ** 2 + d ** 2) * math.cos(phi - p) ** 2 / (height_m * f)
    # finite-difference cross-check of the closed form
    D = lambda vv: height_m / math.tan(p + math.atan(vv / f))  # noqa: E731
    fd = abs(D(v - 0.5) - D(v + 0.5))
    if abs(fd - closed) > 0.02 * closed:
        raise AssertionError(f'closed form {closed} vs finite difference {fd}')
    return closed


def measured_pitch(capture_glob):
    """Camera pitch (deg) from the simulator's own per-frame camera quaternions (includes robot pitch)."""
    vals, files = [], sorted(glob.glob(str(Path(capture_glob) / 'front_camera_pose.txt')))
    for f in files:
        a = np.loadtxt(f, ndmin=2)
        w, x, y, z = a[:, 4], a[:, 5], a[:, 6], a[:, 7]
        vals.append(np.degrees(np.arcsin(np.clip(2 * (w * y - z * x), -1, 1))))
    if not vals:
        return None
    v = np.concatenate(vals)
    return {'n_files': len(files), 'n_frames': int(len(v)), 'median_deg': float(np.median(v)),
            'p5_deg': float(np.percentile(v, 5)), 'p95_deg': float(np.percentile(v, 95))}


def camera_info(capture_glob):
    files = sorted(glob.glob(str(Path(capture_glob) / 'front_camera_info.json')))
    if not files:
        raise SystemExit(f'no front_camera_info.json under {capture_glob}')
    infos = [json.loads(Path(f).read_text()) for f in files]
    keys = {(i['fov_deg'], i['width'], i['height']) for i in infos}
    if len(keys) != 1:
        raise SystemExit(f'front camera intrinsics differ between captures: {keys}')
    return infos[0], files[0], len(files)


def patch_m_per_px(dataset):
    from PIL import Image
    d = json.loads(Path(dataset).read_text())
    sizes = {float(s['patch_size_m']) for s in d['samples']}
    if len(sizes) != 1:
        raise SystemExit(f'mixed patch sizes {sizes}')
    px = set()
    for s in d['samples'][:50]:
        with Image.open(Path(dataset).parent / s['image']) as im:
            px.add(im.size)
    if len(px) != 1 or len({*next(iter(px))}) != 1:
        raise SystemExit(f'non-square or mixed patch pixel sizes {px}')
    n = next(iter(px))[0]
    return sizes.pop() / n, n


def make_table(a):
    info, info_file, n_caps = camera_info(a.capture_glob)
    geom = {'height_m': a.camera_height_m, 'pitch_deg': a.pitch_deg, 'hfov_deg': info['fov_deg'],
            'width_px': info['width'], 'height_px': info['height']}
    mpp, npx = patch_m_per_px(a.dataset)
    rows = []
    for d in a.distances:
        if d == 0:
            rows.append({'d_m': 0, 'ground_px_height_m': 0.0, 'sigma_px': 0.0})
            continue
        g = ground_pixel_height(float(d), **geom)
        rows.append({'d_m': d, 'ground_px_height_m': g, 'sigma_px': g / mpp})
    return {'geometry': geom, 'camera_info_file': info_file, 'n_captures_checked': n_caps,
            'measured_pitch': measured_pitch(a.capture_glob), 'dataset': str(Path(a.dataset).resolve()),
            'patch_m_per_px': mpp, 'patch_pixels': npx, 'focal_px': focal_px(info['fov_deg'], info['width']),
            'sigma_definition': 'sigma_y (stored drone-patch px) = ground-pixel height at d / patch m-per-px; '
                                'sigma_x = 0; applied at stored resolution before the 256 px resize',
            'rows': rows}


def cmd_table(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t = make_table(a)
    (out / 'blur_table.json').write_text(json.dumps(t, indent=2))
    lines = ['| d (m) | ground-pixel height (m) | sigma_y (patch px) |', '|---|---|---|']
    lines += [f'| {r["d_m"]} | {r["ground_px_height_m"]:.4f} | {r["sigma_px"]:.3f} |' for r in t['rows']]
    (out / 'blur_table.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return t


def cmd_run(a, extra):
    out = Path(a.out)
    t = cmd_table(a)
    log = out / 'run_log.txt'
    for r in t['rows']:
        wd = out / f'd{int(r["d_m"]):02d}'
        if wd.exists():
            print(f'skip existing {wd}')
            continue
        cmd = [sys.executable, '-u', str(ROOT / 'scripts/paper_protocol_cv.py'), str(a.dataset), '--out', str(wd),
               '--metric', a.metric, '--blur-sigma-px', f'{r["sigma_px"]:.6f}',
               '--note', f'E3 blur ablation d={r["d_m"]} m'] + extra
        with log.open('a') as fh:
            fh.write(' '.join(cmd) + '\n')
            fh.flush()
            rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=ROOT).returncode
        if rc:
            raise SystemExit(f'd={r["d_m"]} failed ({rc}); see {log}')


def cmd_report(a):
    sys.path.insert(0, str(ROOT / 'scripts'))
    from bootstrap_eval import MODELS, collect
    out = Path(a.out)
    t = json.loads((out / 'blur_table.json').read_text())
    res = {}
    for r in t['rows']:
        wd = out / f'd{int(r["d_m"]):02d}'
        if not (wd / 'summary.json').exists():
            continue
        cm = {s['patch_id']: s['run_id'] for s in json.loads((wd / 'cluster_map.json').read_text())['samples']}
        res[r['d_m']] = collect(wd, cm)
    if 0 not in res:
        raise SystemExit('need the d=0 (unblurred) run as the reference')
    pids = sorted(res[0])
    for d, rows in res.items():
        if sorted(rows) != pids or any(abs(rows[p]['target'] - res[0][p]['target']) > 1e-9 for p in pids):
            raise SystemExit(f'd={d}: samples/targets differ from d=0')
    models = [m for m in MODELS if all(m in res[0][p] for p in pids)]
    runs = sorted({res[0][p]['run'] for p in pids})
    idx = {u: np.array([i for i, p in enumerate(pids) if res[0][p]['run'] == u]) for u in runs}
    rng = np.random.default_rng(a.seed)
    boots = [np.concatenate([idx[u] for u in rng.choice(runs, len(runs))]) for _ in range(a.n_boot)]
    tgt = np.array([res[0][p]['target'] for p in pids])
    rm = lambda p, b: float(np.sqrt(np.mean((p[b] - tgt[b]) ** 2)))  # noqa: E731
    allb = np.arange(len(pids))
    report = {'n_samples': len(pids), 'n_runs': len(runs), 'n_boot': a.n_boot, 'models': {}}
    for m in models:
        ref = np.array([res[0][p][m] for p in pids])
        rows = []
        for d in sorted(res):
            pr = np.array([res[d][p][m] for p in pids]); c = np.array([res[d][p]['constant'] for p in pids])
            r_ = rm(pr, allb)
            bs = np.array([rm(pr, b) for b in boots])
            dc = np.array([rm(pr, b) - rm(c, b) for b in boots])
            d0 = np.array([rm(pr, b) - rm(ref, b) for b in boots])
            rows.append({'d_m': d, 'sigma_px': next(x['sigma_px'] for x in t['rows'] if x['d_m'] == d),
                         'rmse': r_, 'rmse_ci': np.percentile(bs, [2.5, 97.5]).tolist(),
                         'constant_rmse': rm(c, allb), 'minus_constant': r_ - rm(c, allb),
                         'minus_constant_ci': np.percentile(dc, [2.5, 97.5]).tolist(),
                         'minus_d0': r_ - rm(ref, allb), 'minus_d0_ci': np.percentile(d0, [2.5, 97.5]).tolist()})
        report['models'][m] = rows
    (out / 'blur_report.json').write_text(json.dumps(report, indent=2))
    lines = [f'{len(pids)} samples, {len(runs)} runs, {a.n_boot} cluster-by-run resamples (paired across d).', '']
    for m, rows in report['models'].items():
        lines += [f'### {m}', '', '| d (m) | sigma_y (px) | RMSE [95 % CI] | RMSE − constant [95 % CI] | RMSE − RMSE(d=0) [95 % CI] |',
                  '|---|---|---|---|---|']
        for r in rows:
            lines.append(f'| {r["d_m"]} | {r["sigma_px"]:.2f} | {r["rmse"]:.4f} [{r["rmse_ci"][0]:.4f}, {r["rmse_ci"][1]:.4f}] | '
                         f'{r["minus_constant"]:+.4f} [{r["minus_constant_ci"][0]:+.4f}, {r["minus_constant_ci"][1]:+.4f}] | '
                         f'{r["minus_d0"]:+.4f} [{r["minus_d0_ci"][0]:+.4f}, {r["minus_d0_ci"][1]:+.4f}] |')
        lines.append('')
    (out / 'BLUR_REPORT.md').write_text('\n'.join(lines))
    print('\n'.join(lines))


def main():
    argv = sys.argv[1:]
    extra = []
    if '--' in argv:
        i = argv.index('--')
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['table', 'run', 'report'])
    ap.add_argument('--dataset', type=Path)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--metric', default='Mz')
    ap.add_argument('--distances', type=float, nargs='+', default=list(range(0, 11)))
    ap.add_argument('--capture-glob', default=DEFAULT_CAPTURE_GLOB)
    ap.add_argument('--camera-height-m', type=float, default=0.78)
    ap.add_argument('--pitch-deg', type=float, default=-20.0, help='nominal mount pitch (negative = down)')
    ap.add_argument('--n-boot', type=int, default=5000)
    ap.add_argument('--seed', type=int, default=0)
    add_overwrite_argument(ap)
    a = ap.parse_args(argv)
    guard_outputs([a.out / n for n in (('blur_table.json','blur_table.md') if a.mode == 'table' else ('blur_report.json','BLUR_REPORT.md') if a.mode == 'report' else ('protocol.json',))], overwrite=a.overwrite)
    a.distances = [int(d) if float(d).is_integer() else d for d in a.distances]
    if a.mode == 'table':
        cmd_table(a)
    elif a.mode == 'run':
        cmd_run(a, extra)
    else:
        cmd_report(a)


if __name__ == '__main__':
    main()
