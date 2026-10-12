#!/usr/bin/env python3
"""Height map in the robot's odometry frame from a COLMAP drone reconstruction + per-patch geometry + gate A.
REAL data (PROTOCOL.md Addendum E, part A). Run with .venv-photo/bin/python.

Alignment (no GNSS): for every registered frame that has a verified odometry→pixel mapping
(build_odom_mosaic.frame_mappings: robot detected and per-frame-checked), each observed 3D point's pixel is mapped to
odometry (x, y) assuming locally flat ground. Each 3D point gets the median (x, y) of its observations. Then:
  1. a RANSAC plane through the sparse points gives the "up" axis (sign: the cameras are above it);
  2. points are expressed as (u, v) in the plane and height h above it;
  3. a 2D similarity (reflection allowed) (u, v) → (x, y) is fitted robustly; its scale converts h to metres.
The geometry comes from drone images only, so it is a pre-drive input.

DEM: median height per --cell (m) cell, ≥ --min-pts points. Per label patch (centre x, y and heading yaw from the label
CSV, 1.5 m and 3 m squares): plane fit z = a + b·fwd + c·left over DEM cells → slope_along_deg = atan(b),
slope_cross_deg = atan(c), rough_m = residual sd, range_m, n_cells.

Gate A: Spearman(slope_along_deg, −pitch_mean_deg) over label patches with ≥ 4 DEM cells (ROS convention: positive
pitch = nose DOWN, so nose-up = uphill = −pitch). Reported per recording; the preregistered threshold is ρ ≥ 0.5.

Usage: drone_dem.py --sfm DIR --telemetry CSV --track NPZ --clock JSON --odom TABLE --check CSV --labels CSV --out DIR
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
import json
import sys
from pathlib import Path

import numpy as np
import pycolmap

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_odom_mosaic import frame_mappings  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402
from cut_drone_patches import fit_similarity  # noqa: E402


def ransac_plane(P, it=2000, thr=None, rng=np.random.default_rng(0)):
    thr = thr or 0.02 * np.ptp(P, 0).max()
    best = (0, None)
    for _ in range(it):
        s = P[rng.choice(len(P), 3, replace=False)]
        n = np.cross(s[1] - s[0], s[2] - s[0]); nn = np.linalg.norm(n)
        if nn < 1e-12:
            continue
        n /= nn; d = np.abs((P - s[0]) @ n); k = (d < thr).sum()
        if k > best[0]:
            best = (k, (n, s[0]))
    n, p0 = best[1]; inl = np.abs((P - p0) @ n) < thr
    c = P[inl].mean(0); U, S, Vt = np.linalg.svd(P[inl] - c); n = Vt[2]
    return n, c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('sfm', 'telemetry', 'track', 'clock', 'odom', 'check', 'labels', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--every', type=int, default=12); ap.add_argument('--cell', type=float, default=0.25)
    ap.add_argument('--min-pts', type=int, default=2); ap.add_argument('--work-width', type=int, default=1920)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    summ = json.load(open(Path(a.sfm) / 'sfm_summary.json'))
    rec = pycolmap.Reconstruction(str(Path(a.sfm) / summ.get('sparse_dir', 'sparse') / summ['best']))
    trk = np.load(a.track); tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    off = json.load(open(a.clock))['offset_s']; od = read_table(a.odom)
    chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(a.check))}
    maps = frame_mappings(trk, tel, off, od, chk, 1, 2.0, 2590.0)          # all checked frames; keyed by video frame
    tw = float(trk['width']); sc = tw / a.work_width                        # SfM image px -> track px
    # per image: odometry xy of each observed point
    obs = {}
    n_used = 0
    for iid, im in rec.images.items():
        f = int(Path(im.name).stem)
        if f not in maps:
            continue
        M, c0, Rri, s, rp = maps[f]; Rr = np.linalg.inv(Rri); Ai = np.linalg.inv(M[:, :2]); n_used += 1
        for p2 in im.points2D:
            if not p2.has_point3D():
                continue
            u = np.r_[p2.xy * sc, 1.0]; q = Rr @ u; q = q[:2] / q[2]
            xy = (q - M[:, 2]) @ Ai.T + c0
            obs.setdefault(p2.point3D_id, []).append(xy)
    ids = [k for k, v in obs.items() if len(v) >= 2]
    P = np.array([rec.points3D[k].xyz for k in ids]); Q = np.array([np.median(np.array(obs[k]), 0) for k in ids])
    spread = np.array([np.median(np.linalg.norm(np.array(obs[k]) - Q[i], axis=1)) for i, k in enumerate(ids)])
    keep = spread < 0.5; P, Q = P[keep], Q[keep]
    n, c = ransac_plane(P)
    cams = np.array([im.projection_center() for im in rec.images.values()])
    if np.median((cams - c) @ n) < 0:
        n = -n
    e1 = np.cross(n, [1, 0, 0]); e1 = e1 if np.linalg.norm(e1) > 0.1 else np.cross(n, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    UV = np.c_[(P - c) @ e1, (P - c) @ e2]; Hh = (P - c) @ n
    # robust 2D similarity UV -> odometry xy (iterative trimming)
    sel = np.ones(len(UV), bool)
    for _ in range(5):
        M2, rms, refl = fit_similarity(UV[sel] - UV[sel].mean(0), Q[sel])
        mu = UV[sel].mean(0); pred = (UV - mu) @ M2[:, :2].T + M2[:, 2]; err = np.linalg.norm(pred - Q, axis=1)
        sel = err < max(3 * np.median(err[sel]), 0.3)
    scale = float(np.hypot(*M2[:, 0])); XY = (UV - mu) @ M2[:, :2].T + M2[:, 2]; Z = Hh * scale
    cam_h = float(np.median((cams - c) @ n) * scale)
    # DEM
    x0, y0 = XY.min(0) - 1; gx = ((XY[:, 0] - x0) / a.cell).astype(int); gy = ((XY[:, 1] - y0) / a.cell).astype(int)
    W, H = gx.max() + 1, gy.max() + 1; dem = np.full((H, W), np.nan); cnt = np.zeros((H, W), int)
    order = np.lexsort((gx, gy)); key = gy[order] * W + gx[order]
    for k_, grp in zip(*np.unique(key, return_index=True)):
        pass
    buckets = {}
    for i, (yy, xx) in enumerate(zip(gy, gx)):
        buckets.setdefault((yy, xx), []).append(Z[i])
    for (yy, xx), v in buckets.items():
        cnt[yy, xx] = len(v)
        if len(v) >= a.min_pts:
            dem[yy, xx] = float(np.median(v))
    np.savez_compressed(out / 'dem.npz', dem=dem, count=cnt, x0=x0, y0=y0, cell=a.cell)
    # per-patch geometry
    L = list(csv.DictReader(open(a.labels))); rows = []
    yy, xx = np.mgrid[0:H, 0:W]; cx = x0 + (xx + 0.5) * a.cell; cy = y0 + (yy + 0.5) * a.cell; okc = np.isfinite(dem)
    CX, CY, CZ = cx[okc], cy[okc], dem[okc]
    for r in L:
        px, py, yaw = float(r['x']), float(r['y']), float(r['yaw']); cs, sn = np.cos(yaw), np.sin(yaw)
        row = dict(patch_id=f"{r['session']}_{r['run']}_{int(r['unit']):05d}")
        for size in (1.5, 3.0):
            fwd = (CX - px) * cs + (CY - py) * sn; lft = -(CX - px) * sn + (CY - py) * cs
            m = (np.abs(fwd) <= size / 2) & (np.abs(lft) <= size / 2); tag = f'{size:g}m'.replace('.', 'p')
            if m.sum() >= 4:
                A = np.c_[np.ones(m.sum()), fwd[m], lft[m]]; coef, *_ = np.linalg.lstsq(A, CZ[m], rcond=None)
                res = CZ[m] - A @ coef
                row.update({f'slope_along_deg_{tag}': float(np.degrees(np.arctan(coef[1]))), f'slope_cross_deg_{tag}': float(np.degrees(np.arctan(coef[2]))),
                            f'rough_m_{tag}': float(res.std()), f'range_m_{tag}': float(np.ptp(CZ[m])), f'n_cells_{tag}': int(m.sum())})
            else:
                row.update({f'n_cells_{tag}': int(m.sum())})
        row['pitch_mean_deg'] = float(r['pitch_mean_deg']); rows.append(row)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != 'patch_id', k))
    with open(out / 'patch_geometry.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    rk = lambda v: np.argsort(np.argsort(v)).astype(float)
    gate = {}
    for tag in ('1p5m', '3m'):
        g = [r for r in rows if f'slope_along_deg_{tag}' in r]
        if len(g) > 20:
            s_ = np.array([r[f'slope_along_deg_{tag}'] for r in g]); p_ = -np.array([r['pitch_mean_deg'] for r in g])
            gate[tag] = dict(n=len(g), spearman=float(np.corrcoef(rk(s_), rk(p_))[0, 1]), pearson=float(np.corrcoef(s_, p_)[0, 1]),
                             slope_sd_deg=float(s_.std()), pitch_sd_deg=float(p_.std()))
    res = dict(sfm=summ, frames_with_mapping=n_used, points_aligned=int(len(P)), align_rms_m=round(float(rms), 3), reflected=bool(refl),
               scale_m_per_unit=scale, camera_height_m=round(cam_h, 2), dem_cells=int(np.isfinite(dem).sum()), cell_m=a.cell,
               height_sd_m=float(np.nanstd(dem)), gate_A=gate,
               gate_rule='Spearman(slope_along, -pitch_mean) >= 0.5 (ROS: +pitch = nose down)')
    json.dump(res, open(out / 'dem_summary.json', 'w'), indent=1); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
