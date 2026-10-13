#!/usr/bin/env python3
"""Addendum M: our own dataset from RAW drone and front-camera images, labelled from the robot's sensors; drone vs front.
REAL Jackal j100_0751 + DJI video, session 3 (R1, R2). GPU for all image work.

Preregistered in results/20261008_jackal_s3_drone_patches/PROTOCOL.md (Addendum M).
1. Track points every 0.35 m of odometry travel; Mz / Momega from raw IMU over the 1.5 m window; steady filter; surface
   from the nearest eye-verified v5 patch (<= 0.6 m).
2. Drone feature: DINOv2 on whole drone frames (north-up, 1.25 cm/px, +-10 m, robot blanked 1 m); mean token in the
   point's 1.5 m square over frames with the point 1.9–4.0 m from the robot.
3. Front feature: DINOv2 on whole D435 images (672 x 504, every 3rd frame); tokens covered by the projected 1.5 m square,
   NEAR (2–5 m ahead) and FAR (5–10 m ahead), averaged over frames.
4. Paper head (3 seeds) vs constant and surface type; J1 (40 m along-track blocks, 5 folds) and J3 (R1 -> R2);
   paired drone vs front; leak control (J1 test points > 10 m from training).
Endpoint-corrected version writes datasets/20261012_raw_image_dataset_endpoint_v2/ and
results/20261012_raw_image_dataset_endpoint_v2/ (backbone suffix before endpoint_v2 when applicable).
Historical uncorrected outputs remain unchanged. --reuse reads this version's cached features;
--overwrite is required to replace an existing evaluation.
"""
import csv
import gzip
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as Fnn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_odom_mosaic import frame_mappings  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402
import front_camera_model as FCM  # noqa: E402
from dino_whole_frame import REC, mlp_head, boot, dinov2, MEAN, STD, DEV, BACKBONE, PS as BPS  # noqa: E402
from ml.terrain_costs.windows import interval_labels  # noqa: E402

SUF = ('' if BACKBONE == 'dinov2' else '_' + BACKBONE) + '_endpoint_v2'
DS = ROOT / f'datasets/20261012_raw_image_dataset{SUF}'; OUT = ROOT / f'results/20261012_raw_image_dataset{SUF}'
FH = 504 if BPS == 14 else 512                                                   # front image height: multiple of the stride
TAB = {'s3r1': ROOT / 'datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1',
       's3r2': ROOT / 'datasets/field/20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1'}
CAL = ROOT / 'config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json'
STEP, RES, HALF, PS = 0.35, 0.0125, 10.0, BPS; NPX = int(2 * HALF / RES) // PS * PS; NT = NPX // PS


# ------------------------------------------------------------------ 1. track points and labels from raw sensors
def track_points(rec, v5):
    T = TAB[rec] / 'tables'; od = read_table(T / 'platform__odom.csv.gz'); im = read_table(T / 'sensors__imu_0__data_raw.csv.gz')
    cm = read_table(T / 'joy_teleop__cmd_vel.csv.gz'); ct = cm['t'] if 't' in cm else cm['t_bag']
    t, x, y, vx = od['t'], od['x'], od['y'], od['vx']; yaw = np.unwrap(od['yaw'])
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    fs = 1 / np.median(np.diff(im['t'])); acc = np.gradient(np.convolve(vx, np.ones(10) / 10, 'same'), t); yr = np.degrees(np.gradient(yaw, t))
    su, iu = np.unique(s, return_index=True); tu = t[iu]
    pts = []; vxy = np.array([p['xy_yaw'][:2] for p in v5]); vter = [p['terrain'] for p in v5]
    for sk in np.arange(1.0, s[-1] - 1.0, STEP):
        tc, ta, tb = np.interp([sk, sk - 0.75, sk + 0.75], su, tu)
        m = (t >= ta) & (t <= tb); v = vx[m]
        if m.sum() < 5 or v.mean() < 0.2:
            continue
        mc = (ct >= ta) & (ct <= tb); cr = float(np.ptp(cm['linear.x'][mc])) if mc.sum() > 1 else 0.0
        steady = (v.std() / v.mean() < 0.10) and (np.abs(acc[m]).max() < 0.5) and (np.abs(yr[m]).max() < 10) and (cr < 0.05)
        px, py = np.interp(tc, t, x), np.interp(tc, t, y); h = float(np.interp(tc, t, yaw))
        d = np.hypot(vxy[:, 0] - px, vxy[:, 1] - py) if len(vxy) else np.array([np.inf])
        sur = vter[int(np.argmin(d))] if d.min() <= 0.6 else ''
        labels = interval_labels(im['az'], im['gx'], im['gy'], im['t'], ta, tb, fs)
        mz, mo = labels['Mz'], labels['Momega']
        pts.append(dict(point_id=f'{rec}_{len(pts):05d}', rec=rec, s_m=round(float(sk), 2), t=round(float(tc), 3), x=round(float(px), 3),
                        y=round(float(py), 3), heading=round(h, 4), Mz=round(mz, 5), Momega=round(mo, 5), steady=int(steady), surface=sur,
                        block40=f'{rec}_{int(sk // 40):03d}', stretch10=f'{rec}_{int(sk // 10):04d}', speed=round(float(v.mean()), 3),
                        t_start=float(ta), t_end=float(tb), imu_center_t=labels['imu_center_t'], label_version='endpoint_v2'))
    return pts


# ------------------------------------------------------------------ 2. drone features
def drone_features(rec, P, fwd):
    R = REC[rec]; trk = np.load(R['track']); tel = np.genfromtxt(R['tel'], delimiter=',', names=True); off = json.load(open(R['clock']))['offset_s']
    od = read_table(R['odom']); chk = {int(r['frame']): int(r['flag']) for r in csv.DictReader(open(R['check']))}
    maps = frame_mappings(trk, tel, off, od, chk, 48, 2.0, 2590.0); tw, th = float(trk['width']), float(trk['height']); sc = 1920 / tw
    xy = np.array([[p['x'], p['y']] for p in P]); hd = np.array([p['heading'] for p in P]); acc = {}
    g1 = (torch.arange(NPX, device=DEV) + 0.5) * RES - HALF; mask = (torch.hypot(g1[None, :], g1[:, None]) > 1.0)[None, None].float()
    tok = (np.arange(NT) + 0.5) * PS * RES - HALF; TX, TY = np.meshgrid(tok, -tok)                 # token centres rel. to robot (north-up)
    cap = cv2.VideoCapture(str(R['video'])); want = sorted(maps); ws = set(want); pos = want[0]; cap.set(cv2.CAP_PROP_POS_FRAMES, pos); n = 0
    while pos <= want[-1]:
        if not cap.grab():
            break
        if pos in ws:
            _, img = cap.retrieve(); img = cv2.resize(img, (1920, int(round(th * sc))), interpolation=cv2.INTER_AREA)
            M, c0, Rri, _, rp = maps[pos]
            xs = rp[0] + g1; ys = rp[1] - g1; gy, gx = torch.meshgrid(ys, xs, indexing='ij')
            Pq = torch.stack([gx - c0[0], gy - c0[1]], -1).double(); Mt = torch.tensor(M, device=DEV); Rt = torch.tensor(Rri, device=DEV)
            rr = Pq @ Mt[:, :2].T + Mt[:, 2]; q = torch.cat([rr, torch.ones_like(rr[..., :1])], -1) @ Rt.T; uv = q[..., :2] / q[..., 2:3]
            u, v = uv[..., 0] * sc, uv[..., 1] * sc; W0, H0 = tw * sc, th * sc
            ok = (u > 0.03 * W0) & (u < 0.97 * W0) & (v > 0.03 * H0) & (v < 0.97 * H0)
            it = torch.from_numpy(img[..., ::-1].copy()).to(DEV).permute(2, 0, 1)[None].float().div(255)
            gimg = Fnn.grid_sample(it, torch.stack([u / (W0 - 1) * 2 - 1, v / (H0 - 1) * 2 - 1], -1).float()[None], mode='bilinear', align_corners=True)
            x = (gimg - MEAN) / STD * ok[None, None].float() * mask
            Tn = fwd(x)[0].float().reshape(NT, NT, -1).cpu().numpy(); tv = (Fnn.avg_pool2d(ok[None, None].float(), PS)[0, 0] > 0.9).cpu().numpy()
            d = np.hypot(*(xy - rp).T)
            for k in np.flatnonzero((d >= 1.9) & (d <= 4.0)):
                rx, ry = TX - (xy[k, 0] - rp[0]), TY - (xy[k, 1] - rp[1]); c, s = np.cos(-hd[k]), np.sin(-hd[k])
                m = (np.abs(rx * c - ry * s) <= 0.75) & (np.abs(rx * s + ry * c) <= 0.75) & tv
                if m.sum() >= 16:
                    a = acc.setdefault(k, [0, 0]); a[0] = a[0] + Tn[m].mean(0); a[1] += 1
            n += 1
        pos += 1
    cap.release(); print(f'  drone {rec}: {n} frames, {len(acc)} points with a feature', flush=True)
    return {P[k]['point_id']: (a[0] / a[1], a[1]) for k, a in acc.items()}


# ------------------------------------------------------------------ 3. front features
def front_features(rec, P, fwd):
    T = TAB[rec] / 'tables'; media = TAB[rec] / 'media'
    info = read_table(T / 'sensors__camera_0__color__camera_info.csv.gz')
    K = np.array([[info['k.0'][0], 0, info['k.2'][0]], [0, info['k.4'][0], info['k.5'][0]], [0, 0, 1]]); W, H = int(info['width'][0]), int(info['height'][0])
    cal, _, _ = FCM.load_calib(CAL); od = read_table(T / 'platform__odom.csv.gz'); im = read_table(T / 'sensors__imu_0__data.csv.gz')
    q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
    roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
    idx = list(csv.DictReader(gzip.open(media / 'd435_color_frames.csv.gz', 'rt'))); jpg = media / 'color_jpg'; have = {int(p.stem) for p in jpg.glob('*.jpg')}
    fr = np.array([int(r['frame']) for r in idx if int(r['frame']) in have])[::3]; ft = np.array([float(r['t']) for r in idx if int(r['frame']) in have])[::3]
    xy = np.array([[p['x'], p['y']] for p in P]); hd = np.array([p['heading'] for p in P]); tp = np.array([p['t'] for p in P])
    sq = np.array([[a, b] for a in np.linspace(-0.75, 0.75, 7) for b in np.linspace(-0.75, 0.75, 7)])
    TW, TH = 672 // PS, FH // PS; sx, sy = 672 / W, FH / H
    acc = {'near': {}, 'far': {}, 'sky': {}}
    yaw_u = np.unwrap(od['yaw']); cx = np.interp(ft, od['t'], od['x']); cy = np.interp(ft, od['t'], od['y']); cyaw = np.interp(ft, od['t'], yaw_u)
    crl = np.interp(ft, im['t'], roll); cpt = np.interp(ft, im['t'], pitch)
    def load(f):
        return cv2.resize(cv2.imread(str(jpg / f'{f:06d}.jpg'))[..., ::-1], (672, FH), interpolation=cv2.INTER_AREA)
    with ThreadPoolExecutor(16) as ex:
        for b0 in range(0, len(fr), 64):
            bi = np.arange(b0, min(b0 + 64, len(fr))); imgs = list(ex.map(load, fr[bi]))
            x = torch.from_numpy(np.stack(imgs)).to(DEV).permute(0, 3, 1, 2).float().div(255); x = (x - MEAN) / STD
            Tb = fwd(x).float().reshape(len(bi), TH, TW, -1).cpu().numpy()
            for j, i in enumerate(bi):
                dx, dy = xy[:, 0] - cx[i], xy[:, 1] - cy[i]; c, s = np.cos(cyaw[i]), np.sin(cyaw[i]); fwd_d = dx * c + dy * s; lat = -dx * s + dy * c
                cand = np.flatnonzero((fwd_d >= 2) & (fwd_d <= 10) & (np.abs(lat) < fwd_d) & (tp > ft[i]) & (tp < ft[i] + 40))
                if not len(cand):
                    continue
                Rc, C = FCM.camera_pose(cal, cx[i], cy[i], cyaw[i], crl[i], cpt[i])
                for k in cand:
                    ch, sh = np.cos(hd[k]), np.sin(hd[k])
                    G = np.c_[xy[k, 0] + ch * sq[:, 0] - sh * sq[:, 1], xy[k, 1] + sh * sq[:, 0] + ch * sq[:, 1], np.zeros(len(sq))]
                    uv, z = FCM.project(K, Rc, C, G)
                    if (z <= 0).any() or (uv[:, 0] < 0).any() or (uv[:, 0] >= W).any() or (uv[:, 1] < 0).any() or (uv[:, 1] >= H).any():
                        continue
                    ti = np.unique(np.c_[np.clip((uv[:, 1] * sy) // PS, 0, TH - 1), np.clip((uv[:, 0] * sx) // PS, 0, TW - 1)].astype(int), axis=0)
                    f = Tb[j][ti[:, 0], ti[:, 1]].mean(0); band = 'near' if fwd_d[k] <= 5 else 'far'
                    a = acc[band].setdefault(k, [0, 0, 0.0]); a[0] = a[0] + f; a[1] += 1; a[2] += fwd_d[k]
                    if band == 'near':                     # control: top quarter of the SAME frame (sky, buildings, no ground)
                        b_ = acc['sky'].setdefault(k, [0, 0, 0.0]); b_[0] = b_[0] + Tb[j][:TH // 4].reshape(-1, Tb.shape[-1]).mean(0); b_[1] += 1
            if b0 % 6400 == 0:
                print(f'  front {rec}: {b0}/{len(fr)} frames', flush=True)
    return {b: {P[k]['point_id']: (a[0] / a[1], a[1], a[2] / a[1]) for k, a in acc[b].items()} for b in acc}


# ------------------------------------------------------------------ 4. evaluation
def surface_pred(ytr, str_, ste):
    mu = ytr.mean(); return np.array([ytr[str_ == u].mean() if (str_ == u).any() else mu for u in ste])


def main():
    from output_safety import guard_outputs, consume_overwrite_flag
    overwrite = consume_overwrite_flag()
    reuse = '--reuse' in sys.argv and (DS / 'features.npz').exists()
    targets = [OUT / 'results.json', OUT / 'RESULTS.md', OUT / 'rmse.png']
    if not reuse:
        targets += [DS / 'points.csv', DS / 'features.npz']
    guard_outputs(targets, overwrite=overwrite)
    t0 = time.time(); DS.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    v5 = json.load(open(ROOT / 'datasets/20261011_prior_map_v5/dataset.json'))['samples']
    reuse = '--reuse' in sys.argv and (DS / 'features.npz').exists()
    if reuse:
        P = list(csv.DictReader(open(DS / 'points.csv'))); z = np.load(DS / 'features.npz', allow_pickle=True)
        for p in P:
            for k in ('s_m', 't', 'x', 'y', 'heading', 'Mz', 'Momega', 'speed'):
                p[k] = float(p[k])
            p['steady'] = int(p['steady'])
        F = {k: dict(zip(z[k + '_id'], z[k])) for k in ('drone', 'near', 'far', 'sky') if k in z}
    else:
        P = []
        for rec in ('s3r1', 's3r2'):
            P += track_points(rec, [s for s in v5 if s['recording'] == rec])
        print(f'{len(P)} track points, {sum(p["steady"] for p in P)} steady, {sum(bool(p["surface"]) for p in P)} with surface', flush=True)
        with open(DS / 'points.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(P[0])); w.writeheader(); w.writerows(P)
        fwd = dinov2(); F = {'drone': {}, 'near': {}, 'far': {}, 'sky': {}}; nfr = {}
        for rec in ('s3r1', 's3r2'):
            Pr = [p for p in P if p['rec'] == rec]
            for pid, (f, n) in drone_features(rec, Pr, fwd).items():
                F['drone'][pid] = f
            ff = front_features(rec, Pr, fwd)
            for b in ('near', 'far', 'sky'):
                for pid, (f, n, d) in ff[b].items():
                    F[b][pid] = f
            print(f'{rec} done, {time.time() - t0:.0f} s', flush=True)
        np.savez_compressed(DS / 'features.npz', **{k + '_id': np.array(list(v)) for k, v in F.items()}, **{k: np.array(list(v.values()), np.float32) for k, v in F.items()})
    use = [p for p in P if p['steady'] and p['surface']]
    L = ['# Addendum M — own dataset from raw drone and front images (REAL Jackal, session 3)', '',
         f"Track points: {len(P)} (every {STEP} m); steady with a surface: {len(use)}. With a drone feature: "
         f"{sum(p['point_id'] in F['drone'] for p in use)}; front NEAR (2–5 m): {sum(p['point_id'] in F['near'] for p in use)}; "
         f"front FAR (5–10 m): {sum(p['point_id'] in F['far'] for p in use)}.", '',
         'Paper head (384-256-64-1 sigmoid, 3 seeds). Δ = RMSE(first) − RMSE(second); PASS = 95 % CI < 0.', '']
    res = {}
    blocks = sorted({p['block40'] for p in use}); fold_of = {b: i % 5 for i, b in enumerate(blocks)}
    tests = {'J1': [(lambda p, f=f: fold_of[p['block40']] == f) for f in range(5)], 'J3': [lambda p: p['rec'] == 's3r2']}
    rows_fig = []
    for J, folds in tests.items():
        for metric in ('Mz', 'Momega'):
            for setname, keys in (('drone', ('drone',)), ('front NEAR 2–5 m', ('near',)), ('front FAR 5–10 m', ('far',)),
                                  ('paired drone vs NEAR', ('drone', 'near')), ('paired drone vs FAR', ('drone', 'far')),
                                  ('CONTROL front sky/buildings only (same frames as NEAR)', ('sky',))):
                Q = [p for p in use if all(p['point_id'] in F[k] for k in keys)]
                if len(Q) < 50:
                    continue
                y = np.array([p[metric] for p in Q]); su = np.array([p['surface'] for p in Q]); cl = np.array([p['stretch10'] for p in Q])
                xy = np.array([[p['x'], p['y']] for p in Q]); rc = np.array([p['rec'] for p in Q])
                pred = {k: np.full(len(Q), np.nan) for k in ('constant', 'surface') + keys}; core = np.zeros(len(Q), bool)
                for ft_ in folds:
                    te = np.array([ft_(p) for p in Q]); tr = ~te
                    if J == 'J3':
                        tr = rc == 's3r1'
                    if tr.sum() < 30 or te.sum() == 0:
                        continue
                    pred['constant'][te] = y[tr].mean(); pred['surface'][te] = surface_pred(y[tr], su[tr], su[te])
                    for k in keys:
                        X = np.array([F[k][p['point_id']] for p in Q]); pred[k][te] = mlp_head(X[tr], y[tr], X[te])
                    for i in np.flatnonzero(te):
                        same = tr & (rc == rc[i]); core[i] = (not same.any()) or np.hypot(*(xy[same] - xy[i]).T).min() > 10
                subsets = [('all', np.ones(len(Q), bool))] + ([('> 10 m from training', core)] if J == 'J1' else [])
                for sname, m0 in subsets:
                    ok = m0 & np.all([np.isfinite(v) for v in pred.values()], 0)
                    if ok.sum() < 30:
                        continue
                    yy, cc = y[ok], cl[ok]; R = {k: float(np.sqrt(np.mean((v[ok] - yy) ** 2))) for k, v in pred.items()}
                    comps = [(k, 'surface') for k in keys] + [(k, 'constant') for k in keys] + ([('drone', keys[1])] if len(keys) == 2 else [])
                    out = {f'{a} - {b}': boot(yy, pred[a][ok], pred[b][ok], cc) for a, b in comps}
                    res[f'{J}|{metric}|{setname}|{sname}'] = dict(n=int(ok.sum()), rmse=R, diff=out)
                    fm = (lambda v: f'{v:.4f}') if metric == 'Momega' else (lambda v: f'{v:.3f}')
                    L += [f'## {J} — {metric} — {setname} — {sname} (n = {int(ok.sum())})', '',
                          'RMSE: ' + ', '.join(f'{k} {fm(v)}' for k, v in R.items()), '', '| comparison | Δ [95 % CI] | verdict |', '|---|---|---|']
                    L += [f"| {k} | {fm(d['point'])} [{fm(d['ci'][0])}, {fm(d['ci'][1])}] | {d['verdict']} |" for k, d in out.items()] + ['']
                    if metric == 'Mz' and sname == 'all' and len(keys) == 1 and keys[0] != 'sky':
                        rows_fig.append((J, setname, R))
    json.dump(res, open(OUT / 'results.json', 'w'), indent=1, default=float)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14, 5), constrained_layout=True)
    for a_, J in zip(ax, ('J1', 'J3')):
        R = {s: r for j, s, r in rows_fig if j == J}
        if not R:
            continue
        lab = ['guess average', 'surface type'] + list(R); val = [R[next(iter(R))]['constant'], R[next(iter(R))]['surface']] + [r[{'drone': 'drone', 'front NEAR 2–5 m': 'near', 'front FAR 5–10 m': 'far'}[s]] for s, r in R.items()]
        a_.bar(range(len(val)), val, color=['#bbbbbb', '#555555', '#2f6fb2', '#d9822b', '#e8b07a'][:len(val)])
        for i, v_ in enumerate(val):
            a_.text(i, v_ + 0.003, f'{v_:.3f}', ha='center', fontsize=10)
        a_.set_xticks(range(len(val))); a_.set_xticklabels(lab, rotation=15); a_.set_ylabel('vibration error (RMSE, lower is better)')
        a_.set_title({'J1': 'Within session 3 (held-out 40 m stretches)', 'J3': 'Run 1 → run 2 (other field)'}[J])
    fig.savefig(OUT / 'rmse.png', dpi=100)
    L += ['', f'Run time {time.time() - t0:.0f} s on {torch.cuda.get_device_name(0)}. Note: baselines differ slightly between rows because each row uses the points that have that feature.']
    (OUT / 'RESULTS.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
