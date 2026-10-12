#!/usr/bin/env python3
"""Register session-1/2 drives into a session-3 odometry frame with the VLP-16 LiDAR. REAL data; read-only. GPU search.

Why: each session has its own odometry frame and the standalone GNSS is only ±5–13 m (knowledge base 2026-10-10), too
coarse to put s1/s2 patches on the s3 drone imagery or to compare labels at one spot.

Method, per 40 s window of the source session:
 1. Scans → odometry frame with the odometry pose and IMU roll/pitch. Keep structure points 0.4–3.0 m above the LOCAL
    ground (lowest return within ±1 m; a level-based height failed on the s2 slope), 2–35 m range. Voxel 0.2 m.
 2. Start guess from GNSS: the window's odometry is fitted to its GNSS track (rigid). Targets: EVERY s3 visit (both
    recordings; contiguous time within 45 m GNSS, ≤ 80 s around the closest moment, because odometry heading drifts
    over long drives) is tried.
 3. Coarse search on the GPU: 0.25 m occupancy rasters, yaw ±25° (0.5° steps), FFT cross-correlation over ±35 m. The
    4 best DISTINCT peaks (> 3 m apart) are kept.
 4. Each peak → trimmed 2-D ICP. Solutions closer than 1 m are merged.
 5. Accept the best solution if inlier share ≥ 0.6, inlier RMS ≤ 0.13 m and MARGIN ≥ 0.15 (best share minus the best
    share of a different solution of the same visit). The margin guards against along-track ambiguity (regular lamp
    posts gave false matches about 9 m off).
 6. Propagation: a rejected window restarts from the nearest accepted window's transform (odometry is locally
    consistent), with the s3 visit chosen by s3 odometry proximity, a ±6° / ±10 m search, the same gates, and a
    shift ≤ 3 m from the neighbour.
Writes results/20261011_session_registration/{registration.json, registered_patches_<ses>.csv, overlays/*.png}.
Usage: register_sessions_lidar.py --source s1|s2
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
import torch
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import rot  # noqa: E402
from audit_stream_timing import REC  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'results/20261011_session_registration'
LAB = {'s1': ROOT / 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv',
       's2': ROOT / 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv'}
LIDAR_H = 0.29; CELL = 0.25; WIN_S = 40.0    # odometry heading drifts over longer windows (150 s windows failed)


class Session:
    def __init__(self, rec):
        tab, _, lid = REC[rec]; self.rec = rec; self.lid = lid
        self.od = read_table(tab / 'platform__odom.csv.gz'); im = read_table(tab / 'sensors__imu_0__data.csv.gz')
        q = (im['qx'], im['qy'], im['qz'], im['qw'])
        self.it = im['t']; self.roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2))
        self.pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1)); self.yaw = np.unwrap(self.od['yaw'])
        idx = list(csv.DictReader(open(lid))); self.st = np.array([float(r['t']) for r in idx]); self.files = [r['file'] for r in idx]
        g = read_table(tab / 'sensors__gps_0__fix.csv.gz'); ok = np.isfinite(g['latitude']) & (g['status.status'] >= 0)
        self.gt, self.lat, self.lon = g['t'][ok], g['latitude'][ok], g['longitude'][ok]

    def pose(self, t):
        return np.interp(t, self.od['t'], self.od['x']), np.interp(t, self.od['t'], self.od['y']), np.interp(t, self.od['t'], self.yaw)

    def structure(self, t0, t1, every=1):
        P = []
        for k in np.flatnonzero((self.st >= t0) & (self.st <= t1))[::every]:
            xyz = np.load(self.lid.parent / 'lidar_npz' / f'{self.files[k]}.npz')['xyz'].astype(np.float64)
            r = np.hypot(xyz[:, 0], xyz[:, 1]); t = self.st[k]
            R = rot(np.interp(t, self.it, self.roll), np.interp(t, self.it, self.pitch), 0.0)
            lev = xyz @ R.T; h = lev[:, 2] - local_ground(lev)
            m = (r > 2) & (r < 35) & (h > 0.4) & (h < 3.0)
            x, y, yaw = self.pose(t); c, s = np.cos(yaw), np.sin(yaw); p = lev[m]
            P.append(np.c_[x + c * p[:, 0] - s * p[:, 1], y + s * p[:, 0] + c * p[:, 1]])
        if not P:
            return np.zeros((0, 2))
        P = np.vstack(P); v = np.unique(np.floor(P / 0.2).astype(np.int64), axis=0)
        return (v + 0.5) * 0.2


def local_ground(p, cell=1.0):
    """Ground height under each point: lowest return in its 3 x 3 neighbourhood of 1 m cells (slopes, canopy)."""
    ij = np.floor(p[:, :2] / cell).astype(np.int64); ij -= ij.min(0); nx, ny = ij.max(0) + 3
    G = np.full((nx, ny), np.inf); np.minimum.at(G, (ij[:, 0] + 1, ij[:, 1] + 1), p[:, 2])
    M = np.full_like(G, np.inf)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            M[1:-1, 1:-1] = np.minimum(M[1:-1, 1:-1], G[1 + dx:nx - 1 + dx, 1 + dy:ny - 1 + dy])
    g = M[ij[:, 0] + 1, ij[:, 1] + 1]
    return np.where(np.isfinite(g), g, -LIDAR_H)


def enu(lat, lon, lat0, lon0):
    return np.c_[(lon - lon0) * 111320 * np.cos(np.radians(lat0)), (lat - lat0) * 110540]


def rigid(src, dst):
    ms, md = src.mean(0), dst.mean(0); U, _, Vt = np.linalg.svd((dst - md).T @ (src - ms))
    R = U @ np.diag([1, np.sign(np.linalg.det(U @ Vt))]) @ Vt; return R, md - R @ ms


def to_enu(S, t0, t1, lat0, lon0):
    """Rigid odometry → ENU fit over [t0, t1] (odometry at GNSS times)."""
    m = (S.gt >= t0) & (S.gt <= t1)
    if m.sum() < 5:
        return None
    E = enu(S.lat[m], S.lon[m], lat0, lon0); x, y, _ = S.pose(S.gt[m]); return rigid(np.c_[x, y], E)


def raster(P, lo, n):
    ij = np.floor((P - lo) / CELL).astype(int); ok = (ij >= 0).all(1) & (ij < n).all(1)
    G = np.zeros((n, n), np.float32); np.add.at(G, (ij[ok, 1], ij[ok, 0]), 1.0); return np.minimum(G, 3.0)


def peaks(A, B, dev, yaw_range, max_shift, K=4):
    """Top-K distinct (R, t, score) with B ≈ R·A + t from occupancy cross-correlation over yaw (GPU FFT)."""
    ca = A.mean(0); n = 512; lo = ca - n * CELL / 2
    FB = torch.fft.rfft2(torch.tensor(raster(B, lo, n), device=dev)); cand = []
    for dy in np.arange(-yaw_range, yaw_range + 0.01, 0.5):
        th = np.radians(dy); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        GA = torch.tensor(raster((A - ca) @ R.T + ca, lo, n), device=dev)
        C = torch.fft.fftshift(torch.fft.irfft2(FB * torch.fft.rfft2(GA).conj(), s=(n, n)))
        v, i = torch.topk(C.flatten(), 20)
        for vv, ii in zip(v.tolist(), i.tolist()):
            iy, ix = divmod(ii, n); sh = np.array([(ix - n // 2) * CELL, (iy - n // 2) * CELL])
            if np.hypot(*sh) <= max_shift:
                cand.append((vv, R, ca - R @ ca + sh))
    cand.sort(key=lambda c: -c[0]); out = []
    for c in cand:
        if all(np.hypot(*(c[1] @ ca + c[2] - (o[1] @ ca + o[2]))) > 3 for o in out):
            out.append(c)
        if len(out) == K:
            break
    return out


def solve(A0, B, dev, yaw_range, max_shift):
    """ICP from each coarse peak; returns best (R, t, share, rms) and the margin to the best DIFFERENT solution."""
    sols = []
    ca = A0.mean(0)
    for _, Rc, tc in peaks(A0, B, dev, yaw_range, max_shift):
        R, t, share, rms = icp(A0, B, Rc, tc); sols.append((share, rms, R, t))
    if not sols:
        return None
    sols.sort(key=lambda z: -z[0]); b = sols[0]
    other = [z[0] for z in sols[1:] if np.hypot(*(z[2] @ ca + z[3] - (b[2] @ ca + b[3]))) > 1.0]
    return b[2], b[3], b[0], b[1], (b[0] - max(other)) if other else 1.0


def visits(Ts, pos, cen, radius, half=40):
    """Contiguous s3 time spans with the robot within radius of cen (pos = positions at Ts.gt or Ts.st)."""
    out = []
    tt = pos[0]; P = pos[1]; near = np.hypot(*(P - cen).T) < radius
    if near.sum() < 5:
        return out
    tn = tt[near]; Pn = P[near]
    for idx in np.split(np.arange(len(tn)), np.flatnonzero(np.diff(tn) > 10) + 1):
        if len(idx) < 5:
            continue
        mid = tn[idx][np.argmin(np.hypot(*(Pn[idx] - cen).T))]
        out.append((max(tn[idx][0], mid - half) - 5, min(tn[idx][-1], mid + half) + 5))
    return out


def icp(A, B, R, t, it=40):
    tree = cKDTree(B)
    for _ in range(it):
        Ap = A @ R.T + t; d, j = tree.query(Ap); keep = d < max(0.5, np.percentile(d, 70))
        dR, dt = rigid(Ap[keep], B[j[keep]]); R, t = dR @ R, dR @ t + dt
    d, _ = tree.query(A @ R.T + t); inl = d < 0.3
    return R, t, float(inl.mean()), float(np.sqrt(np.mean(d[inl] ** 2))) if inl.any() else float('nan')


def windows(rec):
    rows = [r for r in csv.DictReader(open(LAB[rec])) if r['kind'] == 'motion']; W = {}
    for r in rows:
        W.setdefault(r['run'], []).append(r)
    out = []
    for run, rs in W.items():
        t0 = min(float(r['t_start']) for r in rs); t1 = max(float(r['t_end']) for r in rs); n = max(1, int(np.ceil((t1 - t0) / WIN_S)))
        e = np.linspace(t0, t1, n + 1)
        for a, b in zip(e[:-1], e[1:]):
            out.append(dict(run=run, t0=a, t1=b, rows=[r for r in rs if a <= (float(r['t_start']) + float(r['t_end'])) / 2 <= b]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--source', required=True, choices=['s1', 's2'])
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([OUT / 'registration.json', OUT / f'registered_patches_{a.source}.csv', OUT / 'overlays'], overwrite=a.overwrite); dev = 'cuda' if torch.cuda.is_available() else 'cpu'; print('device', dev)
    (OUT / 'overlays').mkdir(parents=True, exist_ok=True)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    S = Session(a.source); T = {r: Session(r) for r in ('s3r1', 's3r2')}
    lat0, lon0 = float(np.mean(T['s3r1'].lat)), float(np.mean(T['s3r1'].lon))
    TE = {r: enu(s.lat, s.lon, lat0, lon0) for r, s in T.items()}
    TO = {r: np.c_[s.pose(s.st)[0], s.pose(s.st)[1]] for r, s in T.items()}
    cacheB = {}

    def tgt(r, b0, b1):
        k = (r, round(b0), round(b1))
        if k not in cacheB:
            cacheB[k] = T[r].structure(b0, b1)
        return cacheB[k]

    def plot(A, B, Rf, tf, title, name):
        fig, ax = plt.subplots(figsize=(5, 5)); Af = A @ Rf.T + tf
        ax.scatter(B[:, 0], B[:, 1], s=0.3, c='0.6'); ax.scatter(Af[:, 0], Af[:, 1], s=0.3, c='r'); ax.set_aspect('equal')
        ax.set_title(title, fontsize=7); fig.savefig(OUT / 'overlays' / name, dpi=90); plt.close(fig)

    WIN = windows(a.source); res = []; WA = []
    for w in WIN:
        tw = (w['t0'] - 2, w['t1'] + 2); fe = to_enu(S, *tw, lat0, lon0); A = S.structure(*tw); WA.append(A)
        rec = dict(run=w['run'], t0=w['t0'], t1=w['t1'], n_patches=len(w['rows']), n_src_pts=len(A), status='NO_MATCH')
        if fe is None or len(A) < 300:
            rec['status'] = 'NO_DATA'; res.append(rec); continue
        x, y, _ = S.pose(np.linspace(*tw, 20)); cen = (np.c_[x, y] @ fe[0].T + fe[1]).mean(0); best = None
        for r, Ts in T.items():
            for b0, b1 in visits(Ts, (Ts.gt, TE[r]), cen, 45):
                ft = to_enu(Ts, b0, b1, lat0, lon0); B = tgt(r, b0, b1)
                if ft is None or len(B) < 300:
                    continue
                R0 = ft[0].T @ fe[0]; t0 = ft[0].T @ (fe[1] - ft[1]); A0 = A @ R0.T + t0
                so = solve(A0, B, dev, 25.0, 35.0)
                if so is None:
                    continue
                R, t, share, rms, margin = so
                if best is None or share > best['share']:
                    best = dict(share=share, rms=rms, margin=margin, target=r, b=(b0, b1), R=R @ R0, t=R @ t0 + t,
                                gshift=float(np.hypot(*((R @ t0 + t) - t0 + ((R @ R0) - R0) @ A.mean(0)))))
        if best:
            ok = best['share'] >= 0.6 and best['rms'] <= 0.13 and best['margin'] >= 0.15
            rec.update(target=best['target'], target_t=list(best['b']), inlier_share=round(best['share'], 3), inlier_rms_m=round(best['rms'], 3),
                       margin=round(best['margin'], 3), gnss_guess_shift_m=round(best['gshift'], 2), start='gnss',
                       R=best['R'].round(6).tolist(), t=best['t'].round(4).tolist(), status='ACCEPT' if ok else 'REJECT')
            plot(A, tgt(best['target'], *best['b']), best['R'], best['t'], f"{a.source} {w['run']} {w['t0']:.0f} → {best['target']}: {rec['status']} share {best['share']:.2f} margin {best['margin']:.2f}",
                 f"{a.source}_{w['run']}_{int(w['t0'])}.png")
        res.append(rec); print(json.dumps({k: rec.get(k) for k in ('run', 'n_patches', 'target', 'inlier_share', 'inlier_rms_m', 'margin', 'gnss_guess_shift_m', 'status')}))
    changed = True
    while changed:
        changed = False; acc = [k for k, r in enumerate(res) if r['status'] == 'ACCEPT']
        for k, r in enumerate(res):
            if r['status'] in ('ACCEPT', 'NO_DATA') or not acc:
                continue
            tried = r.setdefault('tried_from', [])
            nbs = [m for m in sorted(acc, key=lambda m: abs(res[m]['t0'] - r['t0']))[:3] if m not in tried and abs(res[m]['t0'] - r['t0']) <= 900]
            if not nbs:
                continue
            nb = nbs[0]; tried.append(nb); changed = True
            tr = res[nb]['target']; Ts = T[tr]; R0, t0 = np.array(res[nb]['R']), np.array(res[nb]['t'])
            A0 = WA[k] @ R0.T + t0; cen = A0.mean(0); best = None
            for b0, b1 in visits(Ts, (Ts.st, TO[tr]), cen, 20):
                B = tgt(tr, b0, b1)
                if len(B) < 300:
                    continue
                so = solve(A0, B, dev, 6.0, 10.0)
                if so and (best is None or so[2] > best[0][2]):
                    best = (so, (b0, b1))
            if best is None:
                continue
            (R, t, share, rms, margin), bb = best; Rf, tf = R @ R0, R @ t0 + t
            shift = float(np.hypot(*(tf - t0 + (Rf - R0) @ WA[k].mean(0))))
            ok = share >= 0.6 and rms <= 0.13 and margin >= 0.15 and shift <= 3.0
            if ok or share > r.get('inlier_share', 0):
                r.update(target=tr, target_t=list(bb), inlier_share=round(share, 3), inlier_rms_m=round(rms, 3), margin=round(margin, 3),
                         shift_from_neighbour_m=round(shift, 2), start=f'propagated from window {nb}',
                         R=Rf.round(6).tolist(), t=tf.round(4).tolist(), status='ACCEPT' if ok else 'REJECT')
            print('propagated', json.dumps({q: r.get(q) for q in ('run', 'n_patches', 'inlier_share', 'inlier_rms_m', 'margin', 'shift_from_neighbour_m', 'status')}))
            if ok:
                plot(WA[k], tgt(tr, *bb), Rf, tf, f"{a.source} {r['run']} {r['t0']:.0f} → {tr}: propagated ACCEPT share {share:.2f}", f"{a.source}_{r['run']}_{int(r['t0'])}.png")
    reg_rows = []
    for w, r in zip(WIN, res):
        if 'R' not in r:
            continue
        Rf, tf = np.array(r['R']), np.array(r['t'])
        for q in w['rows']:
            pp = Rf @ np.array([float(q['x']), float(q['y'])]) + tf; yaw = float(q['yaw']) + np.arctan2(Rf[1, 0], Rf[0, 0])
            reg_rows.append(dict(patch_id=f"{q['session']}_{q['run']}_{int(q['unit']):05d}", target=r['target'], x=round(pp[0], 3), y=round(pp[1], 3),
                                 yaw=round(float(np.arctan2(np.sin(yaw), np.cos(yaw))), 4), status=r['status'],
                                 inlier_share=r['inlier_share'], inlier_rms_m=r['inlier_rms_m']))
    for k in range(1, len(res)):                       # consistency of neighbouring accepted windows of one run
        p_, q_ = res[k - 1], res[k]
        if p_['status'] == q_['status'] == 'ACCEPT' and p_['run'] == q_['run'] and p_['target'] == q_['target']:
            P = np.array([[float(r['x']), float(r['y'])] for r in WIN[k]['rows']])
            if len(P):
                d = np.hypot(*((P @ np.array(p_['R']).T + p_['t']) - (P @ np.array(q_['R']).T + q_['t'])).T)
                q_['consistency_with_previous_m'] = round(float(np.median(d)), 3)
    js = OUT / 'registration.json'; allr = json.load(open(js)) if js.exists() else {}
    allr[a.source] = res; json.dump(allr, open(js, 'w'), indent=1)
    with open(OUT / f'registered_patches_{a.source}.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(reg_rows[0])); wr.writeheader(); wr.writerows(reg_rows)
    acc = [r for r in res if r['status'] == 'ACCEPT']
    print(f"{a.source}: windows {len(res)}, accepted {len(acc)}, patches registered {sum(r['n_patches'] for r in acc)} of {sum(r['n_patches'] for r in res)}; "
          f"consistency {[r.get('consistency_with_previous_m') for r in res if 'consistency_with_previous_m' in r]}")


if __name__ == '__main__':
    main()
