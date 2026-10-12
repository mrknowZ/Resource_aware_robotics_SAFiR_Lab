#!/usr/bin/env python3
"""Extract a clean, analysis-ready dataset from a Jackal outdoor MCAP session (read-only on the bag).

Stage "tables": every low-rate/state topic -> csv.gz (UTC header + bag receive times),
NMEA reassembly -> GGA/RMC tables, automatic pass segmentation from odometry, stream QA.
Stage "media": D435 color -> H.264 MP4 + per-frame timestamps; depth PNG16 and LiDAR NPZ
subsampled inside detected passes.

    python3 extract_outdoor_session.py tables --bag <session>/bag --out <clean_dir>
    python3 extract_outdoor_session.py media  --bag <session>/bag --out <clean_dir> [--encoder h264_nvenc]
"""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import argparse
import gzip
import json
import math
import os
import subprocess
import sys
import time
from collections import defaultdict

import numpy as np
import pandas as pd
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.convert import message_to_ordereddict
from rosidl_runtime_py.utilities import get_message

NS = '/j100_0751'
SKIP_TABLE = {  # bulky sensor payloads handled by "media" or not useful as tables
    'sensor_msgs/msg/Image', 'sensor_msgs/msg/CompressedImage', 'sensor_msgs/msg/PointCloud2', 'velodyne_msgs/msg/VelodyneScan',
    'realsense2_camera_msgs/msg/Metadata', 'sensor_msgs/msg/LaserScan',
    'visualization_msgs/msg/InteractiveMarkerUpdate', 'rosbag2_interfaces/msg/WriteSplitEvent',
}
SKIP_TOPICS = {'/parameter_events', f'{NS}/diagnostics', '/diagnostics', f'{NS}/diagnostics_agg'}


def open_reader(bag, topics=None):
    r = rosbag2_py.SequentialReader()
    r.open(rosbag2_py.StorageOptions(uri=bag, storage_id='mcap'),
           rosbag2_py.ConverterOptions('cdr', 'cdr'))
    if topics:
        r.set_filter(rosbag2_py.StorageFilter(topics=list(topics)))
    types = {t.name: t.type for t in r.get_all_topics_and_types()}
    return r, types


def stamp(h):
    return h.stamp.sec + h.stamp.nanosec * 1e-9


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


def flatten(d, prefix='', out=None, max_list=16):
    out = {} if out is None else out
    for k, v in d.items():
        key = f'{prefix}{k}'
        if isinstance(v, dict):
            flatten(v, key + '.', out, max_list)
        elif isinstance(v, (list, tuple)) or (hasattr(v, 'tolist') and not isinstance(v, (str, bytes))):
            v = list(v)
            if len(v) > max_list:
                out[key + '.len'] = len(v)
                continue
            for i, x in enumerate(v):
                if isinstance(x, dict):
                    flatten(x, f'{key}.{i}.', out, max_list)
                else:
                    out[f'{key}.{i}'] = x
        else:
            out[key] = v
    return out


def short(topic):
    return topic.replace(NS + '/', '').replace('/', '__').strip('_')


# ---------------------------------------------------------------- NMEA
def nmea_ok(s):
    if not s.startswith('$') or '*' not in s:
        return False
    body, c = s[1:].split('*', 1)
    x = 0
    for ch in body:
        x ^= ord(ch)
    return c[:2].upper() == f'{x:02X}'


def dm(v, h):
    if not v:
        return float('nan')
    d = int(float(v) / 100)
    r = d + (float(v) - d * 100) / 60
    return -r if h in 'SW' else r


class Nmea:
    def __init__(self):
        self.buf, self.sent = '', []

    def feed(self, t, frag):
        self.buf += frag
        while True:
            i = self.buf.find('$')
            if i < 0:
                self.buf = ''
                return
            k = self.buf.find('*', i)
            if k < 0 or k + 3 > len(self.buf):
                self.buf = self.buf[i:]
                return
            j = self.buf.find('$', i + 1)
            s = self.buf[i:k + 3]
            if j != -1 and j < k:
                self.buf = self.buf[j:]
                continue
            self.buf = self.buf[k + 3:]
            self.sent.append((t, s, nmea_ok(s)))

    def tables(self):
        gga, rmc = [], []
        for t, s, ok in self.sent:
            if not ok:
                continue
            f = s.split('*')[0].split(',')
            try:
                if f[0][3:] == 'GGA' and f[2]:
                    gga.append(dict(t_bag=t, utc_hms=f[1], lat=dm(f[2], f[3]), lon=dm(f[4], f[5]),
                                    quality=int(f[6] or 0), sats=int(f[7] or 0),
                                    hdop=float(f[8] or 'nan'), alt_msl=float(f[9] or 'nan')))
                elif f[0][3:] == 'RMC' and f[3]:
                    rmc.append(dict(t_bag=t, utc_hms=f[1], status=f[2], lat=dm(f[3], f[4]),
                                    lon=dm(f[5], f[6]), speed_kn=float(f[7] or 'nan'),
                                    course_deg=float(f[8] or 'nan'), date=f[9]))
            except (ValueError, IndexError):
                pass
        raw = pd.DataFrame(self.sent, columns=['t_bag', 'sentence', 'checksum_ok'])
        return pd.DataFrame(gga), pd.DataFrame(rmc), raw


# ---------------------------------------------------------------- passes
def segment_passes(odom, v_on=0.15, v_off=0.05, min_s=8.0, merge_s=2.0):
    """Motion segments from filtered odometry speed; hysteresis + merge short stops."""
    t, v = odom['t'].to_numpy(), np.hypot(odom['vx'], odom['vy']).to_numpy()
    moving, segs, start = False, [], None
    for i in range(len(t)):
        if not moving and v[i] > v_on:
            moving, start = True, i
        elif moving and v[i] < v_off:
            moving = False
            segs.append([start, i])
    if moving:
        segs.append([start, len(t) - 1])
    merged = []
    for s in segs:
        if merged and t[s[0]] - t[merged[-1][1]] < merge_s:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    out = []
    x, y, yaw = odom['x'].to_numpy(), odom['y'].to_numpy(), odom['yaw'].to_numpy()
    for a, b in merged:
        dur = t[b] - t[a]
        if dur < min_s:
            continue
        seg = slice(a, b + 1)
        path = float(np.sum(np.hypot(np.diff(x[seg]), np.diff(y[seg]))))
        disp = float(math.hypot(x[b] - x[a], y[b] - y[a]))
        dyaw = np.unwrap(yaw[seg])
        out.append(dict(
            t_start=float(t[a]), t_end=float(t[b]), duration_s=round(dur, 2),
            utc_start=pd.to_datetime(t[a], unit='s', utc=True).isoformat(),
            utc_end=pd.to_datetime(t[b], unit='s', utc=True).isoformat(),
            path_m=round(path, 2), displacement_m=round(disp, 2), straightness=round(disp / path, 3) if path else None,
            mean_speed=round(path / dur, 3), median_speed=round(float(np.median(v[seg])), 3),
            heading_start_deg=round(math.degrees(yaw[a]), 1),
            heading_change_deg=round(math.degrees(dyaw[-1] - dyaw[0]), 1),
            x0=float(x[a]), y0=float(y[a]), x1=float(x[b]), y1=float(y[b])))
    return pd.DataFrame(out)


def qa(df, name, tcol='t'):
    if df is None or len(df) < 2:
        return dict(stream=name, count=0 if df is None else len(df))
    t = df[tcol].to_numpy()
    dt = np.diff(t)
    return dict(stream=name, count=int(len(t)), duration_s=round(float(t[-1] - t[0]), 2),
                mean_hz=round(float((len(t) - 1) / (t[-1] - t[0])), 3) if t[-1] > t[0] else None,
                median_dt_ms=round(float(np.median(dt) * 1e3), 3), max_gap_s=round(float(dt.max()), 3),
                nonincreasing=int(np.sum(dt <= 0)))


# ---------------------------------------------------------------- stage: tables
def stage_tables(a):
    os.makedirs(f'{a.out}/tables', exist_ok=True)
    r, types = open_reader(a.bag)
    want = [tp for tp, ty in types.items() if ty not in SKIP_TABLE and tp not in SKIP_TOPICS]
    r.set_filter(rosbag2_py.StorageFilter(topics=want))
    cls = {tp: get_message(types[tp]) for tp in want}
    rows = defaultdict(list)
    tf_rows, nmea, texts = [], Nmea(), {}
    n, t0 = 0, time.time()
    while r.has_next():
        tp, data, t_ns = r.read_next()
        tb = t_ns * 1e-9
        m = deserialize_message(data, cls[tp])
        ty = types[tp]
        n += 1
        if n % 200000 == 0:
            print(f'  {n} msgs, {time.time() - t0:.0f} s', flush=True)
        if ty == 'sensor_msgs/msg/Imu':
            rows[tp].append((tb, stamp(m.header), m.linear_acceleration.x, m.linear_acceleration.y,
                             m.linear_acceleration.z, m.angular_velocity.x, m.angular_velocity.y,
                             m.angular_velocity.z, m.orientation.x, m.orientation.y, m.orientation.z,
                             m.orientation.w))
        elif ty == 'nav_msgs/msg/Odometry':
            p, tw = m.pose.pose, m.twist.twist
            rows[tp].append((tb, stamp(m.header), p.position.x, p.position.y, p.position.z,
                             yaw_of(p.orientation), tw.linear.x, tw.linear.y, tw.angular.z))
        elif ty == 'tf2_msgs/msg/TFMessage':
            for tr in m.transforms:
                q, v = tr.transform.rotation, tr.transform.translation
                tf_rows.append((tb, stamp(tr.header), tp.endswith('static'), tr.header.frame_id,
                                tr.child_frame_id, v.x, v.y, v.z, q.x, q.y, q.z, q.w))
        elif ty == 'nmea_msgs/msg/Sentence':
            nmea.feed(tb, m.sentence)
        elif ty == 'std_msgs/msg/String':
            texts[tp] = m.data
        elif ty == 'rcl_interfaces/msg/Log':
            rows[tp].append(dict(t_bag=tb, t=m.stamp.sec + m.stamp.nanosec * 1e-9, level=m.level,
                                 name=m.name, msg=m.msg[:500]))
        else:
            d = flatten(message_to_ordereddict(m))
            d['t_bag'] = tb
            rows[tp].append(d)
    print(f'  read {n} msgs in {time.time() - t0:.0f} s', flush=True)

    imu_cols = ['t_bag', 't', 'ax', 'ay', 'az', 'gx', 'gy', 'gz', 'qx', 'qy', 'qz', 'qw']
    odom_cols = ['t_bag', 't', 'x', 'y', 'z', 'yaw', 'vx', 'vy', 'wz']
    frames, report = {}, []
    for tp, rs in rows.items():
        ty = types[tp]
        if ty == 'sensor_msgs/msg/Imu':
            df = pd.DataFrame(rs, columns=imu_cols)
        elif ty == 'nav_msgs/msg/Odometry':
            df = pd.DataFrame(rs, columns=odom_cols)
        else:
            df = pd.DataFrame(rs)
            hdr = [c for c in df.columns if c in ('header.stamp.sec',)]
            if hdr:
                df.insert(0, 't', df['header.stamp.sec'] + df['header.stamp.nanosec'] * 1e-9)
        frames[tp] = df
        df.to_csv(f'{a.out}/tables/{short(tp)}.csv.gz', index=False, float_format='%.16g')
        report.append(dict(qa(df, tp, 't' if 't' in df.columns else 't_bag'), type=ty,
                           file=f'tables/{short(tp)}.csv.gz'))
    tf = pd.DataFrame(tf_rows, columns=['t_bag', 't', 'static', 'parent', 'child', 'x', 'y', 'z',
                                        'qx', 'qy', 'qz', 'qw'])
    tf.to_csv(f'{a.out}/tables/tf.csv.gz', index=False, float_format='%.16g')
    parents = tf.groupby('child')['parent'].unique()
    tf_conflicts = {c: list(p) for c, p in parents.items() if len(p) > 1}
    gga, rmc, raw = nmea.tables()
    gga.to_csv(f'{a.out}/tables/gnss_gga_reassembled.csv.gz', index=False, float_format='%.16g')
    rmc.to_csv(f'{a.out}/tables/gnss_rmc_reassembled.csv.gz', index=False, float_format='%.16g')
    raw.to_csv(f'{a.out}/tables/gnss_nmea_sentences.csv.gz', index=False)
    report.append(dict(qa(gga, 'gnss GGA (reassembled)', 't_bag'), type='derived',
                       checksum_ok_fraction=round(float(raw['checksum_ok'].mean()), 4) if len(raw) else None))
    for tp, txt in texts.items():
        with open(f'{a.out}/tables/{short(tp)}.txt', 'w') as f:
            f.write(txt)

    odom = frames.get(f'{NS}/platform/odom/filtered')
    passes = segment_passes(odom) if odom is not None else pd.DataFrame()
    passes.to_csv(f'{a.out}/passes.csv', index=False)
    summary = dict(
        bag=os.path.abspath(a.bag), created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        messages_read=n, tf_parent_conflicts=tf_conflicts, n_passes=len(passes),
        streams=report)
    with open(f'{a.out}/qa_report.json', 'w') as f:
        json.dump(summary, f, indent=2, default=str)
    print(passes[['utc_start', 'duration_s', 'path_m', 'displacement_m', 'mean_speed',
                  'heading_change_deg']].to_string() if len(passes) else 'no passes')


# ---------------------------------------------------------------- stage: media
def stage_media(a):
    os.makedirs(f'{a.out}/media/depth_png16', exist_ok=True)
    os.makedirs(f'{a.out}/media/lidar_npz', exist_ok=True)
    passes = pd.read_csv(f'{a.out}/passes.csv')
    win = [(s - a.margin, e + a.margin) for s, e in zip(passes.t_start, passes.t_end)]
    in_pass = lambda t: any(s <= t <= e for s, e in win)
    color = f'{NS}/sensors/camera_0/color/image_raw'
    depth = f'{NS}/sensors/camera_0/depth/image_rect_raw'
    pts = f'{NS}/sensors/lidar3d_0/points'
    r, types = open_reader(a.bag, [color, depth, pts])
    cls = {k: get_message(types[k]) for k in (color, depth, pts)}
    enc = ['-c:v', a.encoder] + (['-preset', 'p5', '-cq', '23'] if 'nvenc' in a.encoder else ['-preset', 'veryfast', '-crf', '23'])
    ff, frames, last = None, [], {depth: -1e9, pts: -1e9}
    dep_rows, pts_rows, n = [], [], 0
    while r.has_next():
        tp, data, t_ns = r.read_next()
        tb = t_ns * 1e-9
        m = deserialize_message(data, cls[tp])
        if tp == color:
            if ff is None:
                ff = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo',
                                       '-pix_fmt', 'rgb24', '-s', f'{m.width}x{m.height}', '-r', '30', '-i', '-',
                                       *enc, '-pix_fmt', 'yuv420p', f'{a.out}/media/d435_color.mp4'],
                                      stdin=subprocess.PIPE)
            img = np.frombuffer(m.data, np.uint8).reshape(m.height, m.step)[:, :m.width * 3]
            if m.encoding.lower() == 'bgr8':
                img = img.reshape(m.height, m.width, 3)[:, :, ::-1]
            ff.stdin.write(np.ascontiguousarray(img).tobytes())
            frames.append((len(frames), tb, stamp(m.header)))
            n += 1
            if n % 9000 == 0:
                print(f'  color {n} frames', flush=True)
        elif tb - last[tp] >= 1.0 / a.sub_hz and in_pass(tb):
            last[tp] = tb
            name = f'{stamp(m.header):.6f}'
            if tp == depth:
                d = np.frombuffer(m.data, np.uint16).reshape(m.height, m.step // 2)[:, :m.width]
                import cv2
                cv2.imwrite(f'{a.out}/media/depth_png16/{name}.png', d)
                dep_rows.append((name, tb, stamp(m.header)))
            else:
                fields = {f.name: f.offset for f in m.fields}
                arr = np.frombuffer(m.data, np.uint8).reshape(-1, m.point_step)
                get = lambda k: arr[:, fields[k]:fields[k] + 4].copy().view(np.float32)[:, 0]
                xyz = np.stack([get('x'), get('y'), get('z')], 1)
                keep = np.isfinite(xyz).all(1)
                extra = {k: get(k)[keep] for k in ('intensity',) if k in fields}
                np.savez_compressed(f'{a.out}/media/lidar_npz/{name}.npz', xyz=xyz[keep].astype(np.float32),
                                    frame_id=m.header.frame_id, **extra)
                pts_rows.append((name, tb, stamp(m.header), int(keep.sum())))
    if ff:
        ff.stdin.close()
        ff.wait()
    pd.DataFrame(frames, columns=['frame', 't_bag', 't']).to_csv(f'{a.out}/media/d435_color_frames.csv.gz', index=False, float_format='%.9f')
    pd.DataFrame(dep_rows, columns=['file', 't_bag', 't']).to_csv(f'{a.out}/media/depth_index.csv', index=False, float_format='%.9f')
    pd.DataFrame(pts_rows, columns=['file', 't_bag', 't', 'n_points']).to_csv(f'{a.out}/media/lidar_index.csv', index=False, float_format='%.9f')
    print(f'color frames {len(frames)}, depth {len(dep_rows)}, lidar {len(pts_rows)}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=['tables', 'media'])
    ap.add_argument('--bag', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--encoder', default='h264_nvenc')
    ap.add_argument('--sub-hz', type=float, default=2.0, help='depth/LiDAR subsample rate inside passes')
    ap.add_argument('--margin', type=float, default=5.0, help='seconds added around each pass')
    add_overwrite_argument(ap); a = ap.parse_args(); guard_outputs([a.out], overwrite=a.overwrite)
    os.makedirs(a.out, exist_ok=True)
    {'tables': stage_tables, 'media': stage_media}[a.stage](a)


if __name__ == '__main__':
    main()
