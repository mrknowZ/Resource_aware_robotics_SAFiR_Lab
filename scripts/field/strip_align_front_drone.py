#!/usr/bin/env python3
"""Front camera vs drone over STRIPS: is the front bird's-eye view where we think it is? REAL s3 data; GPU.

Single 1.5 m patches cannot be compared pixel by pixel (front view at 3 m is blurred and foreshortened; plain asphalt
and grass share no detail: compare_front_drone_pixels.py). Strips can: line ends, crossings and cracks make a 15 m strip
unique.
Per 15 m window of each s3 stretch (label patches, own odometry frame = the drone mosaic's frame, so no session
registration is involved):
  - every saved front frame from 7 s before the window start to the window end is projected onto the ground (camera
    model + odometry pose + IMU roll/pitch); only ground 2.0–3.5 m ahead and ±1.5 m sideways is used (best
    resolution); values are averaged into a 2.5 cm world grid on the GPU → front strip image;
  - the drone mosaic is sampled on the same grid with a 1 m margin;
  - matching image = grey + 2 × yellowness, high-pass 0.5 m; masked NCC over shifts of ±1 m;
  - shift converted to along-track / cross-track with the window heading; CLEAR if NCC ≥ 0.3 and uniqueness ≥ 1.15.
Runs for both camera mounts (ESTIMATED 0.50 m, DEPTH 0.452 m).
Writes results/20261011_front_drone_pixel_check/strips.{csv,md,json} and strip images
datasets/20261011_front_drone_pixel_check/strips/<window>.jpg (front strip | drone strip at the assumed place | at the best shift).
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
from compare_front_drone_pixels import REC, feat_src, local_norm, masked_ncc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/20261011_front_drone_pixel_check'; IMG = ROOT / 'datasets/20261011_front_drone_pixel_check/strips'
LAB = {'s3r1': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv',
       's3r2': ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv'}
RES = 0.025; WIN = 15.0; SEARCH = 1.0


def main():
    overwrite = consume_overwrite_flag()
    guard_outputs([OUT / 'strips.csv', OUT / 'strips.md', OUT / 'strips.json', IMG], overwrite=overwrite)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'; print('device', dev)
    OUT.mkdir(parents=True, exist_ok=True); IMG.mkdir(parents=True, exist_ok=True)
    cals = {k: load_calib(ROOT / f'config/field/camera/j100_0751_d435_mount_{f}.json')[0] for k, f in (('EST', 'ESTIMATED_20261010'), ('DEPTH', 'DEPTH_20261011'))}
    fw = torch.arange(2.0, 3.5, RES, device=dev); lw = torch.arange(-1.5, 1.5, RES, device=dev)
    FWg, LWg = torch.meshgrid(fw, lw, indexing='ij'); rows = []
    for rec, (base, mos_path) in REC.items():
        tab, med = base / 'tables', base / 'media'
        info = read_table(tab / 'sensors__camera_0__color__camera_info.csv.gz')
        K = (float(info['k.0'][0]), float(info['k.4'][0]), float(info['k.2'][0]), float(info['k.5'][0])); Wc, Hc = int(info['width'][0]), int(info['height'][0])
        od = read_table(tab / 'platform__odom.csv.gz'); im = read_table(tab / 'sensors__imu_0__data.csv.gz'); yaw_od = np.unwrap(od['yaw'])
        q = (im['qx'], im['qy'], im['qz'], im['qw'])
        roll = np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); pitch = np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1))
        ft = {int(r['frame']): float(r['t']) for r in csv.DictReader(gzip.open(med / 'd435_color_frames.csv.gz', 'rt'))}
        have = np.array(sorted(int(p.stem) for p in (med / 'color_jpg').glob('*.jpg'))); ht = np.array([ft[h] for h in have])
        mz = np.load(mos_path); x0, y0, mres = float(mz['x0']), float(mz['y0']), float(mz['res'])
        MG = torch.tensor(feat_src(mz['rgb']), device=dev, dtype=torch.float32)[None, None]; MV = torch.tensor(mz['valid'], device=dev, dtype=torch.float32)[None, None]
        Hm, Wm = mz['valid'].shape
        lab = list(csv.DictReader(open(LAB[rec]))); runs = {}
        for r in lab:
            runs.setdefault(r['run'], []).append(r)
        for run, rs in runs.items():
            rs.sort(key=lambda r: float(r['s0_m'])); s0 = np.array([float(r['s0_m']) for r in rs])
            for a in np.arange(s0[0], s0[-1] - WIN + 0.01, WIN):
                W = [r for r, s in zip(rs, s0) if a <= s < a + WIN]
                if len(W) < 20:
                    continue
                t0, t1 = float(W[0]['t_start']) - 7, float(W[-1]['t_end'])
                fr = np.flatnonzero((ht >= t0) & (ht <= t1))[::2]
                xs = np.array([float(r['x']) for r in W]); ys = np.array([float(r['y']) for r in W])
                hd = np.arctan2(ys[-1] - ys[0], xs[-1] - xs[0])
                lo = np.array([xs.min(), ys.min()]) - 2.5; hi = np.array([xs.max(), ys.max()]) + 2.5
                gw, gh = int((hi[0] - lo[0]) / RES), int((hi[1] - lo[1]) / RES)
                key = f'{rec}_{run}_{int(a):04d}'; res_w = dict(window=key, recording=rec, frames=len(fr), heading_deg=round(float(np.degrees(hd)), 1))
                Bg = None
                for cname, cal in cals.items():
                    acc = torch.zeros(gh * gw, device=dev); cnt = torch.zeros(gh * gw, device=dev)
                    for k in range(0, len(fr), 64):
                        idx = fr[k:k + 64]
                        imgs = [cv2.imread(str(med / 'color_jpg' / f'{have[i]:06d}.jpg')) for i in idx]
                        for i, img in zip(idx, imgs):
                            if img is None:
                                continue
                            t = ht[i]; x, y, yw = np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], yaw_od)
                            Rc, C = camera_pose(cal, x, y, yw, np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch))
                            c, s = np.cos(yw), np.sin(yw)
                            GX = x + c * FWg - s * LWg; GY = y + s * FWg + c * LWg
                            Gw = torch.stack([GX, GY, torch.zeros_like(GX)], -1) - torch.tensor(C, device=dev, dtype=torch.float32)
                            Xc = Gw @ torch.tensor(Rc, device=dev, dtype=torch.float32); z = Xc[..., 2]
                            u = Xc[..., 0] / z * K[0] + K[2]; v = Xc[..., 1] / z * K[1] + K[3]
                            ok = (z > 0.3) & (u >= 0) & (u < Wc - 1) & (v >= 0) & (v < Hc - 1)
                            G = torch.tensor(feat_src(img), device=dev)[None, None]
                            val = F.grid_sample(G, torch.stack([(u + 0.5) / Wc * 2 - 1, (v + 0.5) / Hc * 2 - 1], -1)[None], align_corners=False)[0, 0]
                            ci = ((GX - lo[0]) / RES).long(); ri = ((GY - lo[1]) / RES).long()
                            ok &= (ci >= 0) & (ci < gw) & (ri >= 0) & (ri < gh); lin = (ri * gw + ci)[ok]
                            acc.index_add_(0, lin, val[ok]); cnt.index_add_(0, lin, torch.ones_like(val[ok]))
                    Fimg = (acc / cnt.clamp(min=1)).view(1, 1, gh, gw); Fm = (cnt > 0).view(1, 1, gh, gw).float()
                    if Bg is None:            # drone mosaic on the same grid + margin
                        mg = int(SEARCH / RES); xx = lo[0] - SEARCH + (torch.arange(gw + 2 * mg, device=dev) + 0.5) * RES; yy = lo[1] - SEARCH + (torch.arange(gh + 2 * mg, device=dev) + 0.5) * RES
                        YY, XX = torch.meshgrid(yy, xx, indexing='ij')
                        g = torch.stack([((XX - x0) / mres + 0.5) / Wm * 2 - 1, ((YY - y0) / mres + 0.5) / Hm * 2 - 1], -1)[None]
                        Bg = F.grid_sample(MG, g, align_corners=False); Bv = F.grid_sample(MV, g, mode='nearest', align_corners=False)
                        Bn = local_norm(Bg, Bv > 0)
                    if Fm.mean() < 0.05 or Bv.mean() < 0.5:
                        res_w[f'{cname}_status'] = 'no_overlap'; continue
                    An = local_norm(Fimg, Fm > 0); R = masked_ncc(An, Fm, Bn); mg = int(SEARCH / RES)
                    vb, ib = R.flatten().max(0); iy, ix = divmod(int(ib), R.shape[1])
                    Y_, X_ = torch.meshgrid(torch.arange(R.shape[0], device=dev), torch.arange(R.shape[1], device=dev), indexing='ij')
                    far = ((Y_ - iy) ** 2 + (X_ - ix) ** 2).float().sqrt() * RES >= 0.25; v2 = float(R[far].max())
                    dx, dy = (ix - mg) * RES, (iy - mg) * RES        # front content found at +dx, +dy in the drone map (world axes)
                    along = dx * np.cos(hd) + dy * np.sin(hd); cross = -dx * np.sin(hd) + dy * np.cos(hd)
                    res_w.update({f'{cname}_ncc_zero': round(float(R[mg, mg]), 3), f'{cname}_ncc_best': round(float(vb), 3), f'{cname}_uniq': round(float(vb) / max(v2, 1e-3), 2),
                                  f'{cname}_along_m': round(float(along), 3), f'{cname}_cross_m': round(float(cross), 3), f'{cname}_edge': int(iy in (0, R.shape[0] - 1) or ix in (0, R.shape[1] - 1))})
                    if cname == 'DEPTH':
                        to8 = lambda x: np.clip(x[0, 0].cpu().numpy() / 2, 0, 255).astype(np.uint8)
                        fimg = to8(Fimg * Fm); b0 = to8(Bg[..., mg:mg + gh, mg:mg + gw]); bb = to8(Bg[..., iy:iy + gh, ix:ix + gw])
                        pan = np.hstack([cv2.flip(x, 0) for x in (fimg, b0, bb)])        # north up
                        sc = 600 / max(pan.shape); pan = cv2.resize(pan, None, fx=sc, fy=sc)
                        bar = np.full((22, pan.shape[1]), 255, np.uint8)
                        cv2.putText(bar, f"{key} NCC assumed {res_w['DEPTH_ncc_zero']:.2f} best {res_w['DEPTH_ncc_best']:.2f} uniq {res_w['DEPTH_uniq']:.2f} along {along:+.2f} cross {cross:+.2f} m", (4, 15), 0, 0.42, 0, 1)
                        cv2.imwrite(str(IMG / f'{key}.jpg'), np.vstack([pan, bar]))
                rows.append(res_w); print(json.dumps({k: v for k, v in res_w.items() if 'DEPTH' in k or k == 'window'}))
        del MG, MV; torch.cuda.empty_cache()
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(OUT / 'strips.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    L = ['# Front strips vs drone map (REAL s3, same odometry frame)', '']; summ = {}
    for cn in ('EST', 'DEPTH'):
        cl = [r for r in rows if r.get(f'{cn}_ncc_best', 0) >= 0.3 and r.get(f'{cn}_uniq', 0) >= 1.15 and not r.get(f'{cn}_edge', 1)]
        al = np.array([r[f'{cn}_along_m'] for r in cl]) if cl else np.array([np.nan]); cr = np.array([r[f'{cn}_cross_m'] for r in cl]) if cl else np.array([np.nan])
        summ[cn] = dict(windows=len(rows), clear=len(cl), along_median=float(np.median(al)), along_iqr=[float(x) for x in np.percentile(al, [25, 75])],
                        cross_median=float(np.median(cr)), cross_iqr=[float(x) for x in np.percentile(cr, [25, 75])])
        L.append(f"- mount {cn}: windows {len(rows)}, clear {len(cl)}; along-track shift median {summ[cn]['along_median']:+.2f} m "
                 f"(IQR {summ[cn]['along_iqr'][0]:+.2f} … {summ[cn]['along_iqr'][1]:+.2f}), cross-track {summ[cn]['cross_median']:+.2f} m "
                 f"(IQR {summ[cn]['cross_iqr'][0]:+.2f} … {summ[cn]['cross_iqr'][1]:+.2f}).")
    L += ['', 'Positive along = front content appears FURTHER ahead in the drone map than assumed; positive cross = to the robot\'s left.']
    (OUT / 'strips.md').write_text('\n'.join(L) + '\n'); json.dump(summ, open(OUT / 'strips.json', 'w'), indent=1); print('\n'.join(L))


if __name__ == '__main__':
    main()
