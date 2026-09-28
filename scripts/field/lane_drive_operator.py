#!/usr/bin/env python3
"""Operator-started straight lane pass for the Jackal (HUMAN MUST START AND SUPERVISE).

AGENTS.md: an AI session never starts this. The human operator runs it, types GO,
and keeps the e-stop in hand. Safety properties:
  * publishes geometry_msgs/Twist on <ns>/cmd_vel = twist_mux 'external', priority 1
    (lowest): any joystick input overrides it immediately;
  * twist_mux timeout 0.5 s: if this script dies or the link drops, the robot stops;
  * speed capped at 0.5 m/s; stops at target odometry distance, on stale odometry
    (>0.3 s), on time limit, on Ctrl+C (sends zeros before exiting).
Sequence: still (pre) -> straight pass (heading held from odometry yaw) -> still (post).

    python3 scripts/field/lane_drive_operator.py --distance 20 --speed 0.3 --direction forward --tag s1_asphalt_fwd_r1
"""
import argparse
import json
import math
import os
import sys
import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.qos import qos_profile_sensor_data

MAX_SPEED = 0.5


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ns', default='/j100_0751')
    ap.add_argument('--distance', type=float, default=20.0)
    ap.add_argument('--speed', type=float, default=0.3)
    ap.add_argument('--direction', choices=['forward', 'reverse'], default='forward')
    ap.add_argument('--pre', type=float, default=15.0, help='still seconds before moving')
    ap.add_argument('--post', type=float, default=10.0, help='still seconds after stopping')
    ap.add_argument('--tag', required=True, help='pass name, e.g. s1_asphalt_fwd_r1')
    ap.add_argument('--log-dir', default='experiments/20260926_jackal_outdoor_s1/passes')
    a = ap.parse_args()
    if not 0 < a.speed <= MAX_SPEED or not 0 < a.distance <= 30:
        sys.exit(f'refused: speed must be in (0,{MAX_SPEED}] m/s, distance in (0,30] m')

    print(f'\n  Pass {a.tag}: {a.direction} {a.distance} m at {a.speed} m/s')
    print('  Lane clear? E-stop in hand? Joystick in hand (any stick input overrides)?')
    if input('  Type GO to start: ').strip() != 'GO':
        sys.exit('not started')

    rclpy.init()
    node = rclpy.create_node('lane_drive_operator')
    pub = node.create_publisher(Twist, f'{a.ns}/cmd_vel', 10)
    st = {'odom': None, 't': 0.0}

    def on_odom(m):
        st['odom'] = m
        st['t'] = time.monotonic()
    node.create_subscription(Odometry, f'{a.ns}/platform/odom/filtered', on_odom, qos_profile_sensor_data)

    log = {'tag': a.tag, 'args': vars(a), 'events': []}

    def ev(name, **kw):
        e = {'utc': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime()) + f'.{int(time.time()*1000)%1000:03d}Z',
             'event': name, **kw}
        log['events'].append(e)
        print('  ', e['utc'], name, kw if kw else '', flush=True)

    def spin(dt):
        end = time.monotonic() + dt
        while time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.02)

    def stop(n=10):
        for _ in range(n):
            pub.publish(Twist())
            spin(0.05)

    status = 'aborted'
    try:
        spin(2.0)
        if st['odom'] is None:
            raise RuntimeError('no odometry received')
        ev('still_pre_start')
        spin(a.pre)
        o = st['odom'].pose.pose
        x0, y0, yaw0 = o.position.x, o.position.y, yaw_of(o.orientation)
        sign = 1.0 if a.direction == 'forward' else -1.0
        limit = a.distance / a.speed * 1.6 + 5.0
        ev('move_start', x0=x0, y0=y0, yaw0=yaw0)
        t_start = time.monotonic()
        dist = 0.0
        while True:
            spin(0.02)
            now = time.monotonic()
            if now - st['t'] > 0.3:
                raise RuntimeError('odometry stale > 0.3 s')
            if now - t_start > limit:
                raise RuntimeError(f'time limit {limit:.0f} s')
            o = st['odom'].pose.pose
            dist = math.hypot(o.position.x - x0, o.position.y - y0)
            remaining = a.distance - dist
            if remaining <= 0.05:
                break
            ramp_up = min(1.0, (now - t_start) / 1.0)
            ramp_dn = min(1.0, max(0.15, remaining / 0.6))
            cmd = Twist()
            cmd.linear.x = sign * a.speed * min(ramp_up, ramp_dn)
            cmd.angular.z = max(-0.3, min(0.3, -1.5 * wrap(yaw_of(o.orientation) - yaw0)))
            pub.publish(cmd)
        stop()
        ev('move_stop', odom_distance_m=round(dist, 3), duration_s=round(time.monotonic() - t_start, 2))
        spin(a.post)
        ev('still_post_end')
        status = 'completed'
    except KeyboardInterrupt:
        stop()
        ev('operator_ctrl_c')
    except Exception as e:  # stop first, report after
        stop()
        ev('abort', reason=str(e))
    finally:
        stop()
        log['status'] = status
        os.makedirs(a.log_dir, exist_ok=True)
        path = os.path.join(a.log_dir, time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + f'_{a.tag}.json')
        with open(path, 'w') as f:
            json.dump(log, f, indent=2)
        print(f'  {status}. Log: {path}')
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
