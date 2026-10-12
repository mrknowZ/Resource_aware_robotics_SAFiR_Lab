#!/usr/bin/env python3
"""Extract D435 depth frames (compressedDepth, 16UC1 PNG) from a session MCAP bag, every --every-th message.
REAL data; read-only on the bag. Writes <out>/depth_png16/<t>.png (uint16 mm) and <out>/depth_index.csv
(file, t_bag, t) — the same layout as the session-1 media folder.
compressedDepth = 12-byte ConfigHeader (format enum + 2 floats) + PNG (image_transport compressed_depth_image_transport).
Run with ROS sourced:  source /opt/ros/humble/setup.bash; python3 extract_depth_frames.py --bag DIR --out DIR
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

import cv2
import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

TOPIC = '/j100_0751/sensors/camera_0/depth/image_rect_raw/compressedDepth'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--bag', required=True); ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--every', type=int, default=15)
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out / 'depth_index.csv', a.out / 'depth_png16'], overwrite=a.overwrite); (a.out / 'depth_png16').mkdir(parents=True, exist_ok=True)
    r = rosbag2_py.SequentialReader()
    r.open(rosbag2_py.StorageOptions(uri=a.bag, storage_id='mcap'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
    r.set_filter(rosbag2_py.StorageFilter(topics=[TOPIC]))
    typ = {t.name: t.type for t in r.get_all_topics_and_types()}[TOPIC]; M = get_message(typ)
    k = n = 0; rows = []
    while r.has_next():
        _, data, tb = r.read_next(); k += 1
        if (k - 1) % a.every:
            continue
        m = deserialize_message(data, M); raw = bytes(m.data)
        img = cv2.imdecode(np.frombuffer(raw[12:], np.uint8), cv2.IMREAD_UNCHANGED)
        if img is None or img.dtype != np.uint16:
            continue
        t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9; name = f'{t:.6f}'
        cv2.imwrite(str(a.out / 'depth_png16' / f'{name}.png'), img); rows.append((name, f'{tb * 1e-9:.9f}', f'{t:.9f}')); n += 1
    with open(a.out / 'depth_index.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['file', 't_bag', 't']); w.writerows(rows)
    print(f'{n} depth frames (of {k}) -> {a.out}')


if __name__ == '__main__':
    main()
