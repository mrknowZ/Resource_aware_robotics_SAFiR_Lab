#!/usr/bin/env python3
"""One dataset folder for the SAFiR Jackal field data: robot readings, front camera, drone. REAL data, offline.

Disk is nearly full, so every existing file is HARD-LINKED (same file, no copy, no extra space); nothing is moved or
deleted. New files: per-frame index CSVs and the drone frames (1 per second, 1920 px JPEG, decoded on the CPU: OpenCV
here has no GPU video decoder).

datasets/20261012_SAFIR_dataset/
  robot/<rec>/tables/*.csv.gz        every extracted ROS topic (IMU, odometry, power, BMS, motors, GPS, cmd_vel, ...)
  robot/<rec>/labels_patch_1p5m.csv   per 1.5 m patch: Mz, Mω, battery energy (Mp), motor energy, time, speed, ...
  front/<rec>/color_jpg/*.jpg         D435 colour frames (as extracted, 640 x 480)
  front/<rec>/frames.csv              frame, t (robot clock), robot x, y, yaw (odometry), roll, pitch (IMU), speed
  drone/<video>/frames/*.jpg          DJI frames, 1 per s, 1920 px
  drone/<video>/frames.csv            frame, t (robot clock), lat, lon, alt, gimbal pitch, robot seen (px), check flag,
                                      robot x, y (odometry at that time)
Usage: build_safir_dataset.py [--skip-drone]
"""
import csv
import gzip
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_outdoor_patch_labels import read_table  # noqa: E402

OUT = ROOT / 'datasets/20261012_SAFIR_dataset'; F = ROOT / 'datasets/field'
REC = {'s1': (F / '20260926_jackal_outdoor_s1/clean_v1/tables', F / '20260926_jackal_outdoor_s1/clean_v1/media',
              ROOT / 'results/20261011_independent_sites/labels/s1_patch_1p5m.csv'),
       's2': (F / '20261004_jackal_outdoor_s2/20261004T215917Z_j100_0751_s2_grass_gravel_clean_v1/tables', F / '20261004_jackal_outdoor_s2/media',
              ROOT / 'results/20261011_independent_sites/labels/s2_patch_1p5m.csv'),
       's3r1': (F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/tables', F / '20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/media',
                ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r1_patch_1p5m.csv'),
       's3r2': (F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/tables', F / '20261007_jackal_outdoor_s3/20261007T220054Z_j100_0751_s3_clean_v1/media',
                ROOT / 'results/20261008_jackal_s3_drone_patches/labels_smooth05/s3r2_patch_1p5m.csv')}
E = ROOT / 'experiments/20261007_jackal_outdoor_s3/drone'; V = ROOT / 'results/20261009_s3_verification'
DRONE = {'0016_s3r1': (E / 'DJI_20261007172955_0016_D.MP4', E / 'drone_telemetry.csv', E / 'robot_track_0016_step1.npz', E / 'clock_alignment.json', V / 'track_check_0016_all.csv', 's3r1'),
         '0022_s3r2': (E / 'DJI_20261007180743_0022_D.MP4', E / 'drone_telemetry_0022.csv', E / 'robot_track_0022_step1.npz', E / 'clock_alignment_0022_20261007T220054Z.json', V / 'track_check_0022_all.csv', 's3r2')}


def link_tree(src, dst):
    dst.mkdir(parents=True, exist_ok=True); n = 0
    for p in sorted(src.iterdir()):
        if p.is_file() and not (dst / p.name).exists():
            os.link(p, dst / p.name); n += 1
    return n


def main():
    OUT.mkdir(parents=True, exist_ok=True); summary = {}
    for rec, (tab, media, lab) in REC.items():
        r = OUT / 'robot' / rec; nt = link_tree(tab, r / 'tables')
        if not (r / 'labels_patch_1p5m.csv').exists():
            os.link(lab, r / 'labels_patch_1p5m.csv')
        f = OUT / 'front' / rec; nf = link_tree(media / 'color_jpg', f / 'color_jpg')
        od = read_table(tab / 'platform__odom.csv.gz'); im = read_table(tab / 'sensors__imu_0__data.csv.gz')
        q = (im['qx'], im['qy'], im['qz'], im['qw']) if 'qx' in im else tuple(im['orientation.' + c] for c in 'xyzw')
        roll = np.degrees(np.arctan2(2 * (q[3] * q[0] + q[1] * q[2]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)))
        pitch = np.degrees(np.arcsin(np.clip(2 * (q[3] * q[1] - q[2] * q[0]), -1, 1)))
        have = {int(p.stem) for p in (f / 'color_jpg').glob('*.jpg')}
        rows = [r_ for r_ in csv.DictReader(gzip.open(media / 'd435_color_frames.csv.gz', 'rt')) if int(r_['frame']) in have]
        t = np.array([float(r_['t']) for r_ in rows]); yaw = np.unwrap(od['yaw'])
        with open(f / 'frames.csv', 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['frame', 'image', 't_robot', 'x_m', 'y_m', 'yaw_rad', 'roll_deg', 'pitch_deg', 'speed_mps'])
            for r_, tt, x, y, yw, rl, pt, v in zip(rows, t, np.interp(t, od['t'], od['x']), np.interp(t, od['t'], od['y']), np.interp(t, od['t'], yaw),
                                                    np.interp(t, im['t'], roll), np.interp(t, im['t'], pitch), np.interp(t, od['t'], od['vx'])):
                w.writerow([r_['frame'], f"color_jpg/{int(r_['frame']):06d}.jpg", f'{tt:.3f}', f'{x:.3f}', f'{y:.3f}', f'{yw:.4f}', f'{rl:.2f}', f'{pt:.2f}', f'{v:.3f}'])
        summary[rec] = dict(tables=len(list((r / 'tables').glob('*'))), front_frames=len(rows))
        print(rec, summary[rec], flush=True)
    if '--skip-drone' not in sys.argv:
        for name, (video, telp, trkp, clk, chkp, rec) in DRONE.items():
            d = OUT / 'drone' / name; (d / 'frames').mkdir(parents=True, exist_ok=True)
            tel = np.genfromtxt(telp, delimiter=',', names=True); off = json.load(open(clk))['offset_s']; trk = np.load(trkp)
            chk = {int(r_['frame']): int(r_['flag']) for r_ in csv.DictReader(open(chkp))}
            found = dict(zip(trk['frame'].astype(int), zip(trk['found'].astype(bool), trk['cx'], trk['cy'])))
            od = read_table(REC[rec][0] / 'platform__odom.csv.gz'); sx = 1920 / float(trk['width'])
            cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS); n_all = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); step = int(round(fps))
            gp = tel['gimbal_pitch_deg'] if 'gimbal_pitch_deg' in tel.dtype.names else np.full(len(tel), np.nan)
            with open(d / 'frames.csv', 'w', newline='') as fh:
                w = csv.writer(fh); w.writerow(['frame', 'image', 't_robot', 'lat', 'lon', 'alt_m', 'gimbal_pitch_deg', 'robot_seen', 'robot_px_x', 'robot_px_y', 'check_flag', 'robot_x_m', 'robot_y_m'])
                i = 0; kept = 0
                while True:
                    if not cap.grab():
                        break
                    if i % step == 0 and i < len(tel):
                        _, img = cap.retrieve(); img = cv2.resize(img, (1920, int(round(img.shape[0] * 1920 / img.shape[1]))), interpolation=cv2.INTER_AREA)
                        name_ = f'{i:06d}.jpg'; cv2.imwrite(str(d / 'frames' / name_), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
                        tt = float(tel['t_drone_s'][i] + off); fd = found.get(i, (False, np.nan, np.nan))
                        w.writerow([i, f'frames/{name_}', f'{tt:.3f}', tel['lat'][i], tel['lon'][i], tel['alt_m'][i], gp[i], int(fd[0]),
                                    f'{fd[1] * sx:.1f}' if fd[0] else '', f'{fd[2] * sx:.1f}' if fd[0] else '', chk.get(i, ''),
                                    f'{np.interp(tt, od["t"], od["x"]):.3f}', f'{np.interp(tt, od["t"], od["y"]):.3f}']); kept += 1
                    i += 1
            summary[name] = dict(video_frames=n_all, fps=round(fps, 2), saved_frames=kept); print(name, summary[name], flush=True)
    json.dump(summary, open(OUT / 'summary.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
