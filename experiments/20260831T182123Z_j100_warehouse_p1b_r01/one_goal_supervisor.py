#!/usr/bin/env python3
"""Send exactly one simulation NavigateToPose goal under passive safeguards.

The only control interface created by this run-scoped helper is one Nav2
NavigateToPose ActionClient.  It creates no Twist publisher.  It independently
enforces the 60 s acceptance-timed deadline and cancels that same goal if a
passive motion-time health check fails.
"""

import argparse
import json
import math
import os
import signal
import sys
import time

import rclpy
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import Twist, TwistStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid, Odometry, Path
from rclpy.action import ActionClient
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
    qos_profile_sensor_data,
)
from rclpy.time import Time
from rclpy.utilities import remove_ros_args
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String
from tf2_ros import Buffer, TransformListener


MAP_QOS = QoSProfile(
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)
EVENT_QOS = QoSProfile(
    history=HistoryPolicy.KEEP_LAST,
    depth=10,
    reliability=ReliabilityPolicy.RELIABLE,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
)
COMMAND_TOPICS = (
    '/j100_0000/cmd_vel_nav',
    '/j100_0000/cmd_vel',
    '/j100_0000/platform/cmd_vel_unstamped',
    '/j100_0000/platform/cmd_vel',
)


def yaw_from_quaternion(quaternion):
    return math.atan2(
        2.0 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y),
        1.0 - 2.0 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z),
    )


class Supervisor(Node):
    def __init__(self, args):
        super().__init__('p1b_one_goal_supervisor')
        if not self.get_parameter('use_sim_time').value:
            raise RuntimeError('one-goal supervision requires use_sim_time:=true')
        self.args = args
        self.action_client = ActionClient(
            self,
            NavigateToPose,
            '/j100_0000/navigate_to_pose',
        )
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.last_received = {}
        self.watchdog_events = []
        self.watchdog_state = None
        self.abort_reason = None
        self.external_interrupt = False
        self.accepted_monotonic = None
        self.accepted_wall = None
        self.terminal_monotonic = None
        self.goal_handle = None
        self.cancel_future = None
        self.cancel_requested = False
        self.feedback_recoveries = 0
        self.feedback_count = 0
        self.maxima = {
            'cmd_vel_nav_linear_mps': 0.0,
            'cmd_vel_nav_angular_radps': 0.0,
            'cmd_vel_linear_mps': 0.0,
            'cmd_vel_angular_radps': 0.0,
            'platform_cmd_vel_unstamped_linear_mps': 0.0,
            'platform_cmd_vel_unstamped_angular_radps': 0.0,
            'platform_cmd_vel_linear_mps': 0.0,
            'platform_cmd_vel_angular_radps': 0.0,
            'controller_output_linear_mps': 0.0,
            'controller_output_angular_radps': 0.0,
            'filtered_odom_linear_mps': 0.0,
            'filtered_odom_angular_radps': 0.0,
        }
        self.filtered_odom_points = []
        self.plan_signatures = []
        self.start_known_cells = None
        self.final_known_cells = None
        self.map_resolution = None
        self.tf_failures = 0
        self.health_failures = []
        self.post_goal_stop_confirmed = False

        self.create_subscription(
            Clock,
            '/clock',
            self._freshness_callback('clock'),
            qos_profile_sensor_data,
        )
        self.create_subscription(OccupancyGrid, '/map', self._on_map, MAP_QOS)
        self.create_subscription(
            OccupancyGrid,
            '/j100_0000/local_costmap/costmap',
            self._freshness_callback('local_costmap'),
            MAP_QOS,
        )
        self.create_subscription(
            OccupancyGrid,
            '/j100_0000/global_costmap/costmap',
            self._freshness_callback('global_costmap'),
            MAP_QOS,
        )
        self.create_subscription(
            LaserScan,
            '/j100_0000/sensors/lidar3d_0/scan',
            self._freshness_callback('scan'),
            qos_profile_sensor_data,
        )
        self.create_subscription(
            Odometry,
            '/j100_0000/platform/odom/filtered',
            self._on_filtered_odom,
            qos_profile_sensor_data,
        )
        for topic in COMMAND_TOPICS:
            self.create_subscription(
                Twist,
                topic,
                lambda message, topic=topic: self._on_twist(topic, message),
                qos_profile_sensor_data,
            )
        self.create_subscription(
            TwistStamped,
            '/j100_0000/platform_velocity_controller/cmd_vel_out',
            self._on_controller_output,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            Path,
            '/j100_0000/plan',
            self._on_plan,
            10,
        )
        self.create_subscription(
            String,
            '/j100_0000/first_motion_watchdog/event',
            self._on_watchdog_event,
            EVENT_QOS,
        )

    def _freshness_callback(self, key):
        def callback(_message):
            self.last_received[key] = time.monotonic()

        return callback

    def _on_map(self, message):
        self.last_received['map'] = time.monotonic()
        known_cells = sum(1 for value in message.data if value >= 0)
        self.map_resolution = float(message.info.resolution)
        if self.accepted_monotonic is None:
            self.start_known_cells = known_cells
        else:
            self.final_known_cells = known_cells

    def _on_filtered_odom(self, message):
        now = time.monotonic()
        self.last_received['filtered_odom'] = now
        twist = message.twist.twist
        values = (float(twist.linear.x), float(twist.linear.y), float(twist.angular.z))
        if not all(math.isfinite(value) for value in values):
            self._latch_abort('nonfinite filtered-odometry velocity')
            return
        linear_magnitude = math.hypot(values[0], values[1])
        self.maxima['filtered_odom_linear_mps'] = max(
            self.maxima['filtered_odom_linear_mps'], linear_magnitude
        )
        self.maxima['filtered_odom_angular_radps'] = max(
            self.maxima['filtered_odom_angular_radps'], abs(float(twist.angular.z))
        )
        if self.accepted_monotonic is not None:
            position = message.pose.pose.position
            self.filtered_odom_points.append((float(position.x), float(position.y)))
        elif linear_magnitude > 0.01 or abs(float(twist.angular.z)) > 0.02:
            self._latch_abort('unexpected filtered-odometry motion before goal')

    def _record_twist(self, prefix, twist):
        values = (float(twist.linear.x), float(twist.linear.y), float(twist.angular.z))
        if not all(math.isfinite(value) for value in values):
            self._latch_abort(f'nonfinite {prefix} command velocity')
            return
        linear = math.hypot(values[0], values[1])
        angular = abs(values[2])
        self.maxima[f'{prefix}_linear_mps'] = max(
            self.maxima[f'{prefix}_linear_mps'], linear
        )
        self.maxima[f'{prefix}_angular_radps'] = max(
            self.maxima[f'{prefix}_angular_radps'], angular
        )
        if linear > self.args.max_linear + self.args.limit_epsilon:
            self._latch_abort(f'{prefix} linear velocity {linear:.9f} exceeds limit')
        if angular > self.args.max_angular + self.args.limit_epsilon:
            self._latch_abort(f'{prefix} angular velocity {angular:.9f} exceeds limit')
        if self.accepted_monotonic is None and (linear > 0.001 or angular > 0.001):
            self._latch_abort(f'unexpected {prefix} command before goal')

    def _on_twist(self, topic, message):
        prefixes = {
            '/j100_0000/cmd_vel_nav': 'cmd_vel_nav',
            '/j100_0000/cmd_vel': 'cmd_vel',
            '/j100_0000/platform/cmd_vel_unstamped': 'platform_cmd_vel_unstamped',
            '/j100_0000/platform/cmd_vel': 'platform_cmd_vel',
        }
        self._record_twist(prefixes[topic], message)

    def _on_controller_output(self, message):
        self._record_twist('controller_output', message.twist)

    def _on_plan(self, message):
        signature = tuple(
            (round(pose.pose.position.x, 3), round(pose.pose.position.y, 3))
            for pose in message.poses
        )
        if signature and (not self.plan_signatures or signature != self.plan_signatures[-1]):
            self.plan_signatures.append(signature)

    def _on_watchdog_event(self, message):
        try:
            event = json.loads(message.data)
        except (TypeError, json.JSONDecodeError) as error:
            self._latch_abort(f'malformed watchdog event: {error}')
            return
        self.watchdog_events.append(event)
        self.watchdog_state = event.get('state')
        if self.watchdog_state == 'POST_GOAL_STOP_CONFIRMED':
            self.post_goal_stop_confirmed = True
        print(f'P1B_WATCHDOG_EVENT {json.dumps(event, sort_keys=True)}', flush=True)
        if self.watchdog_state == 'ABORT':
            self._latch_abort(f"watchdog ABORT: {event.get('reason', 'unspecified')}")

    def _on_feedback(self, feedback_message):
        self.feedback_count += 1
        feedback = feedback_message.feedback
        self.feedback_recoveries = max(
            self.feedback_recoveries,
            int(feedback.number_of_recoveries),
        )

    def _latch_abort(self, reason):
        if self.abort_reason is None:
            self.abort_reason = reason
            self.health_failures.append(reason)
            print(f'P1B_SUPERVISOR_ABORT {reason}', flush=True)

    def current_pose(self):
        transform = self.tf_buffer.lookup_transform(
            'map',
            'base_link',
            Time(),
            timeout=Duration(seconds=0.05),
        )
        translation = transform.transform.translation
        return {
            'x': float(translation.x),
            'y': float(translation.y),
            'yaw': yaw_from_quaternion(transform.transform.rotation),
        }

    def check_motion_health(self):
        if self.accepted_monotonic is None:
            return
        now = time.monotonic()
        limits = {
            'clock': 2.0,
            'filtered_odom': 1.0,
            'scan': 1.0,
            'local_costmap': 2.0,
            'global_costmap': 3.0,
            'map': 6.0,
        }
        for key, maximum_age in limits.items():
            last = self.last_received.get(key)
            if last is None or now - last > maximum_age:
                self._latch_abort(f'{key} stream stale or unavailable')
        try:
            transform = self.tf_buffer.lookup_transform(
                'map',
                'base_link',
                Time(),
                timeout=Duration(seconds=0.05),
            )
            transform_ns = (
                int(transform.header.stamp.sec) * 1_000_000_000
                + int(transform.header.stamp.nanosec)
            )
            ros_now_ns = self.get_clock().now().nanoseconds
            if transform_ns <= 0 or ros_now_ns - transform_ns > 1_000_000_000:
                self._latch_abort('map->base_link TF is stale')
        except Exception as error:
            self.tf_failures += 1
            self._latch_abort(f'map->base_link TF unavailable: {error}')
        if os.path.exists(self.args.external_abort_file):
            self._latch_abort('external visible-supervision abort requested')
        if self.count_publishers('/j100_0000/first_motion_watchdog/event') != 1:
            self._latch_abort('watchdog process/event publisher unavailable')
        if self.external_interrupt:
            self._latch_abort('operator interrupt requested')
        if now - self.accepted_monotonic >= self.args.timeout_sec:
            self._latch_abort('acceptance-timed 60 s goal timeout')

    def request_cancel_if_needed(self):
        if self.abort_reason and self.goal_handle and not self.cancel_requested:
            self.cancel_requested = True
            print('P1B_CANCEL_REQUESTED', flush=True)
            self.cancel_future = self.goal_handle.cancel_goal_async()


def spin_until(node, predicate, deadline):
    while rclpy.ok() and time.monotonic() < deadline and not predicate():
        rclpy.spin_once(node, timeout_sec=0.05)
    return predicate()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--goal-x', type=float, required=True)
    parser.add_argument('--goal-y', type=float, required=True)
    parser.add_argument('--goal-yaw', type=float, required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--external-abort-file', required=True)
    parser.add_argument('--send-guard-file', required=True)
    parser.add_argument('--timeout-sec', type=float, default=60.0)
    parser.add_argument('--max-linear', type=float, default=0.25)
    parser.add_argument('--max-angular', type=float, default=0.40)
    parser.add_argument('--limit-epsilon', type=float, default=0.000001)
    args = parser.parse_args(remove_ros_args(args=sys.argv)[1:])

    rclpy.init()
    node = Supervisor(args)

    def handle_interrupt(_signum, _frame):
        node.external_interrupt = True

    signal.signal(signal.SIGINT, handle_interrupt)
    signal.signal(signal.SIGTERM, handle_interrupt)

    result_record = {
        'send_goal_calls': 0,
        'accepted': False,
        'status': 'NOT_SENT',
        'timeout_sec': args.timeout_sec,
        'goal_pose': {'x': args.goal_x, 'y': args.goal_y, 'yaw': args.goal_yaw},
    }
    exit_code = 1
    try:
        ready_deadline = time.monotonic() + 10.0
        while (
            time.monotonic() < ready_deadline
            and node.watchdog_state is None
            and not node.external_interrupt
        ):
            rclpy.spin_once(node, timeout_sec=0.05)
        if node.watchdog_state != 'READY':
            raise RuntimeError(f'watchdog state is {node.watchdog_state!r}, not READY')
        if node.count_publishers('/j100_0000/first_motion_watchdog/event') != 1:
            raise RuntimeError('watchdog event publisher is not uniquely live')
        required_streams = (
            'clock',
            'map',
            'scan',
            'local_costmap',
            'global_costmap',
            'filtered_odom',
        )
        discovery_deadline = time.monotonic() + 10.0
        while (
            time.monotonic() < discovery_deadline
            and not all(key in node.last_received for key in required_streams)
            and not node.external_interrupt
            and node.abort_reason is None
        ):
            rclpy.spin_once(node, timeout_sec=0.05)
        missing_streams = [
            key for key in required_streams if key not in node.last_received
        ]
        if missing_streams:
            raise RuntimeError(
                f'required streams not discovered before send: {missing_streams}'
            )
        if not node.action_client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('NavigateToPose action server unavailable')
        # Drain callbacks after the blocking discovery wait, then re-run every
        # immediate pre-send condition.  No goal may be emitted from stale READY
        # evidence or after a newly observed abort/motion event.
        drain_deadline = time.monotonic() + 0.5
        while time.monotonic() < drain_deadline:
            rclpy.spin_once(node, timeout_sec=0.05)
        now = time.monotonic()
        stream_limits = {
            'clock': 2.0,
            'map': 6.0,
            'scan': 1.0,
            'local_costmap': 2.0,
            'global_costmap': 3.0,
            'filtered_odom': 1.0,
        }
        for key, maximum_age in stream_limits.items():
            last = node.last_received.get(key)
            if last is None or now - last > maximum_age:
                raise RuntimeError(f'required live stream is stale before send: {key}')
        if node.watchdog_state != 'READY':
            raise RuntimeError(f'watchdog changed from READY to {node.watchdog_state!r}')
        if node.count_publishers('/j100_0000/first_motion_watchdog/event') != 1:
            raise RuntimeError('watchdog event publisher disappeared before send')
        if node.abort_reason or node.external_interrupt:
            raise RuntimeError(f'pre-send safety condition failed: {node.abort_reason}')
        if os.path.exists(args.external_abort_file):
            raise RuntimeError('external visible-supervision abort already requested')
        start_pose = node.current_pose()
        goal_distance = math.hypot(args.goal_x - start_pose['x'], args.goal_y - start_pose['y'])
        goal_yaw_change = abs(
            math.atan2(
                math.sin(args.goal_yaw - start_pose['yaw']),
                math.cos(args.goal_yaw - start_pose['yaw']),
            )
        )
        goal_bearing = math.atan2(args.goal_y - start_pose['y'], args.goal_x - start_pose['x'])
        forward_angle = abs(
            math.atan2(
                math.sin(goal_bearing - start_pose['yaw']),
                math.cos(goal_bearing - start_pose['yaw']),
            )
        )
        if not 0.99 <= goal_distance <= 2.01:
            raise RuntimeError(f'live goal distance {goal_distance:.6f} m is outside 1-2 m')
        if goal_yaw_change > math.radians(10.0):
            raise RuntimeError('goal requires more than 10 degrees final yaw change')
        if forward_angle > math.radians(10.0):
            raise RuntimeError('goal is not a mostly-forward live-map goal')
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = node.get_clock().now().to_msg()
        goal.pose.pose.position.x = args.goal_x
        goal.pose.pose.position.y = args.goal_y
        goal.pose.pose.position.z = 0.0
        goal.pose.pose.orientation.z = math.sin(args.goal_yaw / 2.0)
        goal.pose.pose.orientation.w = math.cos(args.goal_yaw / 2.0)
        goal.behavior_tree = ''

        # O_EXCL is a persistent one-shot interlock: restarting this process
        # cannot silently send a second goal for the same experiment run.
        guard_descriptor = os.open(
            args.send_guard_file,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o644,
        )
        os.write(guard_descriptor, b'one NavigateToPose send authorized\n')
        os.close(guard_descriptor)
        result_record['send_goal_calls'] = 1
        print(
            'P1B_SEND_GOAL_ONCE '
            + json.dumps(result_record['goal_pose'], sort_keys=True),
            flush=True,
        )
        send_future = node.action_client.send_goal_async(
            goal,
            feedback_callback=node._on_feedback,
        )
        if not spin_until(node, send_future.done, time.monotonic() + 10.0):
            result_record['status'] = 'SENT_ACCEPTANCE_UNKNOWN'
            node._latch_abort('goal acceptance response timeout after sole send')
            raise RuntimeError('goal acceptance response timeout after sole send')
        node.goal_handle = send_future.result()
        if node.goal_handle is None or not node.goal_handle.accepted:
            result_record['status'] = 'REJECTED'
            raise RuntimeError('NavigateToPose goal was rejected')

        if node.external_interrupt or node.abort_reason:
            node._latch_abort('safety interruption observed during goal acceptance')

        node.accepted_monotonic = time.monotonic()
        node.accepted_wall = time.time()
        result_record.update(
            {
                'accepted': True,
                'acceptance_monotonic': node.accepted_monotonic,
                'acceptance_wall_epoch': node.accepted_wall,
                'start_pose_at_send': start_pose,
                'goal_uuid_hex': bytes(node.goal_handle.goal_id.uuid).hex(),
            }
        )
        print(
            f"P1B_GOAL_ACCEPTED uuid={result_record['goal_uuid_hex']} "
            f"monotonic={node.accepted_monotonic:.9f}",
            flush=True,
        )
        result_future = node.goal_handle.get_result_async()
        node.request_cancel_if_needed()
        hard_deadline = node.accepted_monotonic + args.timeout_sec + 12.0
        while rclpy.ok() and not result_future.done() and time.monotonic() < hard_deadline:
            rclpy.spin_once(node, timeout_sec=0.05)
            node.check_motion_health()
            node.request_cancel_if_needed()
        if not result_future.done():
            node._latch_abort('result unavailable after cancel/timeout grace period')
            node.request_cancel_if_needed()
            spin_until(node, result_future.done, time.monotonic() + 5.0)
        if not result_future.done():
            result_record['status'] = 'RESULT_TIMEOUT'
            raise RuntimeError('NavigateToPose result never arrived')

        wrapped_result = result_future.result()
        node.terminal_monotonic = time.monotonic()
        statuses = {
            GoalStatus.STATUS_SUCCEEDED: 'SUCCEEDED',
            GoalStatus.STATUS_CANCELED: 'CANCELED',
            GoalStatus.STATUS_ABORTED: 'FAILED',
        }
        result_record['status_code'] = int(wrapped_result.status)
        result_record['status'] = statuses.get(
            wrapped_result.status,
            f'UNKNOWN_{wrapped_result.status}',
        )
        result_record['terminal_monotonic'] = node.terminal_monotonic
        result_record['completion_time_wall_sec'] = (
            node.terminal_monotonic - node.accepted_monotonic
        )
        print(
            f"P1B_GOAL_TERMINAL status={result_record['status']} "
            f"elapsed={result_record['completion_time_wall_sec']:.9f}",
            flush=True,
        )

        settle_deadline = time.monotonic() + 10.0
        while time.monotonic() < settle_deadline:
            rclpy.spin_once(node, timeout_sec=0.05)
            if node.post_goal_stop_confirmed or node.watchdog_state == 'ABORT_STOP_CONFIRMED':
                break
        try:
            result_record['final_pose'] = node.current_pose()
        except Exception as error:
            result_record['final_pose_error'] = str(error)
        if result_record['status'] == 'SUCCEEDED' and not node.post_goal_stop_confirmed:
            node._latch_abort('watchdog did not confirm the post-goal stop')
        exit_code = (
            0
            if result_record['status'] == 'SUCCEEDED'
            and not node.abort_reason
            and node.post_goal_stop_confirmed
            else 2
        )
    except Exception as error:
        result_record['exception'] = str(error)
        print(f'P1B_SUPERVISOR_ERROR {error}', flush=True)
    finally:
        path_length = 0.0
        for first, second in zip(node.filtered_odom_points, node.filtered_odom_points[1:]):
            increment = math.hypot(second[0] - first[0], second[1] - first[1])
            if increment >= 0.001:
                path_length += increment
        result_record.update(
            {
                'abort_reason': node.abort_reason,
                'cancel_requested': node.cancel_requested,
                'cancel_response_received': bool(
                    node.cancel_future is not None and node.cancel_future.done()
                ),
                'watchdog_events': node.watchdog_events,
                'watchdog_final_state': node.watchdog_state,
                'post_goal_stop_confirmed': node.post_goal_stop_confirmed,
                'feedback_count': node.feedback_count,
                'recoveries': node.feedback_recoveries,
                'distinct_plans': len(node.plan_signatures),
                'replans': max(0, len(node.plan_signatures) - 1),
                'filtered_odom_path_length_m': path_length,
                'maxima': node.maxima,
                'tf_failures': node.tf_failures,
                'health_failures': node.health_failures,
                'map_start_known_cells': node.start_known_cells,
                'map_final_known_cells': node.final_known_cells,
                'map_resolution_m': node.map_resolution,
            }
        )
        if node.map_resolution is not None and node.start_known_cells is not None:
            final_known = node.final_known_cells or node.start_known_cells
            result_record['map_net_known_area_change_m2'] = (
                (final_known - node.start_known_cells) * node.map_resolution**2
            )
        with open(args.output, 'w', encoding='utf-8') as output:
            json.dump(result_record, output, indent=2, sort_keys=True)
            output.write('\n')
        print(f'P1B_RESULT {json.dumps(result_record, sort_keys=True)}', flush=True)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    raise SystemExit(exit_code)


if __name__ == '__main__':
    main()
