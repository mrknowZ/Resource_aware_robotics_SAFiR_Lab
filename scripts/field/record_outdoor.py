#!/usr/bin/env python3
"""Passive ROS 2 field capture: discover, sample, record and audit. Never commands motion.

Uses the field laptop's sourced ROS environment. No driver/parameter/service changes.
Reports acquisition checks only; never asserts calibration or research acceptance.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import sqlite3
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / 'config/field/j100_0751_recording.json'


def utc():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    with Path(path).open('x') as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write('\n')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def load_config(path, namespace=None):
    cfg = json.loads(Path(path).read_text())
    ns = namespace or cfg['namespace']
    if cfg['schema_version'] != 1 or not re.fullmatch(r'/[A-Za-z][A-Za-z0-9_]*', ns):
        raise ValueError('unsupported config schema or invalid namespace')
    cfg['namespace'] = ns
    if not cfg['topics'] or not any(s['required'] for s in cfg['topics'].values()):
        raise ValueError('at least one required stream must be configured')
    lo, hi = cfg['label_band_hz']
    if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi):
        raise ValueError('invalid label band')
    for spec in cfg['topics'].values():
        spec['candidates'] = [s.replace('{ns}', ns) for s in spec['candidates']]
        if not spec['candidates'] or any(not re.fullmatch(r'/[A-Za-z0-9_/]+', s) for s in spec['candidates']):
            raise ValueError('invalid topic candidate')
        if not math.isfinite(spec['min_hz']) or spec['min_hz'] < 0:
            raise ValueError('invalid minimum recording rate')
        if 'max_gap_s' in spec and (not math.isfinite(spec['max_gap_s']) or spec['max_gap_s'] <= 0):
            raise ValueError('invalid maximum recording gap')
    return cfg


def select_topics(cfg, discovered):
    """No broad fallback and no silent choice between two camera publishers."""
    selected, issues = {}, []
    for role, spec in cfg['topics'].items():
        matches = [p for p in spec['candidates'] if p in discovered]
        if len(matches) > 1:
            issues.append(f'{role}: ambiguous candidates {matches}; narrow the config')
        elif matches:
            topic = matches[0]
            if discovered[topic] != [spec['type']]:
                if spec['required']:
                    issues.append(f'{role}: {topic} type {discovered[topic]} != {spec["type"]}')
            else:
                selected[role] = dict(spec, topic=topic)
        elif spec['required']:
            issues.append(f'{role}: missing {spec["candidates"]}')
    topics = [s['topic'] for s in selected.values()]
    if len(topics) != len(set(topics)):
        issues.append('one topic assigned to multiple roles')
    return selected, issues


def finite(values):
    return all(math.isfinite(float(x)) for x in values)


class Samples:
    """Bounded payload handling: retain timestamps/statistics, never image/cloud buffers."""
    def __init__(self):
        self.count = self.invalid = self.decode_errors = self.invalid_fixes = 0
        self.stamps, self.arrivals = [], []
        self.frames, self.parents = set(), defaultdict(set)
        self.details = {}
        self.gyro_sum = [0., 0., 0.]
        self.gyro_count = 0
        self.offset_min = self.offset_max = None

    def add(self, msg, typ, received_s):
        self.count += 1
        self.arrivals.append(received_s)
        valid = True
        if hasattr(msg, 'header'):
            stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            self.stamps.append(stamp)
            self.frames.add(msg.header.frame_id)
            valid = stamp > 0
            if typ.rsplit('/', 1)[-1] in {'Imu', 'Odometry', 'Image', 'CameraInfo', 'PointCloud2', 'NavSatFix'}:
                valid &= bool(msg.header.frame_id)
            offset = received_s - stamp
            self.offset_min = offset if self.offset_min is None else min(self.offset_min, offset)
            self.offset_max = offset if self.offset_max is None else max(self.offset_max, offset)
        if typ.endswith('/Imu'):
            a, g = msg.linear_acceleration, msg.angular_velocity
            valid &= finite([a.x, a.y, a.z, g.x, g.y, g.z])
            valid &= msg.linear_acceleration_covariance[0] != -1 and msg.angular_velocity_covariance[0] != -1
            if valid:
                for i, x in enumerate([g.x, g.y, g.z]):
                    self.gyro_sum[i] += x
                self.gyro_count += 1
        elif typ.endswith('/Odometry'):
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            v, w = msg.twist.twist.linear, msg.twist.twist.angular
            valid &= finite([p.x, p.y, p.z, q.x, q.y, q.z, q.w, v.x, v.y, v.z, w.x, w.y, w.z])
            valid &= abs(q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w - 1) < .01
        elif typ.endswith('/Image'):
            valid &= msg.width > 0 and msg.height > 0 and msg.step > 0 and len(msg.data) == msg.height * msg.step
            self.details = {'width': msg.width, 'height': msg.height, 'encoding': msg.encoding,
                            'check': 'buffer structure only; inspect image content and depth validity separately'}
        elif typ.endswith('/CameraInfo'):
            valid &= msg.width > 0 and msg.height > 0 and finite(msg.k) and finite(msg.d) and msg.k[0] > 0 and msg.k[4] > 0
            self.details = {'width': msg.width, 'height': msg.height, 'k': list(msg.k) if finite(msg.k) else None,
                            'd': list(msg.d) if finite(msg.d) else None, 'distortion_model': msg.distortion_model}
        elif typ.endswith('/PointCloud2'):
            valid &= msg.width > 0 and msg.height > 0 and msg.point_step > 0
            valid &= msg.row_step >= msg.width * msg.point_step
            valid &= len(msg.data) == msg.row_step * msg.height
            valid &= {'x', 'y', 'z'} <= {f.name for f in msg.fields}
            self.details = {'width': msg.width, 'height': msg.height,
                            'check': 'buffer/fields only; geometric returns require visual review'}
        elif typ.endswith('/BatteryState'):
            valid &= math.isfinite(msg.voltage) and msg.voltage > 0
            self.details = {'voltage': msg.voltage if math.isfinite(msg.voltage) else None,
                            'current': msg.current if math.isfinite(msg.current) else None,
                            'energy_validated': False}
        elif typ.endswith('/NavSatFix'):
            good = msg.status.status >= 0 and finite([msg.latitude, msg.longitude, msg.altitude])
            self.invalid_fixes += not good
        elif typ.endswith('/TFMessage'):
            valid &= bool(msg.transforms)
            for tr in msg.transforms:
                self.parents[tr.child_frame_id].add(tr.header.frame_id)
                t, q = tr.transform.translation, tr.transform.rotation
                valid &= bool(tr.child_frame_id and tr.header.frame_id) and tr.child_frame_id != tr.header.frame_id
                valid &= finite([t.x, t.y, t.z, q.x, q.y, q.z, q.w])
                valid &= abs(q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w - 1) < .01
        self.invalid += not valid

    def report(self):
        stamps = self.stamps or self.arrivals
        intervals = [b-a for a, b in zip(stamps, stamps[1:])]
        positive = [x for x in intervals if x > 0]
        median = statistics.median(positive) if positive else None
        span = stamps[-1]-stamps[0] if len(stamps) > 1 else 0
        return {'count': self.count, 'invalid_messages': self.invalid, 'decode_errors': self.decode_errors,
                'clock': 'header' if self.stamps else 'receipt/storage',
                'median_hz': 1/median if median else None,
                'mean_hz': (len(stamps)-1)/span if span > 0 else None,
                'nonincreasing': sum(x <= 0 for x in intervals),
                'max_gap_s': max(intervals) if intervals else None,
                'receipt_first_s': self.arrivals[0] if self.arrivals else None,
                'receipt_last_s': self.arrivals[-1] if self.arrivals else None,
                'frames': sorted(self.frames), 'tf_parents': {k: sorted(v) for k, v in self.parents.items()},
                'invalid_gnss_fixes': self.invalid_fixes, 'details': self.details,
                'receipt_minus_header_s': [self.offset_min, self.offset_max],
                'mean_gyro_rad_s': [x/self.gyro_count for x in self.gyro_sum] if self.gyro_count else None}


def assess(cfg, selected, reports, issues=()):
    errors, warnings = list(issues), []
    parents = defaultdict(set)
    for role, spec in cfg['topics'].items():
        r = reports.get(role)
        if not r or role not in selected:
            (errors if spec['required'] else warnings).append(f'{role}: not recorded/observed')
            continue
        target = errors if spec['required'] else warnings
        if r['count'] < (2 if spec['min_hz'] else 1):
            target.append(f'{role}: insufficient messages ({r["count"]})')
        if r['invalid_messages'] or r['decode_errors']:
            target.append(f'{role}: invalid payloads or decode errors')
        if spec['min_hz']:
            if r['mean_hz'] is None or r['mean_hz'] < spec['min_hz']:
                target.append(f'{role}: rate below {spec["min_hz"]} Hz')
            if r['nonincreasing']:
                target.append(f'{role}: nonincreasing timestamps')
            if r['max_gap_s'] is not None and r['max_gap_s'] > spec.get('max_gap_s', float('inf')):
                target.append(f'{role}: recording gap exceeds {spec["max_gap_s"]} s')
        for child, ps in r['tf_parents'].items():
            parents[child].update(ps)
        if r['invalid_gnss_fixes']:
            warnings.append(f'{role}: {r["invalid_gnss_fixes"]} invalid GNSS fixes; localization not established')
    for child, ps in parents.items():
        if len(ps) > 1:
            errors.append(f'TF conflict: {child} has parents {sorted(ps)}')
    # Catch a sensor that stopped early or started very late despite a good internal rate.
    dynamic = [(role, r) for role, r in reports.items()
               if cfg['topics'][role]['required'] and cfg['topics'][role]['min_hz'] and r['count'] >= 2]
    if dynamic:
        start = min(r['receipt_first_s'] for _, r in dynamic)
        end = max(r['receipt_last_s'] for _, r in dynamic)
        for role, r in dynamic:
            tolerance = max(2., cfg['topics'][role].get('max_gap_s', 1))
            if r['receipt_first_s']-start > tolerance or end-r['receipt_last_s'] > tolerance:
                errors.append(f'{role}: does not cover the common recording interval')
    for image, info in [('rgb', 'rgb_info'), ('depth', 'depth_info')]:
        if image in reports and info in reports:
            a, b = reports[image], reports[info]
            if a['count'] and b['count'] and (a['frames'] != b['frames'] or any(
                    a['details'].get(k) != b['details'].get(k) for k in ['width', 'height'])):
                errors.append(f'{image}: image and CameraInfo geometry/frame mismatch')
    imu_hz = reports.get('imu', {}).get('median_hz')
    band_supported = imu_hz is not None and cfg['label_band_hz'][1] < imu_hz/2
    if not band_supported:
        warnings.append(f'IMU timing does not support {cfg["label_band_hz"]} Hz; do not generate that Mz label')
    return {'schema_version': 1, 'created_utc': utc(),
            'status': 'capture_checks_passed' if not errors else 'blocked',
            'errors': errors, 'warnings': warnings, 'streams': reports,
            'imu_nyquist_check_only': band_supported,
            'research_ready': False,
            'remaining_checks': ['human safety/site/flight checks', 'IMU model/filtering/bias and label band',
                                 'independent common-frame pose and calibrated transforms',
                                 'UAV exposure clock mapping, original video and per-frame geometry',
                                 'image/cloud content and complete paired label-window validation']}


def live_probe(cfg, seconds):
    import rclpy
    from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
    from rosidl_runtime_py.utilities import get_message
    rclpy.init(args=[])
    node = rclpy.create_node('jackal_field_preflight', enable_rosout=False,
                             start_parameter_services=False)
    try:
        # Allow DDS discovery without calling the ROS daemon or changing its environment.
        deadline = time.monotonic()+3
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=.1)
        discovered = dict(node.get_topic_names_and_types())
        selected, issues = select_topics(cfg, discovered)
        stats = {role: Samples() for role in selected}
        subscriptions = []
        for role, spec in selected.items():
            static = spec.get('transient_local', False)
            qos = QoSProfile(depth=20, reliability=ReliabilityPolicy.RELIABLE if static else ReliabilityPolicy.BEST_EFFORT,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL if static else DurabilityPolicy.VOLATILE)
            def callback(msg, role=role, typ=spec['type']):
                stats[role].add(msg, typ, time.time())
            subscriptions.append(node.create_subscription(get_message(spec['type']), spec['topic'], callback, qos))
        deadline = time.monotonic()+seconds
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=.1)
        report = assess(cfg, selected, {role: s.report() for role, s in stats.items()}, issues)
        report['discovered_topics'] = discovered
        report['observation_seconds'] = seconds
        return selected, report
    finally:
        node.destroy_node()
        rclpy.shutdown()


def audit_bag(bag, cfg, selected):
    """Read-only SQLite decoding, including all split files. No replay, no ROS node."""
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message
    import yaml
    files = sorted(Path(bag).glob('*.db3'), key=lambda p: int(p.stem.rsplit('_', 1)[-1]))
    stats = {role: Samples() for role in selected}
    mapping = {s['topic']: (role, s['type'], get_message(s['type'])) for role, s in selected.items()}
    issues, hashes, inventory = [], {}, defaultdict(int)
    if not files:
        issues.append('no SQLite bag files found')
    for path in files:
        hashes[path.name] = digest(path)
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True) as db:
            if db.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                issues.append(f'{path.name}: SQLite integrity check failed')
            topics = dict((tid, (name, typ)) for tid, name, typ in db.execute('SELECT id,name,type FROM topics'))
            for tid, stamp, payload in db.execute('SELECT topic_id,timestamp,data FROM messages ORDER BY timestamp,id'):
                name, actual_type = topics[tid]
                inventory[name] += 1
                if name not in mapping:
                    continue
                role, typ, cls = mapping[name]
                try:
                    if typ != actual_type:
                        raise ValueError('recorded topic type differs from selection')
                    stats[role].add(deserialize_message(payload, cls), typ, stamp/1e9)
                except Exception:
                    stats[role].decode_errors += 1
    report = assess(cfg, selected, {r: s.report() for r, s in stats.items()}, issues)
    report['bag_sha256'] = hashes
    report['all_recorded_topic_counts'] = dict(inventory)
    metadata = Path(bag)/'metadata.yaml'
    if metadata.exists():
        report['metadata_sha256'] = digest(metadata)
        try:
            meta = yaml.safe_load(metadata.read_text())['rosbag2_bagfile_information']
            if meta['message_count'] != sum(inventory.values()):
                report['errors'].append('bag metadata count differs from SQLite messages')
            if set(meta['relative_file_paths']) != {p.name for p in files}:
                report['errors'].append('bag metadata file list differs from SQLite files')
        except (KeyError, TypeError, yaml.YAMLError):
            report['errors'].append('invalid/incomplete bag metadata')
    else:
        report['errors'].append('missing metadata.yaml: bag did not close cleanly')
        report['status'] = 'blocked'
    if report['errors']:
        report['status'] = 'blocked'
    return report


def recorder_command(bag, qos, selected):
    return ['ros2', 'bag', 'record', '--storage', 'sqlite3', '--max-cache-size', '104857600',
            '--max-bag-size', '2147483648', '--qos-profile-overrides-path', str(qos),
            '-o', str(bag), *[s['topic'] for s in selected.values()]]


def record_process(command, log, duration, base, reserve_gib):
    """Only signal the recorder's own process group; preserve partial bags on failure."""
    def terminate_requested(signum, frame):
        raise KeyboardInterrupt
    previous_term = signal.signal(signal.SIGTERM, terminate_requested)
    try:
        return _record_process(command, log, duration, base, reserve_gib)
    finally:
        signal.signal(signal.SIGTERM, previous_term)


def _record_process(command, log, duration, base, reserve_gib):
    reason = 'recorder_exited'
    with Path(log).open('x') as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        started = time.monotonic()
        try:
            while proc.poll() is None:
                if duration and time.monotonic()-started >= duration:
                    reason = 'duration_reached'
                    break
                if shutil.disk_usage(base).free < reserve_gib * 1024**3:
                    reason = 'disk_reserve_reached'
                    break
                time.sleep(.25)
        except KeyboardInterrupt:
            reason = 'operator_interrupt'
        finally:
            # Repeated Ctrl+C must not interrupt bag finalization or orphan this child.
            handlers = {s: signal.signal(s, signal.SIG_IGN) for s in [signal.SIGINT, signal.SIGTERM]}
            def send(sig):
                try:
                    os.killpg(proc.pid, sig)
                except ProcessLookupError:
                    pass
            try:
                if proc.poll() is None:
                    send(signal.SIGINT)
                    try:
                        proc.wait(timeout=30)
                    except subprocess.TimeoutExpired:
                        reason = 'recorder_shutdown_timeout'
                        send(signal.SIGTERM)
                        try:
                            proc.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            send(signal.SIGKILL)
                            proc.wait()
            finally:
                for sig, handler in handlers.items():
                    signal.signal(sig, handler)
    return {'stop_reason': reason, 'returncode': proc.returncode,
            'recording_wall_s': time.monotonic()-started}


def source_provenance():
    def git(*args):
        return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True).strip()
    paths = [Path(__file__), ROOT/'scripts/record_jackal_outdoor.sh']
    try:
        commit, status = git('rev-parse', 'HEAD'), git('status', '--porcelain')
    except (OSError, subprocess.CalledProcessError):
        commit, status = None, 'git unavailable'
    return {'git_commit': commit, 'git_status': status,
            'source_sha256': {str(p.relative_to(ROOT)): digest(p) for p in paths},
            'ros_environment': {k: os.environ.get(k) for k in ['ROS_DISTRO', 'ROS_DOMAIN_ID', 'RMW_IMPLEMENTATION']}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['describe', 'preflight', 'record', 'audit'])
    parser.add_argument('--config', type=Path, default=DEFAULT_CONFIG)
    parser.add_argument('--namespace')
    parser.add_argument('--probe-seconds', type=float, default=10)
    parser.add_argument('--output', type=Path, help='new JSON report (preflight/audit)')
    parser.add_argument('--output-base', type=Path, default=ROOT/'rosbags')
    parser.add_argument('--scenario', default='field_trial')
    parser.add_argument('--duration', type=float, default=60, help='record seconds; 0 = until Ctrl+C')
    parser.add_argument('--min-free-gib', type=float, default=20)
    parser.add_argument('--reserve-gib', type=float, default=5)
    parser.add_argument('--session', type=Path, help='session directory for offline audit')
    args = parser.parse_args(argv)
    if args.mode in ['preflight', 'audit'] and (not args.output or args.output.exists()):
        parser.error('--output must be a new report path')
    if not all(math.isfinite(v) for v in [args.probe_seconds, args.duration, args.min_free_gib, args.reserve_gib]):
        parser.error('numeric options must be finite')
    if args.probe_seconds < 5 or args.duration < 0 or not 0 < args.reserve_gib < args.min_free_gib:
        parser.error('probe >=5 s, duration >=0, and 0 < reserve < min-free required')
    cfg = load_config(args.config, args.namespace)
    if args.mode == 'describe':
        print(json.dumps(cfg, indent=2))
        return 0
    if args.mode == 'audit':
        if not args.session:
            parser.error('--session required')
        cfg = json.loads((args.session/'config.json').read_text())
        selected = json.loads((args.session/'selection.json').read_text())
        report = audit_bag(args.session/'bag', cfg, selected)
        write_json(args.output, report)
    else:
        if os.environ.get('ROS_DISTRO') != 'humble':
            parser.error('source the existing ROS 2 Humble environment first; no environment changes made')
        if args.mode == 'record' and shutil.which('ros2') is None:
            parser.error('ros2 executable missing')
        if args.mode == 'record':
            if not re.fullmatch(r'[A-Za-z0-9_-]+', args.scenario):
                parser.error('scenario may contain only letters, digits, underscore and hyphen')
            args.output_base.mkdir(parents=True, exist_ok=True)
            if shutil.disk_usage(args.output_base).free < args.min_free_gib * 1024**3:
                parser.error('insufficient free space; size storage from a measured smoke recording')
        print('Passive preflight: sampling required streams; no motion commands.', flush=True)
        selected, report = live_probe(cfg, args.probe_seconds)
        if args.mode == 'preflight':
            write_json(args.output, dict(report, selection=selected, config=cfg))
        else:
            session = args.output_base/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'_'+args.scenario)
            session.mkdir(exist_ok=False)
            print(f'Session: {session}', flush=True)
            write_json(session/'config.json', cfg)
            write_json(session/'selection.json', selected)
            write_json(session/'preflight.json', report)
            write_json(session/'provenance.json', source_provenance())
            source_dir = session/'source_snapshot'
            source_dir.mkdir()
            shutil.copy2(__file__, source_dir/'record_outdoor.py')
            shutil.copy2(ROOT/'scripts/record_jackal_outdoor.sh', source_dir/'record_jackal_outdoor.sh')
            write_json(session/'field_notes.json', {'domain': 'real', 'robot': cfg['namespace'],
                       'equipment_user_reported': cfg.get('equipment'), 'site_id': None, 'operators': None,
                       'uav_files': [], 'clock_reference': None, 'calibration_reference': None,
                       'pose_reference': None, 'imu_model': None, 'safety_checks_human_verified': False,
                       'planner': 'human manual control; logger does not command motion',
                       'path_length_m': None, 'area_coverage_m2': None, 'energy_j': None,
                       'cpu_usage': None, 'gpu_usage': None, 'ram_usage': None, 'temperature': None,
                       'notes': 'Complete with measured evidence; null means unmeasured, never zero.'})
            if report['errors']:
                print('Recording blocked. Evidence saved; correct the listed causes.', flush=True)
            else:
                # JSON is a YAML subset accepted by rosbag2; static TF must be latched.
                qos = {s['topic']: {'history': 'keep_last', 'depth': 100,
                       'reliability': 'reliable' if s.get('transient_local') else 'best_effort',
                       'durability': 'transient_local' if s.get('transient_local') else 'volatile'}
                       for s in selected.values()}
                write_json(session/'qos.yaml', qos)
                command = recorder_command(session/'bag', session/'qos.yaml', selected)
                write_json(session/'command.json', command)
                print('Recording sensors only. Human operators retain control. Ctrl+C ends recording.', flush=True)
                outcome = record_process(command, session/'recorder.log', args.duration,
                                         args.output_base, args.reserve_gib)
                write_json(session/'recorder_exit.json', outcome)
                try:
                    report = audit_bag(session/'bag', cfg, selected)
                except Exception as exc:
                    report = {'status': 'blocked', 'errors': [f'bag audit failed: {exc}'], 'research_ready': False}
                if outcome['stop_reason'] not in ['duration_reached', 'operator_interrupt'] or outcome['returncode'] not in [0, -signal.SIGINT, 130]:
                    report['errors'].append(f'recorder did not end normally: {outcome}')
                    report['status'] = 'blocked'
                write_json(session/'postflight.json', report)
    print(json.dumps({k: report.get(k) for k in ['status', 'errors', 'warnings', 'research_ready']}, indent=2))
    return 2 if report['errors'] else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, ImportError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        raise SystemExit(2)
