#!/usr/bin/env python3
"""Decode recorded VLP-16 packets (velodyne_msgs/VelodyneScan in an MCAP bag) straight to point clouds, without the
ROS transform node and its full-size intermediate bag. REAL data, offline. CPU numpy: the job is I/O-bound (bag
reading); a GPU would not speed it up meaningfully.

Follows velodyne_pointcloud (ROS 2 Humble) rawdata.cc unpack_vlp16 with the VLP16db.yaml calibration, which for this
sensor has only per-laser vert_correction and vert_offset_correction:
  per block (12 per 1206-byte packet): flag 0xFFEE, azimuth (0.01 deg), 2 firings × 16 channels × (distance 2 mm, intensity)
  firing azimuth interpolated: az + Δaz · (dsr·2.304 µs + firing·55.296 µs) / 110.592 µs
  distance = raw · 0.002 m; xy = d·cos(v) − off·sin(v); x' = xy·sin(az); y' = xy·cos(az); z = d·sin(v) + off·cos(v)
  output (ROS sensor frame lidar3d_0_laser): x = y', y = −x', z = z
Points with distance < --min-range (0.9 m = the official node's default) or > --max-range are dropped.
Validated 2026-10-11 against the official velodyne_transform_node on 25 s of session-3 R2: identical scan stamps,
median nearest-point distance 0.09 mm, 98.8 % of points within 5 mm. Output in the session-1 format used by
build_trajectory_labels.py: OUT/lidar_index.csv (file, t_bag, t, n_points) + OUT/lidar_npz/<t>.npz (xyz, intensity).
Usage: decode_velodyne_scans.py BAG_DIR OUT_DIR [--rate 2] [--windows t0 t1 ...] [--calib VLP16db.yaml]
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
from pathlib import Path

import numpy as np
import rosbag2_py
import yaml
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

TOPIC = '/j100_0751/sensors/lidar3d_0/velodyne_packets'


def load_cal(path):
    L = sorted(yaml.safe_load(open(path))['lasers'], key=lambda l: l['laser_id'])
    return np.array([l['vert_correction'] for l in L]), np.array([l['vert_offset_correction'] for l in L])


def decode_packets(packets, vert, voff, rmin, rmax):
    """packets: (P, 1206) uint8 -> xyz (N, 3) float32, intensity (N,)."""
    P = packets.shape[0]
    blk = packets[:, :1200].reshape(P, 12, 100)
    ok_blk = (blk[:, :, 0] == 0xFF) & (blk[:, :, 1] == 0xEE)
    az = (blk[:, :, 2].astype(np.int32) | (blk[:, :, 3].astype(np.int32) << 8)).astype(np.float64)        # 0.01 deg
    nxt = np.concatenate([az[:, 1:], az[:, -1:]], axis=1); d_az = (nxt - az) % 36000
    d_az[:, -1] = d_az[:, -2]                                                                             # last block: previous diff
    raw = blk[:, :, 4:].reshape(P, 12, 2, 16, 3)                                                           # firing, channel, (lo, hi, int)
    dist = (raw[..., 0].astype(np.int32) | (raw[..., 1].astype(np.int32) << 8)) * 0.002
    inten = raw[..., 2].astype(np.float32)
    dsr = np.arange(16)[None, None, None, :]; fir = np.arange(2)[None, None, :, None]
    azc = (az[:, :, None, None] + d_az[:, :, None, None] * (dsr * 2.304 + fir * 55.296) / 110.592) % 36000
    a = np.radians(azc / 100.0)
    v = vert[None, None, None, :]; o = voff[None, None, None, :]
    xy = dist * np.cos(v) - o * np.sin(v)
    xp = xy * np.sin(a); yp = xy * np.cos(a); z = dist * np.sin(v) + o * np.cos(v)
    keep = ok_blk[:, :, None, None] & (dist >= rmin) & (dist <= rmax)
    xyz = np.stack([yp[keep], -xp[keep], z[keep]], axis=1).astype(np.float32)
    return xyz, inten[keep]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('bag'); ap.add_argument('out', type=Path); ap.add_argument('--rate', type=float, default=2.0)
    ap.add_argument('--windows', type=float, nargs='*', default=[]); ap.add_argument('--min-range', type=float, default=0.9)
    ap.add_argument('--max-range', type=float, default=100.0)
    ap.add_argument('--calib', default='/opt/ros/humble/share/velodyne_pointcloud/params/VLP16db.yaml')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / 'lidar_index.csv', a.out / 'lidar_npz'], overwrite=a.overwrite)
    vert, voff = load_cal(a.calib); wins = list(zip(a.windows[::2], a.windows[1::2]))
    (a.out / 'lidar_npz').mkdir(parents=True, exist_ok=True)
    r = rosbag2_py.SequentialReader()
    r.open(rosbag2_py.StorageOptions(uri=a.bag, storage_id='mcap'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
    r.set_filter(rosbag2_py.StorageFilter(topics=[TOPIC]))
    msg_t = get_message('velodyne_msgs/msg/VelodyneScan'); rows, last = [], -1e9
    while r.has_next():
        _, data, tb = r.read_next(); m = deserialize_message(data, msg_t)
        t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
        if t - last < 1.0 / a.rate or (wins and not any(w0 <= t <= w1 for w0, w1 in wins)):
            continue
        last = t
        pk = np.frombuffer(b''.join(bytes(p.data) for p in m.packets), np.uint8).reshape(-1, 1206)
        xyz, it = decode_packets(pk, vert, voff, a.min_range, a.max_range)
        name = f'{t:.6f}'
        np.savez_compressed(a.out / 'lidar_npz' / f'{name}.npz', xyz=xyz, intensity=it, frame_id='lidar3d_0_laser')
        rows.append(dict(file=name, t_bag=f'{tb * 1e-9:.9f}', t=f'{t:.9f}', n_points=len(xyz)))
    with open(a.out / 'lidar_index.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['file', 't_bag', 't', 'n_points']); w.writeheader(); w.writerows(rows)
    print(f'{len(rows)} clouds -> {a.out}')


if __name__ == '__main__':
    main()
