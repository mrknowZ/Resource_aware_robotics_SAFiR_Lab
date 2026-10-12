#!/usr/bin/env python3
"""PointCloud2 bag (from convert_velodyne_packets.sh) -> lidar_index.csv + lidar_npz/<t>.npz (xyz, intensity),
the session-1 clean_v1 format. Keeps at most RATE clouds per second, optionally only inside windows [t0, t1].
Usage: extract_points_npz.py <points_bag> <out_dir> [rate_hz] [t0 t1 ...]"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import sys
from pathlib import Path

import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

overwrite = consume_overwrite_flag()
bag, out = sys.argv[1], Path(sys.argv[2]); rate = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
guard_outputs([out / 'lidar_npz', out / 'lidar_index.csv'], overwrite=overwrite)
w = [float(x) for x in sys.argv[4:]]; wins = list(zip(w[::2], w[1::2]))
(out / 'lidar_npz').mkdir(parents=True, exist_ok=True)
r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=bag, storage_id='mcap'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
types = {t.name: t.type for t in r.get_all_topics_and_types()}
rows, last = [], -1e9
while r.has_next():
    topic, data, tb = r.read_next()
    m = deserialize_message(data, get_message(types[topic]))
    t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
    if t - last < 1.0 / rate or (wins and not any(a <= t <= b for a, b in wins)):
        continue
    last = t
    f = {fl.name: fl.offset for fl in m.fields}                       # FLOAT32 fields x, y, z, intensity
    dt = np.dtype({'names': ['x', 'y', 'z', 'i'], 'formats': ['<f4'] * 4,
                   'offsets': [f['x'], f['y'], f['z'], f['intensity']], 'itemsize': m.point_step})
    a = np.frombuffer(bytes(m.data), dtype=dt, count=m.width * m.height)
    p = np.stack([a['x'], a['y'], a['z'], a['i']], axis=1).astype(np.float32)
    p = p[np.isfinite(p[:, :3]).all(axis=1)]
    name = f'{t:.6f}'
    np.savez_compressed(out / 'lidar_npz' / f'{name}.npz', xyz=p[:, :3], intensity=p[:, 3], frame_id=m.header.frame_id)
    rows.append(dict(file=name, t_bag=f'{tb * 1e-9:.9f}', t=f'{t:.9f}', n_points=len(p)))
with open(out / 'lidar_index.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['file', 't_bag', 't', 'n_points']); wr.writeheader(); wr.writerows(rows)
print(f'{len(rows)} clouds -> {out}')
