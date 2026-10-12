#!/usr/bin/env python3
"""Terrain slope per label patch from a REAL drone video, on the GPU (PROTOCOL.md Addendum E, part A; replaces the CPU
COLMAP mapping at the user's request 2026-10-10).

Per frame pair (A, B = A + --gap s), both frames looking down (gimbal ≤ −60°):
 1. rectify each frame to a virtual NADIR camera with the gimbal pitch (rotation homography K·Rx·K⁻¹, sign as in
    cut_drone_patches.py). The virtual camera's z axis is then vertical, because the gimbal is gravity-stabilised.
 2. dense optical flow A→B with RAFT-large (torchvision, GPU).
 3. RANSAC homography from the flow = the dominant ground plane; cv2.decomposeHomographyMat gives its normal n (in the
    vertical-aligned camera frame) and t = T/d. The plane's tilt carries the large-scale slope.
 4. plane + parallax: each pixel's residual flow r gives γ ≈ h/d (height above the plane / plane distance) by least
    squares along the parallax direction. Depth Z = (d − h)/(n·x); upward height = −Z. d (metres) = f / (px per metre)
    from the frame's verified odometry mapping (build_odom_mosaic.frame_mappings).
 5. every pixel is placed in the odometry frame with that mapping. For every label patch (1.5 m and 3 m squares,
    robot heading) in view, between --min-dist and --max-dist of the robot (aligned and robot-free), a plane fit of
    upward height gives slope_along / slope_cross / roughness for this pair. The median over pairs is kept.
Robot pixels (±1.5 robot sizes) are masked (it moves). Output: patch_geometry.csv (median over pairs, n_pairs) and a
summary with gate A: Spearman(slope_along, −pitch_mean) (ROS: +pitch = nose down).

  drone_flow_geometry.py selftest            synthetic tilted plane + bump (FIXTURE, checks sign and scale)
  drone_flow_geometry.py run --frames-dir DIR --telemetry CSV --track NPZ --clock JSON --odom TABLE --check CSV
                             --labels CSV --out DIR [--gap 2.0] [--width 1280]
Run with /home/holetown/ros2_env/bin/python3 (torch, torchvision, OpenCV).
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
import time
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))

F_FULL = 2590.0                                   # Mini 5 Pro focal length at 3840 px (spec; checked on data 2026-10-08)


def K_for(width, height):
    f = F_FULL * width / 3840.0
    return np.array([[f, 0, width / 2], [0, f, height / 2], [0, 0, 1.0]])


def rect_H(K, gimbal_pitch_deg):
    d = np.radians(-90.0 - gimbal_pitch_deg) * -1.0      # sign −1 as verified in cut_drone_patches.py
    R = np.array([[1, 0, 0], [0, np.cos(d), -np.sin(d)], [0, np.sin(d), np.cos(d)]])
    return K @ R @ np.linalg.inv(K)


class Flow:
    def __init__(self, device='cuda'):
        from torchvision.models.optical_flow import raft_large, Raft_Large_Weights
        self.m = raft_large(weights=Raft_Large_Weights.DEFAULT).to(device).eval(); self.dev = device

    @torch.no_grad()
    def __call__(self, a, b):
        t = lambda im: (torch.from_numpy(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).permute(2, 0, 1).float()[None] / 127.5 - 1).to(self.dev)
        return self.m(t(a), t(b), num_flow_updates=12)[-1][0].permute(1, 2, 0).cpu().numpy()


def plane_parallax(flow, K, valid, step=4):
    """Homography + decomposition + per-pixel gamma. Returns dict or None."""
    H, W = flow.shape[:2]
    vv, uu = np.mgrid[step // 2:H:step, step // 2:W:step]
    ok = valid[vv, uu]
    p = np.c_[uu[ok], vv[ok]].astype(np.float32); q = p + flow[vv[ok], uu[ok]]
    if len(p) < 500:
        return None
    Hm, inl = cv2.findHomography(p, q, cv2.RANSAC, 1.0, maxIters=3000)
    if Hm is None or inl.mean() < 0.5:
        return None
    n_sol, Rs, ts, ns = cv2.decomposeHomographyMat(Hm, K)
    # physical solution: plane in front (n_z > 0 in OpenCV convention n^T X = d) and closest to vertical
    cand = [(float(n.ravel()[2]), R, t.ravel(), n.ravel()) for R, t, n in zip(Rs, ts, ns) if n.ravel()[2] > 0]
    if not cand:
        return None
    _, R, tt, nn = max(cand, key=lambda c: c[0])
    x = np.c_[p, np.ones(len(p))] @ np.linalg.inv(K).T                     # normalised rays (z = 1)
    a = np.c_[p, np.ones(len(p))] @ Hm.T                                    # plane-predicted position (homogeneous)
    b = (K @ tt)[None, :] * (x @ nn)[:, None]                               # K t (n·x)
    pa = a[:, :2] / a[:, 2:3]
    g = (b[:, :2] * a[:, 2:3] - a[:, :2] * b[:, 2:3]) / a[:, 2:3] ** 2      # d p / d gamma at gamma = 0
    r = q - pa
    gamma = (r * g).sum(1) / np.maximum((g * g).sum(1), 1e-9)
    return dict(p=p, x=x, n=nn, t=tt, gamma=gamma, inlier=float(inl.mean()), base_px=float(np.median(np.linalg.norm(g, axis=1))))


def heights(pp, d):
    """Upward height (m, up to a per-pair constant) of each sampled pixel: −Z, Z = (d − h)/(n·x), h = γ d/(1+γ)."""
    h = pp['gamma'] * d / (1 + pp['gamma'])
    Z = (d - h) / (pp['x'] @ pp['n'])
    return -Z


def patch_fit(P, z, centre, yaw, size):
    cs, sn = np.cos(yaw), np.sin(yaw); dx = P - centre
    fwd = dx[:, 0] * cs + dx[:, 1] * sn; lft = -dx[:, 0] * sn + dx[:, 1] * cs
    m = (np.abs(fwd) <= size / 2) & (np.abs(lft) <= size / 2)
    if m.sum() < 30:
        return None
    A = np.c_[np.ones(m.sum()), fwd[m], lft[m]]; c, *_ = np.linalg.lstsq(A, z[m], rcond=None); res = z[m] - A @ c
    return float(np.degrees(np.arctan(c[1]))), float(np.degrees(np.arctan(c[2]))), float(res.std())


def selftest():
    """FIXTURE (synthetic, labelled as such): textured ground tilted 5° uphill along +x_world, seen by two nadir
    cameras 12 m up, 1.2 m apart along x. Exact plane-induced warp; checks recovered slope sign and magnitude."""
    rng = np.random.default_rng(0); W, Hh = 1280, 720; K = K_for(W, Hh)
    tex = cv2.resize(rng.integers(0, 255, (180, 320, 3), dtype=np.uint8), (W * 2, Hh * 2), interpolation=cv2.INTER_CUBIC)
    tex = cv2.GaussianBlur(tex, (0, 0), 2)
    slope = np.radians(5.0); n_w = np.array([-np.sin(slope), 0, np.cos(slope)])     # world: x east, y north, z up
    def render(cx):
        # camera at (cx, 0, 12), looking down: camera x = world x, camera y = −world y, camera z = −world z
        Rcw = np.diag([1, -1, -1.0]); C = np.array([cx, 0, 12.0])
        vv, uu = np.mgrid[0:Hh, 0:W]; rays = np.c_[uu.ravel(), vv.ravel(), np.ones(uu.size)] @ np.linalg.inv(K).T @ Rcw   # world dirs
        s = -(C @ n_w) / (rays @ n_w); X = C + s[:, None] * rays
        tu = ((X[:, 0] + 20) / 40 * tex.shape[1]).astype(np.float32); tv = ((X[:, 1] + 11) / 22 * tex.shape[0]).astype(np.float32)
        return cv2.remap(tex, tu.reshape(Hh, W), tv.reshape(Hh, W), cv2.INTER_LINEAR)
    A, B = render(0.0), render(1.2)
    fl = Flow()(A, B); pp = plane_parallax(fl, K, np.ones((Hh, W), bool))
    d = 12.0 * np.cos(slope)
    z = heights(pp, d)
    # pixel -> world xy at the camera A: x_world = X_cam_x, y_world = −X_cam_y (on the plane); use rays * Z
    Z = (d - pp['gamma'] * d / (1 + pp['gamma'])) / (pp['x'] @ pp['n'])
    Pw = np.c_[pp['x'][:, 0] * Z, -pp['x'][:, 1] * Z]
    s_along, s_cross, rough = patch_fit(Pw, z, np.array([0.0, 0.0]), 0.0, 6.0)   # heading +x (east) = uphill
    print(json.dumps(dict(fixture=True, true_slope_along_deg=5.0, recovered_slope_along_deg=round(s_along, 2),
                          recovered_slope_cross_deg=round(s_cross, 2), rough_m=round(rough, 4), n_normal=pp['n'].round(4).tolist(),
                          inlier=round(pp['inlier'], 3))))


def run(a):
    from build_odom_mosaic import frame_mappings
    from build_outdoor_patch_labels import read_table
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    trk = np.load(a.track); tel = np.genfromtxt(a.telemetry, delimiter=',', names=True)
    off = json.load(open(a.clock))['offset_s']; od = read_table(a.odom)
    chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(a.check))}
    maps = frame_mappings(trk, tel, off, od, chk, 1, 2.0, F_FULL)
    tw = float(trk['width']); gp = tel['gimbal_pitch_deg']; tdrone = tel['t_drone_s']
    frames = sorted(int(p.stem) for p in Path(a.frames_dir).glob('*.jpg'))
    frames = [f for f in frames if f in maps]
    L = list(csv.DictReader(open(a.labels)))
    lab = [(f"{r['session']}_{r['run']}_{int(r['unit']):05d}", np.array([float(r['x']), float(r['y'])]), float(r['yaw']),
            float(r['pitch_mean_deg'])) for r in L]
    lab_xy = np.array([x[1] for x in lab])
    flow = Flow(); acc = {}; t0 = time.time(); n_ok = 0; pair_log = []
    for k, fa in enumerate(frames):
        tb = tdrone[fa] + a.gap; fb = min(frames, key=lambda f: abs(tdrone[f] - tb))
        if fb == fa or abs(tdrone[fb] - tb) > 0.3:
            continue
        ia = cv2.imread(str(Path(a.frames_dir) / f'{fa:06d}.jpg')); ib = cv2.imread(str(Path(a.frames_dir) / f'{fb:06d}.jpg'))
        Wf = a.width; Hf = int(round(ia.shape[0] * Wf / ia.shape[1])) // 8 * 8
        ia = cv2.resize(ia, (Wf, Hf), interpolation=cv2.INTER_AREA); ib = cv2.resize(ib, (Wf, Hf), interpolation=cv2.INTER_AREA)
        K = K_for(Wf, Hf)
        Ra, Rb = rect_H(K, gp[fa]), rect_H(K, gp[fb])
        ra = cv2.warpPerspective(ia, Ra, (Wf, Hf)); rb = cv2.warpPerspective(ib, Rb, (Wf, Hf))
        va = cv2.warpPerspective(np.ones((Hf, Wf), np.uint8), Ra, (Wf, Hf)) > 0
        M, c0, Rri, s, rp = maps[fa]; sc = Wf / tw            # mapping: odom -> rectified TRACK px (rectified at track scale)
        # robot mask (rectified work px)
        rob = (np.r_[(rp - c0) @ M[:, :2].T + M[:, 2], 1.0]); rob_px = rob[:2] * sc
        vv, uu = np.mgrid[0:Hf, 0:Wf]; va &= np.hypot(uu - rob_px[0], vv - rob_px[1]) > 1.2 * s * sc
        fl = flow(ra, rb)
        pp = plane_parallax(fl, K, va, step=4)
        if pp is None:
            continue
        d = (F_FULL * tw / 3840.0) / s                          # metres: f_track / (track px per metre)
        z = heights(pp, d)
        P = (pp['p'] / sc - M[:, 2]) @ np.linalg.inv(M[:, :2]).T + c0      # rectified work px -> odometry xy
        dist = np.linalg.norm(lab_xy - rp, axis=1)
        idx = np.flatnonzero((dist >= a.min_dist) & (dist <= a.max_dist))
        for i in idx:
            pid, cxy, yaw, _ = lab[i]
            for size in (1.5, 3.0):
                r = patch_fit(P, z, cxy, yaw, size)
                if r:
                    acc.setdefault((pid, size), []).append(r)
        n_ok += 1
        pair_log.append(dict(frame_a=fa, frame_b=fb, d_m=round(d, 2), inlier=round(pp['inlier'], 3), base_px=round(pp['base_px'], 1),
                             normal_tilt_deg=round(float(np.degrees(np.arccos(min(1.0, abs(pp['n'][2]))))), 2), patches=len(idx)))
        if n_ok % 100 == 0:
            print(f'{n_ok} pairs, {len(acc)} patch-sizes, {time.time() - t0:.0f} s', flush=True)
    rows = []
    for pid, cxy, yaw, pitch in lab:
        row = dict(patch_id=pid, pitch_mean_deg=pitch)
        for size in (1.5, 3.0):
            v = acc.get((pid, size)); tag = f'{size:g}m'.replace('.', 'p')
            row[f'n_pairs_{tag}'] = len(v) if v else 0
            if v:
                v = np.array(v); row.update({f'slope_along_deg_{tag}': float(np.median(v[:, 0])), f'slope_cross_deg_{tag}': float(np.median(v[:, 1])),
                                             f'rough_m_{tag}': float(np.median(v[:, 2]))})
        rows.append(row)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != 'patch_id', k))
    with open(out / 'patch_geometry.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    rk = lambda v: np.argsort(np.argsort(v)).astype(float); gate = {}
    for tag in ('1p5m', '3m'):
        g = [r for r in rows if r.get(f'n_pairs_{tag}', 0) >= 3]
        if len(g) > 20:
            sl = np.array([r[f'slope_along_deg_{tag}'] for r in g]); pt = -np.array([r['pitch_mean_deg'] for r in g])
            gate[tag] = dict(n=len(g), spearman=float(np.corrcoef(rk(sl), rk(pt))[0, 1]), pearson=float(np.corrcoef(sl, pt)[0, 1]),
                             slope_sd_deg=float(sl.std()), pitch_sd_deg=float(pt.std()))
    summ = dict(pairs=n_ok, frames=len(frames), gap_s=a.gap, width=a.width, gate_A=gate, seconds=round(time.time() - t0),
                gate_rule='Spearman(slope_along, -pitch_mean) >= 0.5 per recording (ROS: +pitch = nose down)',
                pair_stats=dict(d_m_median=float(np.median([p['d_m'] for p in pair_log])) if pair_log else None,
                                normal_tilt_deg_median=float(np.median([p['normal_tilt_deg'] for p in pair_log])) if pair_log else None,
                                base_px_median=float(np.median([p['base_px'] for p in pair_log])) if pair_log else None))
    json.dump(dict(summary=summ, pairs=pair_log), open(out / 'flow_geometry.json', 'w'), indent=0)
    print(json.dumps(summ, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['selftest', 'run'])
    for k in ('frames-dir', 'telemetry', 'track', 'clock', 'odom', 'check', 'labels', 'out'):
        ap.add_argument('--' + k)
    ap.add_argument('--gap', type=float, default=2.0); ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--min-dist', type=float, default=1.6); ap.add_argument('--max-dist', type=float, default=5.0)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    a.frames_dir = a.frames_dir if hasattr(a, 'frames_dir') else None
    selftest() if a.mode == 'selftest' else run(a)


if __name__ == '__main__':
    main()
