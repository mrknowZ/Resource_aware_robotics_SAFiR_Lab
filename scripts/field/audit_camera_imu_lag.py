#!/usr/bin/env python3
"""Data audit, part B: is the D435 colour frame stamp in time with the robot? REAL data; read-only. GPU.

While the robot turns, the whole image shifts sideways by (yaw change) × fx pixels, for any scene depth. The
horizontal shift between saved frames (phase correlation of the upper 60 % of the image, 160 px wide, on the GPU)
divided by the time between their header stamps is an image yaw rate at the pair's mid time. It is cross-correlated
with the IMU gyro z and the odometry wz (lags −500…+500 ms, 2 ms steps).
  lag > 0: the true event happened LATER than the camera stamp says... precisely: the lag L maximising
  corr(image_rate(t), gyro(t + L)); L > 0 means the camera stamps are EARLY relative to the IMU.
Also reported: the fitted gain (pixels per radian at 160 px) against the camera_info focal length (fx × 160 / width),
a check of the intrinsics and of the shift measurement; and the odometry-vs-IMU lag.
Writes results/20261011_data_audit/camera_imu_lag.{json,md} and a plot.
Usage: audit_camera_imu_lag.py [--recs s1 s2 s3r1 s3r2]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torchvision
from torchvision.io import decode_jpeg

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_stream_timing import REC, OUT, cols  # noqa: E402
from build_outdoor_patch_labels import read_table  # noqa: E402

W = 160


def shifts(paths, dev):
    """Horizontal shift (px at W wide) between consecutive images, phase correlation with sub-pixel peak."""
    out = []; prev = None; win = None
    for k in range(0, len(paths), 256):
        data = [torchvision.io.read_file(str(p)) for p in paths[k:k + 256]]
        imgs = decode_jpeg(data, device=dev, mode=torchvision.io.ImageReadMode.GRAY)
        x = torch.stack([i.float() for i in imgs])[:, :, : int(imgs[0].shape[1] * 0.6)]
        h = int(x.shape[2] * W / x.shape[3]); x = torch.nn.functional.interpolate(x, size=(h, W), mode='area')[:, 0]
        if win is None:
            win = torch.outer(torch.hann_window(h, device=dev), torch.hann_window(W, device=dev))
        x = (x - x.mean((1, 2), keepdim=True)) * win
        Fx = torch.fft.rfft2(x)
        if prev is not None:
            Fx = torch.cat([prev[None], Fx])
        R = Fx[1:] * Fx[:-1].conj(); R = R / (R.abs() + 1e-9)
        c = torch.fft.irfft2(R, s=(h, W)).sum(1)          # collapse vertical: horizontal shift only
        c = torch.fft.fftshift(c, dim=1); i = c.argmax(1).clamp(1, W - 2)
        a, b, d = c.gather(1, (i - 1)[:, None])[:, 0], c.gather(1, i[:, None])[:, 0], c.gather(1, (i + 1)[:, None])[:, 0]
        sub = 0.5 * (a - d) / (a - 2 * b + d + 1e-12)
        out.append((i - W // 2).float() + sub); prev = Fx[-1]
    return torch.cat(out).cpu().numpy()


def xcorr(t, sig, tr, ref, lags):
    ok = np.isfinite(sig); r = []
    for L in lags:
        y = np.interp(t[ok] + L, tr, ref); r.append(np.corrcoef(sig[ok], y)[0, 1])
    r = np.array(r); k = int(np.argmax(r))
    if 0 < k < len(r) - 1:                                   # parabolic refinement
        a, b, c = r[k - 1:k + 2]; off = 0.5 * (a - c) / (a - 2 * b + c); Lb = lags[k] + off * (lags[1] - lags[0])
    else:
        Lb = lags[k]
    return float(Lb), float(r[k]), r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--recs', nargs='+', default=list(REC))
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([OUT / 'camera_imu_lag.png', OUT / 'camera_imu_lag.json', OUT / 'camera_imu_lag.md'], overwrite=a.overwrite); dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    print('device', dev); lags = np.arange(-0.5, 0.5001, 0.002); res = {}
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, len(a.recs), figsize=(4 * len(a.recs), 3.2), squeeze=False)
    for n, rec in enumerate(a.recs):
        tab, med, _ = REC[rec]
        fr, t = cols(med / 'd435_color_frames.csv.gz', ['frame', 't']); tmap = dict(zip(fr.astype(int), t))
        jp = sorted(int(p.stem) for p in (med / 'color_jpg').glob('*.jpg')); jp = [j for j in jp if j in tmap]
        ts = np.array([tmap[j] for j in jp]); dx = shifts([med / 'color_jpg' / f'{j:06d}.jpg' for j in jp], dev)
        dt = np.diff(ts); tm = ts[:-1] + dt / 2; rate = dx / dt
        rate[(dt > 0.25) | (dt <= 0)] = np.nan                  # only close pairs
        info = read_table(tab / 'sensors__camera_0__color__camera_info.csv.gz')
        fx = float(info['k.0'][0]) * W / float(info['width'][0])
        imu = read_table(tab / 'sensors__imu_0__data.csv.gz'); od = read_table(tab / 'platform__odom.csv.gz')
        # restrict to motion (robot turning or driving), where the signal exists
        gz_m = np.interp(tm, imu['t'], imu['gz']); keep = np.isfinite(rate) & (np.abs(np.interp(tm, od['t'], od['vx'])) + np.abs(gz_m) > 0.05)
        r_img = np.where(keep, rate, np.nan)
        Li, ci, ri = xcorr(tm, r_img, imu['t'], imu['gz'], lags)
        Lo, co, ro = xcorr(tm, r_img, od['t'], od['wz'], lags)
        Loi, coi, _ = xcorr(od['t'][::5], od['wz'][::5], imu['t'], imu['gz'], lags)
        g = np.interp(tm[keep] + Li, imu['t'], imu['gz']); gain = float(np.polyfit(g, rate[keep], 1)[0])
        turning = np.abs(g) > 0.2
        res[rec] = dict(n_pairs=int(keep.sum()), median_pair_dt_ms=round(float(np.median(dt)) * 1e3, 1),
                        lag_camera_vs_imu_ms=round(Li * 1e3, 1), corr_imu=round(ci, 3),
                        lag_camera_vs_odom_ms=round(Lo * 1e3, 1), corr_odom=round(co, 3),
                        lag_odom_vs_imu_ms=round(Loi * 1e3, 1), corr_odom_imu=round(coi, 3),
                        gain_px_per_rad=round(gain, 1), expected_fx_px=round(fx, 1), gain_over_fx=round(abs(gain) / fx, 3),
                        n_turning_pairs=int(turning.sum()))
        print(rec, json.dumps(res[rec]))
        A = ax[0, n]; A.plot(lags * 1e3, ri, label='vs IMU gz'); A.plot(lags * 1e3, ro, label='vs odom wz')
        A.axvline(Li * 1e3, color='k', lw=0.6); A.set_title(f'{rec}: lag {Li * 1e3:.0f} ms'); A.set_xlabel('lag (ms)'); A.legend(fontsize=7)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(OUT / 'camera_imu_lag.png', dpi=110)
    json.dump(res, open(OUT / 'camera_imu_lag.json', 'w'), indent=1)
    L = ['# Camera ↔ IMU / odometry time offset (part B) — REAL data', '',
         'Image yaw rate (sideways phase-correlation shift / stamp difference) cross-correlated with the gyro. '
         'Lag > 0: camera stamps are early relative to the IMU (the image event matches the gyro L ms later). '
         'gain/fx ≈ 1 confirms the shift measures rotation with the camera_info focal length.', '',
         '| recording | pairs | pair dt ms | camera vs IMU lag ms (r) | camera vs odom lag ms (r) | odom vs IMU lag ms (r) | gain / fx |', '|---|---|---|---|---|---|---|']
    for rec, v in res.items():
        L.append(f"| {rec} | {v['n_pairs']} | {v['median_pair_dt_ms']} | {v['lag_camera_vs_imu_ms']} ({v['corr_imu']}) | {v['lag_camera_vs_odom_ms']} ({v['corr_odom']}) | "
                 f"{v['lag_odom_vs_imu_ms']} ({v['corr_odom_imu']}) | {v['gain_over_fx']} |")
    (OUT / 'camera_imu_lag.md').write_text('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
