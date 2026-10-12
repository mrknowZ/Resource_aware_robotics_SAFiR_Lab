#!/usr/bin/env python3
"""Pixel-by-pixel check: is the FRONT-camera patch the same ground as the DRONE patch? REAL s3 data; GPU.

For each paired s3 patch (datasets/20261011_jackal_front_s123, s3 samples; its canonical front view = frame and
distance), the front camera frame is projected onto the ground (flat ground, robot pose from odometry + IMU roll/pitch)
as a 3 m × 3 m image in the patch's axes (2.5 cm/px), for two camera mounts:
  EST   = config/field/camera/j100_0751_d435_mount_ESTIMATED_20261010.json (used for all front datasets so far);
  DEPTH = config/field/camera/j100_0751_d435_mount_DEPTH_20261011.json (from the D435 depth stream).
The drone mosaic of the same recording (results/20261010_s3_deployment/mosaic_r{1,2}.npz, same odometry frame,
2.5 cm/px) is sampled as a 5 m × 5 m image in the same axes. Both use grey + 2 × yellowness (feat_src) and are converted to high-pass images (subtract the
0.5 m local mean, divide by the local std) and compared by masked normalised cross-correlation over every shift of
±1 m (conv2d on the GPU).
Per pair: NCC at zero shift (= our assumed alignment), best NCC and its shift (forward, left), uniqueness (best / best
≥ 0.2 m away), and the pixel NCC of the 1.5 m patch itself at zero and at the best shift.
A match is CLEAR if best NCC ≥ 0.3 and uniqueness ≥ 1.2; only clear matches measure the alignment error. Statistics use the
'featured' pairs (top 25 % of structure in both images); plain asphalt/grass shows no common detail at these resolutions.
Writes results/20261011_front_drone_pixel_check/{pairs.csv, SUMMARY.md, summary.json} and one comparison image per
pair in datasets/20261011_front_drone_pixel_check/pairs/<patch_id>.jpg:
  [camera frame + patch outline] [front ground view 3 m] [drone map, assumed spot] [drone map, best match] [drone patch]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import gzip
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402
from front_camera_model import camera_pose, load_calib  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/20261011_front_drone_pixel_check'; IMG = ROOT / 'datasets/20261011_front_drone_pixel_check/pairs'
FS = ROOT / 'datasets/field/20261007_jackal_outdoor_s3'
REC = {'s3r1': (FS / '20261007T212358Z_j100_0751_s3_clean_v1', ROOT / 'results/20261010_s3_deployment/mosaic_r1.npz'),
       's3r2': (FS / '20261007T220054Z_j100_0751_s3_clean_v1', ROOT / 'results/20261010_s3_deployment/mosaic_r2.npz')}
RES = 0.025; T_M = 3.0; S_M = 5.0; n = int(T_M / RES); m = int(S_M / RES); P = int(1.5 / RES)


def feat_src(bgr):
    """Image used for matching: grey + 2 × yellowness ((R + G) / 2 − B). Yellow road paint is nearly invisible in grey
    (same brightness as asphalt), and paint is the main feature shared by the front camera and the drone."""
    f = bgr.astype(np.float32); gray = f.mean(2); yel = np.clip((f[..., 2] + f[..., 1]) / 2 - f[..., 0], 0, None)
    return gray + 2 * yel


def axes_grid(size_m, dev):
    k = int(size_m / RES); u = (torch.arange(k, device=dev) + 0.5) * RES - size_m / 2
    Fw, Lf = torch.meshgrid(u.flip(0), u.flip(0), indexing='ij'); return Fw, Lf      # rows: far→near, cols: left→right


def local_norm(x, mask=None):
    """High-pass image (0.5 m box): x − local mean inside the mask, lightly smoothed (5 cm). NOT divided by the local std:
    dividing amplified noise on plain asphalt/grass (first run: NCC ≈ 0 everywhere), so strong structure (paint, cracks,
    edges) must dominate. Returns the image; its std is the feature strength."""
    k = int(0.5 / RES) | 1; w = torch.ones(1, 1, k, k, device=x.device)
    M = torch.ones_like(x) if mask is None else mask.float()
    cnt = F.conv2d(M, w, padding=k // 2).clamp(min=1); mu = F.conv2d(x * M, w, padding=k // 2) / cnt
    hp = (x - mu) * M; g = torch.tensor([1., 2., 1.], device=x.device); g = (g[:, None] * g[None]) / 16
    return F.conv2d(hp, g[None, None], padding=1) * M


def masked_ncc(A, MA, B):
    """NCC of template A (mask MA) at every position in B (valid conv)."""
    A = A * MA; nA = MA.sum(); A = (A - A.sum() / nA) * MA; sA = (A ** 2).sum().sqrt()
    num = F.conv2d(B, A); sB = F.conv2d(B, MA); sB2 = F.conv2d(B ** 2, MA)
    den = (sB2 - sB ** 2 / nA).clamp(min=1e-6).sqrt() * sA
    return (num / den)[0, 0]


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT, IMG], overwrite=overwrite)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'; print('device', dev)
    OUT.mkdir(parents=True, exist_ok=True); IMG.mkdir(parents=True, exist_ok=True)
    cals = {k: load_calib(ROOT / f'config/field/camera/j100_0751_d435_mount_{f}.json')[0] for k, f in (('EST', 'ESTIMATED_20261010'), ('DEPTH', 'DEPTH_20261011'))}
    FRONT = [s for s in json.load(open(ROOT / 'datasets/20261011_jackal_front_s123/dataset.json'))['samples'] if s['patch_id'].startswith('s3')]
    DRONE = {s['patch_id']: s for s in json.load(open(ROOT / 'datasets/20261010_jackal_s3_pair_drone/dataset.json'))['samples']}
    Ft, Lt = axes_grid(T_M, dev); Fs, Ls = axes_grid(S_M, dev); rows = []
    for rec, (base, mos_path) in REC.items():
        tab = base / 'tables'; med = base / 'media'
        info = read_table(tab / 'sensors__camera_0__color__camera_info.csv.gz')
        K = (float(info['k.0'][0]), float(info['k.4'][0]), float(info['k.2'][0]), float(info['k.5'][0])); Wc, Hc = int(info['width'][0]), int(info['height'][0])
        od = read_table(tab / 'platform__odom.csv.gz'); im = read_table(tab / 'sensors__imu_0__data.csv.gz'); yaw_od = np.unwrap(od['yaw'])
        q = (im['qx'], im['qy'], im['qz'], im['qw'])
        roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
        ft = {int(r['frame']): float(r['t']) for r in csv.DictReader(gzip.open(med / 'd435_color_frames.csv.gz', 'rt'))}
        mz = np.load(mos_path); x0, y0, mres = float(mz['x0']), float(mz['y0']), float(mz['res'])
        MG = torch.tensor(feat_src(mz['rgb']), device=dev, dtype=torch.float16)[None, None]
        MV = torch.tensor(mz['valid'], device=dev, dtype=torch.float16)[None, None]; Hm, Wm = mz['valid'].shape
        MC = mz['rgb']
        for s in [x for x in FRONT if x['patch_id'].startswith(rec)]:
            pid = s['patch_id']; v = s['views'][0]; fr = v['frame']; t = ft[fr]; px, py = s['xy_yaw'][0], s['xy_yaw'][1]
            pyaw = float(DRONE[pid]['xy_yaw'][2]) if pid in DRONE and len(DRONE[pid]['xy_yaw']) > 2 else None
            if pyaw is None:     # heading of the robot at the patch time
                pyaw = float(np.interp(s['t'], od['t'], yaw_od))
            c, sn = np.cos(pyaw), np.sin(pyaw)
            img = cv2.imread(str(med / 'color_jpg' / f'{fr:06d}.jpg'))
            if img is None:
                continue
            G = torch.tensor(feat_src(img), device=dev, dtype=torch.float32)[None, None]
            pose = (np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], yaw_od), np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
            # drone mosaic tile (search area)
            Xs = px + c * Fs - sn * Ls; Ys = py + sn * Fs + c * Ls
            gs = torch.stack([((Xs - x0) / mres + 0.5) / Wm * 2 - 1, ((Ys - y0) / mres + 0.5) / Hm * 2 - 1], -1)[None].half()
            B = F.grid_sample(MG, gs, align_corners=False).float(); BV = F.grid_sample(MV, gs, mode='nearest', align_corners=False).float()
            if BV.mean() < 0.6:
                rows.append(dict(patch_id=pid, status='no_drone_map')); continue
            Bn = local_norm(B, BV > 0); row = dict(patch_id=pid, recording=rec, terrain=s['terrain'], frame=fr, distance_m=v['distance_m'], status='ok')
            cc = (m - n) // 2; row['drone_feature'] = round(float(Bn[..., cc:cc + n, cc:cc + n].std()), 2)
            tiles = {}
            for cname, cal in cals.items():
                Rc, C = camera_pose(cal, *pose); Rc = torch.tensor(Rc, device=dev, dtype=torch.float32); C = torch.tensor(C, device=dev, dtype=torch.float32)
                Gw = torch.stack([px + c * Ft - sn * Lt, py + sn * Ft + c * Lt, torch.zeros_like(Ft)], -1) - C
                Xc = Gw @ Rc; z = Xc[..., 2]; u = Xc[..., 0] / z * K[0] + K[2]; vv = Xc[..., 1] / z * K[1] + K[3]
                ok = (z > 0.3) & (u >= 0) & (u < Wc - 1) & (vv >= 0) & (vv < Hc - 1)
                g = torch.stack([(u + 0.5) / Wc * 2 - 1, (vv + 0.5) / Hc * 2 - 1], -1)[None]
                A = F.grid_sample(G, g, align_corners=False); MA = ok[None, None].float()
                if MA.mean() < 0.3:
                    row[f'{cname}_status'] = 'not_in_view'; continue
                An = local_norm(A, MA > 0); R = masked_ncc(An, MA, Bn); row[f'{cname}_front_feature'] = round(float(An[MA > 0].std()), 2)
                ctr = (m - n) // 2; v0 = float(R[ctr, ctr]); vb, ib = R.flatten().max(0); iy, ix = divmod(int(ib), R.shape[1])
                yy, xx = torch.meshgrid(torch.arange(R.shape[0], device=dev), torch.arange(R.shape[1], device=dev), indexing='ij')
                far = ((yy - iy) ** 2 + (xx - ix) ** 2).float().sqrt() * RES >= 0.2; v2 = float(R[far].max())
                off_f, off_l = -(iy - ctr) * RES, -(ix - ctr) * RES
                # the 1.5 m patch itself, pixel by pixel, at zero and at best shift
                a0 = (n - P) // 2
                def pncc(dy, dx):
                    Ap = An[..., a0:a0 + P, a0:a0 + P]; Mp = MA[..., a0:a0 + P, a0:a0 + P]; Bp = Bn[..., ctr + a0 + dy:ctr + a0 + dy + P, ctr + a0 + dx:ctr + a0 + dx + P]
                    return float(masked_ncc(Ap, Mp, Bp)[0, 0]) if Mp.sum() > 100 else float('nan')
                row.update({f'{cname}_ncc_zero': round(v0, 3), f'{cname}_ncc_best': round(float(vb), 3), f'{cname}_uniq': round(float(vb) / max(v2, 1e-3), 2),
                            f'{cname}_off_fwd_m': round(off_f, 3), f'{cname}_off_left_m': round(off_l, 3), f'{cname}_off_m': round(float(np.hypot(off_f, off_l)), 3),
                            f'{cname}_patch_ncc_zero': round(pncc(0, 0), 3), f'{cname}_patch_ncc_best': round(pncc(iy - ctr, ix - ctr), 3)})
                tiles[cname] = (A, MA, iy, ix)
            rows.append(row)
            # comparison image (DEPTH mount)
            if 'DEPTH' in tiles:
                A, MA, iy, ix = tiles['DEPTH']; to8 = lambda x: np.clip(x[0, 0].detach().cpu().numpy(), 0, 255).astype(np.uint8)
                fbev = cv2.cvtColor(to8(A * MA / 2), cv2.COLOR_GRAY2BGR)        # matching image (grey + 2 × yellowness) / 2
                Xs_ = (Xs - x0) / mres; Ys_ = (Ys - y0) / mres
                mcol = cv2.remap(MC, Xs_.cpu().numpy().astype(np.float32), Ys_.cpu().numpy().astype(np.float32), cv2.INTER_LINEAR)
                ctr = (m - n) // 2; z0 = mcol[ctr:ctr + n, ctr:ctr + n].copy(); zb = mcol[iy:iy + n, ix:ix + n].copy()
                for im_ in (fbev, z0, zb):
                    a0 = (n - P) // 2; cv2.rectangle(im_, (a0, a0), (a0 + P, a0 + P), (0, 255, 255), 1)
                # outline of the patch in the camera frame
                Rc, C = camera_pose(cals['DEPTH'], *pose); h = 0.75
                corners = np.array([[px + c * f - sn * l, py + sn * f + c * l, 0] for f, l in ((h, h), (h, -h), (-h, -h), (-h, h))])
                Xc = (corners - C) @ Rc; uv = (Xc[:, :2] / Xc[:, 2:3] * [K[0], K[1]] + [K[2], K[3]]).astype(np.int32)
                fr_img = img.copy(); cv2.polylines(fr_img, [uv], True, (0, 255, 255), 2)
                dp = cv2.imread(str(ROOT / 'datasets/20261010_jackal_s3_pair_drone' / DRONE[pid]['image'])) if pid in DRONE else np.zeros((128, 128, 3), np.uint8)
                S_ = 240; panel = [cv2.resize(fr_img, (320, S_))] + [cv2.resize(x, (S_, S_)) for x in (fbev, z0, zb, dp)]
                top = np.hstack(panel); bar = np.full((44, top.shape[1], 3), 255, np.uint8)
                txt = (f"{pid} {s['terrain']} Mz {s['Mz']:.2f}  frame {fr} at {v['distance_m']:.1f} m   "
                       f"NCC assumed {row['DEPTH_ncc_zero']:.2f} best {row['DEPTH_ncc_best']:.2f} (unique {row['DEPTH_uniq']:.2f}) shift fwd {row['DEPTH_off_fwd_m']:+.2f} left {row['DEPTH_off_left_m']:+.2f} m")
                cv2.putText(bar, txt, (6, 18), 0, 0.5, (0, 0, 0), 1)
                cv2.putText(bar, 'camera frame | front ground view 3 m | drone map at assumed spot | drone map at best match | drone patch used', (6, 38), 0, 0.5, (90, 90, 90), 1)
                cv2.imwrite(str(IMG / f'{pid}.jpg'), np.vstack([top, bar]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        del MG, MV; torch.cuda.empty_cache()
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(OUT / 'pairs.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    ok = [r for r in rows if r.get('status') == 'ok']; summ = dict(pairs=len(rows), compared=len(ok)); L = ['# Front vs drone, pixel by pixel (REAL s3)', '']
    for cn in ('EST', 'DEPTH'):
        rr = [r for r in ok if f'{cn}_ncc_best' in r]
        fs = np.array([min(r['drone_feature'], r[f'{cn}_front_feature']) for r in rr]); thr = np.percentile(fs, 75)
        rr_all = rr; rr = [r for r, f in zip(rr, fs) if f >= thr]          # pairs with visible structure in BOTH images
        cl = [r for r in rr if r[f'{cn}_ncc_best'] >= 0.3 and r[f'{cn}_uniq'] >= 1.2]
        off = np.array([r[f'{cn}_off_m'] for r in cl]) if cl else np.array([np.nan])
        d = dict(n=len(rr), clear=len(cl), off_median_m=float(np.median(off)), off_p75_m=float(np.percentile(off, 75)), off_p90_m=float(np.percentile(off, 90)),
                 fwd_median_m=float(np.median([r[f'{cn}_off_fwd_m'] for r in cl])) if cl else None, left_median_m=float(np.median([r[f'{cn}_off_left_m'] for r in cl])) if cl else None,
                 ncc_zero_median=float(np.median([r[f'{cn}_ncc_zero'] for r in rr])), ncc_best_median=float(np.median([r[f'{cn}_ncc_best'] for r in rr])),
                 patch_ncc_zero_median=float(np.nanmedian([r[f'{cn}_patch_ncc_zero'] for r in rr])), patch_ncc_best_median=float(np.nanmedian([r[f'{cn}_patch_ncc_best'] for r in rr])),
                 by_terrain={t: dict(n=sum(r['terrain'] == t for r in rr), clear=sum(r['terrain'] == t for r in cl),
                                     off_median_m=float(np.median([r[f'{cn}_off_m'] for r in cl if r['terrain'] == t])) if any(r['terrain'] == t for r in cl) else None)
                             for t in sorted({r['terrain'] for r in rr})})
        summ[cn] = d
        d['featured_threshold'] = float(thr); d['all_pairs'] = len(rr_all)
        L += [f'## mount {cn}', '', f"all pairs {len(rr_all)}; featured (top 25 % structure in both images) {d['n']}, clear matches {d['clear']}; shift of the clear matches: median {d['off_median_m']:.2f} m, "
              f"p75 {d['off_p75_m']:.2f}, p90 {d['off_p90_m']:.2f} (median forward {d['fwd_median_m']}, left {d['left_median_m']}).",
              f"NCC at the assumed spot (3 m view) median {d['ncc_zero_median']:.2f}, at the best shift {d['ncc_best_median']:.2f}. "
              f"The 1.5 m patch itself: {d['patch_ncc_zero_median']:.2f} at the assumed spot, {d['patch_ncc_best_median']:.2f} at the best shift.", '',
              '| surface | pairs | clear matches | median shift m |', '|---|---|---|---|']
        L += [f"| {t} | {v['n']} | {v['clear']} | {v['off_median_m'] if v['off_median_m'] is None else round(v['off_median_m'], 2)} |" for t, v in d['by_terrain'].items()]
        L.append('')
    (OUT / 'SUMMARY.md').write_text('\n'.join(L) + '\n'); json.dump(summ, open(OUT / 'summary.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
