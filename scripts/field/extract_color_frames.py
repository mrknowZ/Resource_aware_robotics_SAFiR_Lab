#!/usr/bin/env python3
"""Index the D435 compressed colour frames of a session bag (frame, t_bag, t) and save the JPEGs that fall inside the
given windows (bytes as recorded, no re-encoding). Output matches session-1 clean_v1/media/d435_color_frames.csv.gz.
Usage: extract_color_frames.py <bag_dir> <out_dir> [t0 t1 ...]"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import csv
import gzip
import sys
from pathlib import Path

import rosbag2_py
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import CompressedImage

TOPIC = '/j100_0751/sensors/camera_0/color/image_raw/compressed'
overwrite = consume_overwrite_flag()
bag, out = sys.argv[1], Path(sys.argv[2])
guard_outputs([out / 'color_jpg', out / 'd435_color_frames.csv.gz'], overwrite=overwrite)
w = [float(x) for x in sys.argv[3:]]; wins = list(zip(w[::2], w[1::2]))
(out / 'color_jpg').mkdir(parents=True, exist_ok=True)
r = rosbag2_py.SequentialReader()
r.open(rosbag2_py.StorageOptions(uri=bag, storage_id='mcap'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
r.set_filter(rosbag2_py.StorageFilter(topics=[TOPIC]))
rows, k, saved, fmt = [], 0, 0, None
while r.has_next():
    _, data, tb = r.read_next()
    m = deserialize_message(data, CompressedImage)
    t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
    fmt = fmt or m.format
    rows.append((k, f'{tb * 1e-9:.9f}', f'{t:.9f}'))
    if any(a <= t <= b for a, b in wins):
        (out / 'color_jpg' / f'{k:06d}.jpg').write_bytes(bytes(m.data)); saved += 1
    k += 1
with gzip.open(out / 'd435_color_frames.csv.gz', 'wt', newline='') as f:
    wr = csv.writer(f); wr.writerow(['frame', 't_bag', 't']); wr.writerows(rows)
print(f'{len(rows)} frames indexed, {saved} saved, format {fmt!r} -> {out}')
