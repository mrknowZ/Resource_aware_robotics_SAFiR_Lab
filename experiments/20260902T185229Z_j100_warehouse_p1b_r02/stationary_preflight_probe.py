#!/usr/bin/env python3
"""Passive six-second P1-B preflight observer; it creates no publishers."""

import argparse
import json
import math
import time

import rclpy
from action_msgs.msg import GoalStatus, GoalStatusArray
from geometry_msgs.msg import Twist, TwistStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import LaserScan


ODOM_TOPICS = (
    '/j100_0000/platform/odom',
    '/j100_0000/platform/odom/filtered',
)
TWIST_TOPICS = (
    '/j100_0000/cmd_vel_nav',
    '/j100_0000/cmd_vel',
    '/j100_0000/platform/cmd_vel_unstamped',
    '/j100_0000/platform/cmd_vel',
)
STAMPED_TWIST_TOPIC = '/j100_0000/platform_velocity_controller/cmd_vel_out'


def yaw_of(orientation):
    siny = 2.0 * (
        orientation.w * orientation.z + orientation.x * orientation.y
    )
    cosy = 1.0 - 2.0 * (
        orientation.y * orientation.y + orientation.z * orientation.z
    )
    return math.atan2(siny, cosy)


def angular_distance(first, second):
    return abs(math.atan2(math.sin(second - first), math.cos(second - first)))


class Probe(Node):
    def __init__(self):
        super().__init__('p1b_stationary_preflight_probe')
        qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=100,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.clock_count = 0
        self.scan_count = 0
        self.active_goal_seen = False
        self.odom = {
            topic: {
                'count': 0,
                'first_pose': None,
                'last_pose': None,
                'max_abs_linear_mps': 0.0,
                'max_abs_angular_radps': 0.0,
            }
            for topic in ODOM_TOPICS
        }
        self.commands = {
            topic: {
                'count': 0,
                'nonzero_count': 0,
                'max_abs_linear_mps': 0.0,
                'max_abs_angular_radps': 0.0,
                'last_linear_mps': None,
                'last_angular_radps': None,
            }
            for topic in (*TWIST_TOPICS, STAMPED_TWIST_TOPIC)
        }
        self._owned_subscriptions = []
        self._owned_subscriptions.append(
            self.create_subscription(Clock, '/clock', self._clock_callback, qos)
        )
        self._owned_subscriptions.append(
            self.create_subscription(
                LaserScan,
                '/j100_0000/sensors/lidar3d_0/scan',
                self._scan_callback,
                qos,
            )
        )
        self._owned_subscriptions.append(
            self.create_subscription(
                GoalStatusArray,
                '/j100_0000/navigate_to_pose/_action/status',
                self._status_callback,
                qos,
            )
        )
        for topic in ODOM_TOPICS:
            self._owned_subscriptions.append(
                self.create_subscription(
                    Odometry,
                    topic,
                    lambda message, name=topic: self._odom(name, message),
                    qos,
                )
            )
        for topic in TWIST_TOPICS:
            self._owned_subscriptions.append(
                self.create_subscription(
                    Twist,
                    topic,
                    lambda message, name=topic: self._twist(name, message),
                    qos,
                )
            )
        self._owned_subscriptions.append(
            self.create_subscription(
                TwistStamped,
                STAMPED_TWIST_TOPIC,
                lambda message: self._twist(STAMPED_TWIST_TOPIC, message.twist),
                qos,
            )
        )

    def _clock_callback(self, _message):
        self.clock_count += 1

    def _scan_callback(self, _message):
        self.scan_count += 1

    def _status_callback(self, message):
        active = {
            GoalStatus.STATUS_ACCEPTED,
            GoalStatus.STATUS_EXECUTING,
            GoalStatus.STATUS_CANCELING,
        }
        self.active_goal_seen |= any(entry.status in active for entry in message.status_list)

    def _odom(self, topic, message):
        record = self.odom[topic]
        pose = (
            float(message.pose.pose.position.x),
            float(message.pose.pose.position.y),
            yaw_of(message.pose.pose.orientation),
        )
        if record['first_pose'] is None:
            record['first_pose'] = pose
        record['last_pose'] = pose
        record['count'] += 1
        linear = math.hypot(
            message.twist.twist.linear.x,
            message.twist.twist.linear.y,
        )
        record['max_abs_linear_mps'] = max(record['max_abs_linear_mps'], linear)
        record['max_abs_angular_radps'] = max(
            record['max_abs_angular_radps'],
            abs(message.twist.twist.angular.z),
        )

    def _twist(self, topic, message):
        record = self.commands[topic]
        linear = math.hypot(message.linear.x, message.linear.y)
        angular = abs(message.angular.z)
        record['count'] += 1
        record['max_abs_linear_mps'] = max(record['max_abs_linear_mps'], linear)
        record['max_abs_angular_radps'] = max(record['max_abs_angular_radps'], angular)
        record['last_linear_mps'] = linear
        record['last_angular_radps'] = angular
        if linear > 0.001 or angular > 0.001:
            record['nonzero_count'] += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--duration-sec', type=float, default=6.0)
    args = parser.parse_args()

    rclpy.init()
    node = Probe()
    started = time.monotonic()
    while time.monotonic() - started < args.duration_sec:
        rclpy.spin_once(node, timeout_sec=0.05)

    passed = node.clock_count > 0 and node.scan_count > 0 and not node.active_goal_seen
    for record in node.odom.values():
        if record['count'] == 0:
            passed = False
            continue
        first = record['first_pose']
        last = record['last_pose']
        record['displacement_m'] = math.hypot(last[0] - first[0], last[1] - first[1])
        record['yaw_change_rad'] = angular_distance(first[2], last[2])
        passed &= record['displacement_m'] <= 0.01
        passed &= record['yaw_change_rad'] <= math.radians(1.0)
        passed &= record['max_abs_linear_mps'] <= 0.01
        passed &= record['max_abs_angular_radps'] <= 0.02
    for record in node.commands.values():
        passed &= record['nonzero_count'] == 0
    passed &= node.commands[STAMPED_TWIST_TOPIC]['count'] > 0

    result = {
        'pass': bool(passed),
        'duration_wall_sec': time.monotonic() - started,
        'clock_count': node.clock_count,
        'scan_count': node.scan_count,
        'active_navigation_goal_seen': node.active_goal_seen,
        'odometry': node.odom,
        'commands': node.commands,
        'publisher_absence_is_verified_separately': True,
    }
    with open(args.output, 'w', encoding='utf-8') as output:
        json.dump(result, output, indent=2, sort_keys=True)
        output.write('\n')
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    node.destroy_node()
    rclpy.shutdown()
    raise SystemExit(0 if passed else 2)


if __name__ == '__main__':
    main()
