"""Read-only SQLite rosbag inventory; never creates a ROS node or replays data."""
import argparse
import hashlib
import json
import math
import sqlite3
from pathlib import Path

import numpy as np


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def timing(stamps):
    a = np.asarray(stamps, dtype=np.int64)
    if len(a) < 2:
        return {'count': len(a), 'rate_hz': None}
    d = np.diff(a).astype(float) / 1e9
    positive = d[d > 0]
    median = float(np.median(positive)) if len(positive) else None
    return {'count': len(a), 'duration_s': float((a[-1] - a[0]) / 1e9),
            'rate_hz': 1 / median if median else None,
            'nonincreasing_intervals': int(np.sum(d <= 0)),
            'max_gap_s': float(d.max()),
            'gaps_over_1_5_median': int(np.sum(d > 1.5 * median)) if median else None,
            'note': 'Gap counts are indicators, not proof of publisher or network loss.'}


def inspect_bag(path, decode=True):
    p = Path(path).resolve()
    result = {'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha256(p)}
    with p.open('rb') as f:
        signature = f.read(16)
    if signature != b'SQLite format 3\x00':
        return dict(result, error='Not a SQLite bag (possibly an unfetched LFS pointer)')
    decoder = None
    if decode:
        try:
            from rclpy.serialization import deserialize_message
            from rosidl_runtime_py.utilities import get_message
            decoder = (deserialize_message, get_message)
        except ImportError as e:
            result['decode_unavailable'] = str(e)
    result['topics'] = []
    with sqlite3.connect(p.as_uri() + '?mode=ro', uri=True) as db:
        topics = db.execute('SELECT id,name,type FROM topics').fetchall()
        for tid, name, typ in topics:
            supported = typ in {'sensor_msgs/msg/Imu', 'sensor_msgs/msg/NavSatFix',
                                'sensor_msgs/msg/BatteryState', 'nav_msgs/msg/Odometry',
                                'sensor_msgs/msg/LaserScan', 'tf2_msgs/msg/TFMessage'}
            stamps, headers, offsets, frames, pairs = [], [], [], set(), set()
            positions, orientations, numeric = [], [], []
            accel, gyro = [], []
            tf_times = {}
            invalid_fix = invalid_numeric = errors = 0
            query = 'SELECT timestamp,data FROM messages WHERE topic_id=? ORDER BY id'
            for stamp, data in db.execute(query, (tid,)):
                stamps.append(stamp)
                if not decoder or not supported:
                    continue
                try:
                    msg = decoder[0](data, decoder[1](typ))
                    if hasattr(msg, 'header'):
                        h = msg.header
                        hs = h.stamp.sec * 10**9 + h.stamp.nanosec
                        headers.append(hs); offsets.append((stamp - hs) / 1e9)
                        frames.add(h.frame_id)
                    if typ == 'tf2_msgs/msg/TFMessage':
                        for t in msg.transforms:
                            key = (t.header.frame_id, t.child_frame_id)
                            pairs.add(key)
                            tf_times.setdefault(' -> '.join(key), []).append(
                                t.header.stamp.sec * 10**9 + t.header.stamp.nanosec)
                    elif typ == 'nav_msgs/msg/Odometry':
                        v = msg.pose.pose.position; q = msg.pose.pose.orientation
                        positions.append([v.x, v.y, v.z])
                        orientations.append([q.x, q.y, q.z, q.w])
                        pairs.add((msg.header.frame_id, msg.child_frame_id))
                    elif typ == 'sensor_msgs/msg/NavSatFix':
                        invalid_fix += int(msg.status.status < 0 or not all(math.isfinite(v) for v in [msg.latitude, msg.longitude]))
                    elif typ == 'sensor_msgs/msg/BatteryState':
                        numeric.append([msg.voltage, msg.current, msg.percentage])
                    elif typ == 'sensor_msgs/msg/Imu':
                        a, g = msg.linear_acceleration, msg.angular_velocity
                        accel.append([a.x, a.y, a.z]); gyro.append([g.x, g.y, g.z])
                        invalid_numeric += int(not all(math.isfinite(v) for v in accel[-1] + gyro[-1]))
                except Exception:
                    errors += 1
            t = {'name': name, 'type': typ, 'storage_timing': timing(stamps),
                 'decoded': bool(decoder and supported), 'decode_errors': errors}
            if headers:
                t.update(header_timing=timing(headers), frames=sorted(frames),
                         storage_minus_header_s={'min': min(offsets), 'max': max(offsets)})
            if pairs:
                t['frame_pairs'] = sorted(pairs)
            if tf_times:
                t['tf_timing_by_edge'] = {k: timing(v) for k, v in tf_times.items()}
            if positions:
                a = np.asarray(positions)
                t['max_translation_from_start_m'] = float(np.linalg.norm(a - a[0], axis=1).max()) if np.isfinite(a).all() else None
                q = np.asarray(orientations); norms = np.linalg.norm(q, axis=1)
                if np.isfinite(q).all() and np.all(norms > 0):
                    q /= norms[:, None]
                    t['max_rotation_from_start_rad'] = float((2 * np.arccos(np.clip(np.abs(q @ q[0]), 0, 1))).max())
                else:
                    t['max_rotation_from_start_rad'] = None
                t['stationarity_note'] = 'Odometry alone cannot prove physical immobilization.'
            if typ == 'sensor_msgs/msg/NavSatFix':
                t['invalid_fix_messages'] = invalid_fix if t['decoded'] else None
                t['rtk_accuracy'] = 'not established by topic presence'
            if accel:
                t['invalid_imu_messages'] = invalid_numeric
                for key, vals in [('acceleration_m_s2', accel), ('angular_velocity_rad_s', gyro)]:
                    a = np.asarray(vals)
                    t[key] = {'mean': a.mean(axis=0).tolist(), 'std': a.std(axis=0).tolist()} if np.isfinite(a).all() else {'error': 'nonfinite measurements'}
            if numeric:
                a = np.asarray(numeric)
                t['battery_finite_counts_voltage_current_percentage'] = np.isfinite(a).sum(axis=0).tolist()
                t['energy_validated'] = False
            result['topics'].append(t)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--metadata-only', action='store_true')
    args = p.parse_args()
    # User supplies a bounded data root, not a whole machine scan.
    files = sorted(args.root.rglob('*.db3'))
    report = {'schema_version': 1, 'root': str(args.root.resolve()),
              'bags': [inspect_bag(x, not args.metadata_only) for x in files],
              'field_baseline_present': any('j100_0751' in str(x) for x in files),
              'readiness': 'requires reviewed paired imagery/calibration; inventory is not a PASS'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as f:
        json.dump(report, f, indent=2, allow_nan=False)


if __name__ == '__main__':
    main()
