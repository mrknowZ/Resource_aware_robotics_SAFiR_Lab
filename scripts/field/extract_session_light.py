#!/usr/bin/env python3
"""Read-only light extract of a session bag: odom (10 Hz), cmd_vel, power, BMS, IMU tilt (10 Hz) -> CSV."""

if __package__:
    from .output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
else:
    try:
        from output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
    except ModuleNotFoundError:  # importlib file-based loading from repository tests
        from scripts.field.output_safety import guard_outputs, add_overwrite_argument, consume_overwrite_flag
import sys, math, csv, rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
overwrite = consume_overwrite_flag()
bag, out = sys.argv[1], sys.argv[2]; N = '/j100_0751'
guard_outputs([out], overwrite=overwrite)
want = {N+'/platform/odom': 'odom', N+'/joy_teleop/cmd_vel': 'cmd', N+'/platform/mcu/status/power': 'power',
        N+'/platform/bms/state': 'bms', N+'/sensors/imu_0/data': 'imu', N+'/sensors/gps_0/fix': 'gps'}
r = rosbag2_py.SequentialReader(); r.open(rosbag2_py.StorageOptions(uri=bag, storage_id='mcap'), rosbag2_py.ConverterOptions('cdr', 'cdr'))
types = {t.name: t.type for t in r.get_all_topics_and_types()}
r.set_filter(rosbag2_py.StorageFilter(topics=list(want)))
W = {k: csv.writer(open(f'{out}/{k}.csv', 'w', newline='')) for k in set(want.values())}
W['odom'].writerow(['t', 'x', 'y', 'yaw', 'vx', 'wz']); W['cmd'].writerow(['t_bag', 'vx', 'wz'])
W['power'].writerow(['t', 'V', 'I_total', 'I_drive']); W['bms'].writerow(['t', 'V', 'I', 'pct'])
W['imu'].writerow(['t', 'roll_deg', 'pitch_deg']); W['gps'].writerow(['t', 'status', 'lat', 'lon', 'cov_xx'])
last = {}
while r.has_next():
    topic, data, tb = r.read_next(); k = want[topic]; m = deserialize_message(data, get_message(types[topic]))
    if k == 'cmd': W[k].writerow([tb * 1e-9, m.linear.x, m.angular.z]); continue
    t = m.header.stamp.sec + m.header.stamp.nanosec * 1e-9
    if k in ('odom', 'imu') and t - last.get(k, 0) < 0.1: continue
    last[k] = t
    if k == 'odom':
        q = m.pose.pose.orientation; yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        W[k].writerow([t, m.pose.pose.position.x, m.pose.pose.position.y, yaw, m.twist.twist.linear.x, m.twist.twist.angular.z])
    elif k == 'imu':
        q = m.orientation
        W[k].writerow([t, math.degrees(math.atan2(2 * (q.w * q.x + q.y * q.z), 1 - 2 * (q.x * q.x + q.y * q.y))),
                       math.degrees(math.asin(max(-1, min(1, 2 * (q.w * q.y - q.z * q.x)))))])
    elif k == 'power': W[k].writerow([t, m.measured_voltages[0], m.measured_currents[0], m.measured_currents[2]])
    elif k == 'bms': W[k].writerow([t, m.voltage, m.current, m.percentage])
    elif k == 'gps': W[k].writerow([t, m.status.status, m.latitude, m.longitude, m.position_covariance[0]])
