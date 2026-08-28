#!/usr/bin/env python3
"""Independent, simulation-only safety watchdog for the first J100 motion test.

The watchdog observes motion and Nav2 health. It never publishes a velocity and
never sends a navigation goal. On the first violation it latches an event,
requests cancellation of both Nav2 navigation action families, and asks the
Nav2 lifecycle manager to pause. Human visual supervision and process shutdown remain
mandatory because a ROS-only monitor cannot guarantee a stop after total DDS or
process failure.
"""

import json
import math
import os
import time
from functools import partial

from action_msgs.msg import GoalStatus, GoalStatusArray
from action_msgs.srv import CancelGoal
from geometry_msgs.msg import Twist, TwistStamped
from lifecycle_msgs.msg import State
from lifecycle_msgs.srv import GetState
from nav2_msgs.srv import ManageLifecycleNodes
from nav_msgs.msg import Odometry
import rclpy
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
    qos_profile_action_status_default,
    qos_profile_sensor_data,
)
from rosgraph_msgs.msg import Clock as ClockMessage
from std_msgs.msg import String


ACTIVE_GOAL_STATES = {
    GoalStatus.STATUS_ACCEPTED,
    GoalStatus.STATUS_EXECUTING,
    GoalStatus.STATUS_CANCELING,
}
TERMINAL_GOAL_STATES = {
    GoalStatus.STATUS_SUCCEEDED,
    GoalStatus.STATUS_CANCELED,
    GoalStatus.STATUS_ABORTED,
}


def yaw_from_quaternion(quaternion):
    """Return planar yaw from a geometry_msgs Quaternion."""
    siny_cosp = 2.0 * (
        quaternion.w * quaternion.z + quaternion.x * quaternion.y
    )
    cosy_cosp = 1.0 - 2.0 * (
        quaternion.y * quaternion.y + quaternion.z * quaternion.z
    )
    return math.atan2(siny_cosp, cosy_cosp)


def wrapped_angle_difference(angle, reference):
    """Return the signed shortest angular difference in radians."""
    return math.atan2(
        math.sin(angle - reference),
        math.cos(angle - reference),
    )


class FirstMotionWatchdog(Node):
    """Observe the approved first-motion envelope and request a safe abort."""

    def __init__(self):
        super().__init__('first_motion_watchdog')

        self._simulation_only = self._parameter('simulation_only', True)
        if not self._simulation_only:
            raise RuntimeError('simulation_only must remain true')
        if os.environ.get('ROS_LOCALHOST_ONLY') != '1':
            raise RuntimeError(
                'set ROS_LOCALHOST_ONLY=1 for the isolated simulation graph'
            )
        if not bool(self.get_parameter('use_sim_time').value):
            raise RuntimeError('the first-motion watchdog requires use_sim_time=true')

        self._max_linear = self._parameter(
            'max_linear_velocity_mps', 0.25
        )
        self._max_angular = self._parameter(
            'max_angular_velocity_radps', 0.40
        )
        self._limit_epsilon = self._parameter('limit_epsilon', 0.000001)
        self._pre_goal_command_epsilon = self._parameter(
            'pre_goal_command_epsilon', 0.001
        )
        self._pre_goal_linear = self._parameter(
            'pre_goal_linear_velocity_mps', 0.01
        )
        self._pre_goal_angular = self._parameter(
            'pre_goal_angular_velocity_radps', 0.02
        )
        self._pre_goal_displacement = self._parameter(
            'pre_goal_displacement_m', 0.01
        )
        self._pre_goal_yaw = self._parameter(
            'pre_goal_yaw_rad', 0.017453293
        )
        self._reverse_command_velocity = self._parameter(
            'reverse_command_velocity_mps', 0.02
        )
        self._reverse_command_duration = self._parameter(
            'reverse_command_duration_sec', 0.25
        )
        self._reverse_odometry_velocity = self._parameter(
            'reverse_odometry_velocity_mps', 0.05
        )
        self._reverse_odometry_duration = self._parameter(
            'reverse_odometry_duration_sec', 0.50
        )
        self._rotation_velocity = self._parameter(
            'rotation_velocity_radps', 0.30
        )
        self._rotation_only_linear = self._parameter(
            'rotation_only_linear_mps', 0.02
        )
        self._rotation_duration = self._parameter(
            'rotation_duration_sec', 2.0
        )
        self._max_accumulated_rotation = self._parameter(
            'max_accumulated_rotation_rad', 0.785398163
        )
        self._stationary_ready = self._parameter('stationary_ready_sec', 5.0)
        self._goal_timeout = self._parameter('goal_timeout_sec', 60.0)
        self._clock_stale = self._parameter(
            'clock_stale_timeout_sec', 2.0
        )
        self._odom_stale = self._parameter('odom_stale_timeout_sec', 1.0)
        self._lifecycle_poll = self._parameter('lifecycle_poll_sec', 0.50)
        self._lifecycle_stale = self._parameter(
            'lifecycle_stale_sec', 2.0
        )
        self._initialization_timeout = self._parameter(
            'initialization_timeout_sec', 20.0
        )
        self._post_goal_settle_timeout = self._parameter(
            'post_goal_settle_timeout_sec', 2.0
        )
        self._post_goal_stationary_hold = self._parameter(
            'post_goal_stationary_hold_sec', 2.0
        )
        self._post_goal_command_stop_timeout = self._parameter(
            'post_goal_command_stop_timeout_sec', 1.0
        )
        self._post_goal_linear = self._parameter(
            'post_goal_linear_velocity_mps', 0.02
        )
        self._post_goal_angular = self._parameter(
            'post_goal_angular_velocity_radps', 0.05
        )

        self._clock_topic = self._parameter('clock_topic', '/clock')
        self._odom_topics = list(
            self._parameter(
                'odom_topics',
                [
                    '/j100_0000/platform/odom',
                    '/j100_0000/platform/odom/filtered',
                ],
            )
        )
        self._twist_topics = list(
            self._parameter(
                'twist_topics',
                [
                    '/j100_0000/cmd_vel_nav',
                    '/j100_0000/cmd_vel',
                    '/j100_0000/platform/cmd_vel_unstamped',
                    '/j100_0000/platform/cmd_vel',
                ],
            )
        )
        self._twist_stamped_topics = list(
            self._parameter(
                'twist_stamped_topics',
                ['/j100_0000/platform_velocity_controller/cmd_vel_out'],
            )
        )
        self._navigate_status_topic = self._parameter(
            'navigate_status_topic',
            '/j100_0000/navigate_to_pose/_action/status',
        )
        navigate_cancel_service = self._parameter(
            'navigate_cancel_service',
            '/j100_0000/navigate_to_pose/_action/cancel_goal',
        )
        self._navigate_through_status_topic = self._parameter(
            'navigate_through_status_topic',
            '/j100_0000/navigate_through_poses/_action/status',
        )
        navigate_through_cancel_service = self._parameter(
            'navigate_through_cancel_service',
            '/j100_0000/navigate_through_poses/_action/cancel_goal',
        )
        lifecycle_manager_service = self._parameter(
            'lifecycle_manager_service',
            '/j100_0000/lifecycle_manager_navigation/manage_nodes',
        )
        event_topic = self._parameter(
            'event_topic', '/j100_0000/first_motion_watchdog/event'
        )
        self._required_publisher_topics = list(
            self._parameter(
                'required_publisher_topics',
                [
                    '/j100_0000/platform/odom',
                    '/j100_0000/platform/odom/filtered',
                    '/j100_0000/cmd_vel_nav',
                    '/j100_0000/cmd_vel',
                    '/j100_0000/platform/cmd_vel_unstamped',
                    '/j100_0000/platform_velocity_controller/cmd_vel_out',
                    '/j100_0000/navigate_to_pose/_action/status',
                    '/j100_0000/navigate_through_poses/_action/status',
                ],
            )
        )
        self._required_stop_command_topics = list(
            self._parameter(
                'required_stop_command_topics',
                [
                    '/j100_0000/cmd_vel_nav',
                    '/j100_0000/cmd_vel',
                    '/j100_0000/platform/cmd_vel_unstamped',
                    '/j100_0000/platform/cmd_vel',
                    '/j100_0000/platform_velocity_controller/cmd_vel_out',
                ],
            )
        )
        lifecycle_services = list(
            self._parameter(
                'lifecycle_state_services',
                [
                    '/j100_0000/controller_server/get_state',
                    '/j100_0000/smoother_server/get_state',
                    '/j100_0000/planner_server/get_state',
                    '/j100_0000/behavior_server/get_state',
                    '/j100_0000/bt_navigator/get_state',
                    '/j100_0000/waypoint_follower/get_state',
                    '/j100_0000/velocity_smoother/get_state',
                    '/j100_0000/local_costmap/local_costmap/get_state',
                    '/j100_0000/global_costmap/global_costmap/get_state',
                ],
            )
        )

        self._validate_configuration(lifecycle_services)

        now = time.monotonic()
        self._start_wall = now
        self._last_lifecycle_poll = 0.0
        self._last_endpoint_check = 0.0
        self._missing_publishers = list(self._required_publisher_topics)
        self._last_clock_wall = None
        self._last_clock_ns = None
        self._clock_has_advanced = False
        self._ready = False
        self._readiness_since = None
        self._aborted = False
        self._abort_reason = None
        self._abort_wall = None
        self._goal_id = None
        self._active_action = None
        self._goal_start_wall = None
        self._goal_terminal_wall = None
        self._goal_terminal_status = None
        self._stop_confirmed = False
        self._stop_phase_wall = None
        self._command_stop_confirmed = False
        self._command_zero_by_deadline = {}
        self._stop_failure_published = False
        self._shutdown_at = None
        self._odom_baselines = {}
        self._last_odom_yaw = {}
        self._accumulated_rotation = {}
        self._last_odom_wall = {}
        self._odom_settled_since = {}
        self._latest_velocity = {}
        self._reverse_since = {}
        self._rotation_since = {}
        self._stop_request_deadline = None
        self._stop_request_results = {}
        self._stop_request_reported = False
        self._stop_requests_confirmed = None

        event_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self._event_publisher = self.create_publisher(
            String, event_topic, event_qos
        )
        self._subscriptions = []

        clock_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self._subscriptions.append(
            self.create_subscription(
                ClockMessage,
                self._clock_topic,
                self._clock_callback,
                clock_qos,
            )
        )
        for topic in self._odom_topics:
            self._subscriptions.append(
                self.create_subscription(
                    Odometry,
                    topic,
                    partial(self._odom_callback, topic),
                    qos_profile_sensor_data,
                )
            )
        for topic in self._twist_topics:
            self._subscriptions.append(
                self.create_subscription(
                    Twist,
                    topic,
                    partial(self._twist_callback, topic),
                    qos_profile_sensor_data,
                )
            )
        for topic in self._twist_stamped_topics:
            self._subscriptions.append(
                self.create_subscription(
                    TwistStamped,
                    topic,
                    partial(self._twist_stamped_callback, topic),
                    qos_profile_sensor_data,
                )
            )
        self._subscriptions.append(
            self.create_subscription(
                GoalStatusArray,
                self._navigate_status_topic,
                self._goal_status_callback,
                qos_profile_action_status_default,
            )
        )
        self._subscriptions.append(
            self.create_subscription(
                GoalStatusArray,
                self._navigate_through_status_topic,
                self._through_goal_status_callback,
                qos_profile_action_status_default,
            )
        )

        self._lifecycle = {}
        for service in lifecycle_services:
            self._lifecycle[service] = {
                'client': self.create_client(GetState, service),
                'future': None,
                'active': False,
                'active_seen': False,
                'last_response_wall': None,
            }

        self._cancel_clients = {
            'navigate_to_pose': self.create_client(
                CancelGoal, navigate_cancel_service
            ),
            'navigate_through_poses': self.create_client(
                CancelGoal, navigate_through_cancel_service
            ),
        }
        self._manage_client = self.create_client(
            ManageLifecycleNodes, lifecycle_manager_service
        )
        self._steady_clock = Clock(clock_type=ClockType.STEADY_TIME)
        self._timer = self.create_timer(
            0.05,
            self._tick,
            clock=self._steady_clock,
        )

        self.get_logger().info(
            'First-motion watchdog initialized; waiting for simulation clock, '
            'odometry, Nav2 ACTIVE states, and five seconds of stationarity'
        )

    def _parameter(self, name, default):
        return self.declare_parameter(name, default).value

    def _validate_configuration(self, lifecycle_services):
        positive = {
            'max_linear_velocity_mps': self._max_linear,
            'max_angular_velocity_radps': self._max_angular,
            'goal_timeout_sec': self._goal_timeout,
            'stationary_ready_sec': self._stationary_ready,
            'lifecycle_poll_sec': self._lifecycle_poll,
            'post_goal_settle_timeout_sec': self._post_goal_settle_timeout,
            'post_goal_stationary_hold_sec': self._post_goal_stationary_hold,
            'post_goal_command_stop_timeout_sec': (
                self._post_goal_command_stop_timeout
            ),
        }
        invalid = [name for name, value in positive.items() if value <= 0.0]
        if invalid:
            raise ValueError(f'parameters must be positive: {invalid}')
        if self._max_linear != 0.25 or self._max_angular != 0.40:
            raise ValueError(
                'first-motion watchdog limits must remain exactly 0.25 m/s '
                'and 0.40 rad/s'
            )
        if self._goal_timeout != 60.0:
            raise ValueError('first-motion goal timeout must remain exactly 60 s')
        if len(self._odom_topics) != 2:
            raise ValueError('both raw and filtered odometry topics are required')
        if len(lifecycle_services) != 9:
            raise ValueError('all nine validated Nav2 lifecycle services are required')
        monitored_topics = set(
            self._twist_topics + self._twist_stamped_topics
        )
        if not set(self._required_stop_command_topics).issubset(
            monitored_topics
        ):
            raise ValueError('stop-command topics must also be monitored')
        if len(self._required_publisher_topics) < 8:
            raise ValueError('all required command, odometry, and action publishers are required')

    def _clock_callback(self, message):
        now = time.monotonic()
        clock_ns = (
            int(message.clock.sec) * 1_000_000_000
            + int(message.clock.nanosec)
        )
        if self._last_clock_ns is None:
            self._last_clock_ns = clock_ns
            return
        if clock_ns > self._last_clock_ns:
            self._clock_has_advanced = True
            self._last_clock_wall = now
        elif clock_ns < self._last_clock_ns:
            if self._ready and not self._aborted:
                self._abort(
                    'SIMULATION_CLOCK_REWIND',
                    self._clock_topic,
                    clock_ns,
                    {'previous_clock_ns': self._last_clock_ns},
                )
            else:
                self._clock_has_advanced = False
                self._last_clock_wall = None
        self._last_clock_ns = clock_ns

    def _odom_callback(self, source, message):
        now = time.monotonic()
        previous_sample_wall = self._last_odom_wall.get(source)
        if (
            self._stop_phase_wall is not None
            and (
                previous_sample_wall is None
                or now - previous_sample_wall > self._odom_stale
            )
        ):
            # Preserve continuity even if the executor did not run the timer
            # while this odometry stream was stale.
            self._odom_settled_since[source] = None
        position = message.pose.pose.position
        yaw = yaw_from_quaternion(message.pose.pose.orientation)
        if source not in self._odom_baselines:
            self._odom_baselines[source] = (position.x, position.y, yaw)
        self._last_odom_wall[source] = now

        previous_yaw = self._last_odom_yaw.get(source)
        self._last_odom_yaw[source] = yaw
        if (
            previous_yaw is not None
            and self._goal_start_wall is not None
            and self._stop_phase_wall is None
        ):
            accumulated = self._accumulated_rotation.get(source, 0.0)
            accumulated += abs(
                wrapped_angle_difference(yaw, previous_yaw)
            )
            self._accumulated_rotation[source] = accumulated
            if accumulated > self._max_accumulated_rotation:
                self._abort(
                    'ACCUMULATED_ROTATION_LIMIT',
                    source,
                    accumulated,
                    self._max_accumulated_rotation,
                )

        if self._goal_start_wall is None and not self._aborted:
            start_x, start_y, start_yaw = self._odom_baselines[source]
            displacement = math.hypot(
                position.x - start_x,
                position.y - start_y,
            )
            yaw_change = abs(wrapped_angle_difference(yaw, start_yaw))
            if displacement > self._pre_goal_displacement:
                self._abort(
                    'PRE_GOAL_DISPLACEMENT',
                    source,
                    displacement,
                    self._pre_goal_displacement,
                )
            elif yaw_change > self._pre_goal_yaw:
                self._abort(
                    'PRE_GOAL_YAW_CHANGE',
                    source,
                    yaw_change,
                    self._pre_goal_yaw,
                )

        twist = message.twist.twist
        self._check_velocity(
            source,
            twist.linear.x,
            twist.linear.y,
            twist.angular.z,
            is_odometry=True,
            now=now,
        )

    def _twist_callback(self, source, message):
        self._check_velocity(
            source,
            message.linear.x,
            message.linear.y,
            message.angular.z,
            is_odometry=False,
            now=time.monotonic(),
        )

    def _twist_stamped_callback(self, source, message):
        self._twist_callback(source, message.twist)

    def _check_velocity(
        self,
        source,
        linear_x,
        linear_y,
        angular_z,
        *,
        is_odometry,
        now,
    ):
        values = (linear_x, linear_y, angular_z)
        if not all(math.isfinite(value) for value in values):
            self._abort(
                'NONFINITE_VELOCITY',
                source,
                [str(value) for value in values],
                'finite',
            )
            return

        linear = math.hypot(linear_x, linear_y)
        angular = abs(angular_z)
        self._latest_velocity[source] = (linear, angular, now)
        if self._stop_confirmed:
            stop_linear_limit = (
                self._post_goal_linear
                if is_odometry
                else self._pre_goal_command_epsilon
            )
            stop_angular_limit = (
                self._post_goal_angular
                if is_odometry
                else self._pre_goal_command_epsilon
            )
            if (
                linear > stop_linear_limit
                or angular > stop_angular_limit
            ):
                self._abort(
                    'MOTION_AFTER_STOP_CONFIRMATION',
                    source,
                    {'linear': linear, 'angular': angular},
                    {
                        'linear': stop_linear_limit,
                        'angular': stop_angular_limit,
                    },
                )
        if (
            not is_odometry
            and self._stop_phase_wall is not None
            and source in self._required_stop_command_topics
        ):
            is_zero = (
                linear <= self._pre_goal_command_epsilon
                and angular <= self._pre_goal_command_epsilon
            )
            if not is_zero:
                self._command_zero_by_deadline[source] = False
            elif (
                now - self._stop_phase_wall
                <= self._post_goal_command_stop_timeout
            ):
                self._command_zero_by_deadline[source] = True
        if is_odometry and self._stop_phase_wall is not None:
            if (
                linear <= self._post_goal_linear
                and angular <= self._post_goal_angular
            ):
                if self._odom_settled_since.get(source) is None:
                    self._odom_settled_since[source] = now
            else:
                self._odom_settled_since[source] = None

        if linear > self._max_linear + self._limit_epsilon:
            self._abort(
                'LINEAR_VELOCITY_LIMIT',
                source,
                linear,
                self._max_linear,
            )
        elif angular > self._max_angular + self._limit_epsilon:
            self._abort(
                'ANGULAR_VELOCITY_LIMIT',
                source,
                angular,
                self._max_angular,
            )

        if self._goal_start_wall is None and not self._aborted:
            linear_limit = (
                self._pre_goal_linear
                if is_odometry
                else self._pre_goal_command_epsilon
            )
            angular_limit = (
                self._pre_goal_angular
                if is_odometry
                else self._pre_goal_command_epsilon
            )
            if linear > linear_limit or angular > angular_limit:
                self._abort(
                    'PRE_GOAL_VELOCITY',
                    source,
                    {'linear': linear, 'angular': angular},
                    {'linear': linear_limit, 'angular': angular_limit},
                )

        reverse_velocity = (
            self._reverse_odometry_velocity
            if is_odometry
            else self._reverse_command_velocity
        )
        reverse_duration = (
            self._reverse_odometry_duration
            if is_odometry
            else self._reverse_command_duration
        )
        if linear_x < -reverse_velocity:
            since = self._reverse_since.setdefault(source, now)
            if now - since >= reverse_duration:
                self._abort(
                    'SUSTAINED_REVERSE',
                    source,
                    linear_x,
                    {
                        'velocity_above': -reverse_velocity,
                        'duration_below': reverse_duration,
                    },
                )
        else:
            self._reverse_since.pop(source, None)

        if (
            angular >= self._rotation_velocity
            and linear <= self._rotation_only_linear
        ):
            since = self._rotation_since.setdefault(source, now)
            if now - since >= self._rotation_duration:
                self._abort(
                    'UNCONTROLLED_ROTATION',
                    source,
                    {'linear': linear, 'angular': angular},
                    {
                        'angular_below': self._rotation_velocity,
                        'duration_below': self._rotation_duration,
                    },
                )
        else:
            self._rotation_since.pop(source, None)

    def _goal_status_callback(self, message):
        active = [
            status
            for status in message.status_list
            if status.status in ACTIVE_GOAL_STATES
        ]
        active_ids = {
            bytes(status.goal_info.goal_id.uuid).hex() for status in active
        }
        active_ids.discard('00000000000000000000000000000000')

        if len(active_ids) > 1:
            self._active_action = 'navigate_to_pose'
            if self._goal_id is None:
                self._goal_id = sorted(active_ids)[0]
                self._goal_start_wall = time.monotonic()
            self._abort('MULTIPLE_ACTIVE_GOALS', self._navigate_status_topic,
                        sorted(active_ids), 1)
            return

        if active_ids:
            goal_id = next(iter(active_ids))
            if not self._ready:
                self._active_action = 'navigate_to_pose'
                self._goal_id = goal_id
                self._goal_start_wall = time.monotonic()
                self._abort(
                    'GOAL_BEFORE_WATCHDOG_READY',
                    self._navigate_status_topic,
                    goal_id,
                    'READY',
                )
                return
            if self._goal_id is None:
                self._goal_id = goal_id
                self._active_action = 'navigate_to_pose'
                self._goal_start_wall = time.monotonic()
                self._publish_event(
                    'GOAL_MONITORING_STARTED',
                    goal_id=goal_id,
                    timeout_sec=self._goal_timeout,
                )
            elif goal_id != self._goal_id:
                self._abort(
                    'SECOND_GOAL_DETECTED',
                    self._navigate_status_topic,
                    goal_id,
                    self._goal_id,
                )

        if self._goal_id is None or self._goal_terminal_wall is not None:
            return
        for status in message.status_list:
            goal_id = bytes(status.goal_info.goal_id.uuid).hex()
            if (
                goal_id == self._goal_id
                and status.status in TERMINAL_GOAL_STATES
            ):
                self._goal_terminal_wall = time.monotonic()
                self._goal_terminal_status = int(status.status)
                self._begin_stop_phase(self._goal_terminal_wall)
                self._publish_event(
                    'GOAL_TERMINAL',
                    goal_id=goal_id,
                    status=int(status.status),
                )
                break

    def _through_goal_status_callback(self, message):
        active_ids = {
            bytes(status.goal_info.goal_id.uuid).hex()
            for status in message.status_list
            if status.status in ACTIVE_GOAL_STATES
        }
        active_ids.discard('00000000000000000000000000000000')
        if not active_ids:
            return
        self._active_action = 'navigate_through_poses'
        if self._goal_id is None:
            self._goal_id = sorted(active_ids)[0]
            self._goal_start_wall = time.monotonic()
        self._abort(
            'FORBIDDEN_NAVIGATE_THROUGH_POSES',
            self._navigate_through_status_topic,
            sorted(active_ids),
            'no NavigateThroughPoses goal permitted',
        )

    def _begin_stop_phase(self, now, *, restart=False):
        if self._stop_phase_wall is not None and not restart:
            return
        self._stop_phase_wall = now
        self._stop_confirmed = False
        self._shutdown_at = None
        self._command_stop_confirmed = False
        self._odom_settled_since = {
            topic: None for topic in self._odom_topics
        }
        self._command_zero_by_deadline = {
            topic: False for topic in self._required_stop_command_topics
        }

    def _request_lifecycle_states(self, now):
        for service, entry in self._lifecycle.items():
            future = entry['future']
            if future is not None and not future.done():
                continue
            if not entry['client'].service_is_ready():
                continue
            future = entry['client'].call_async(GetState.Request())
            entry['future'] = future
            future.add_done_callback(
                partial(self._lifecycle_response, service)
            )
        self._last_lifecycle_poll = now

    def _lifecycle_response(self, service, future):
        now = time.monotonic()
        entry = self._lifecycle[service]
        entry['future'] = None
        try:
            state_id = int(future.result().current_state.id)
        except Exception as error:  # rclpy service errors are runtime-specific
            self.get_logger().error(
                f'lifecycle state query failed for {service}: {error}'
            )
            return
        entry['last_response_wall'] = now
        entry['active'] = state_id == State.PRIMARY_STATE_ACTIVE
        if entry['active']:
            entry['active_seen'] = True
        elif self._ready and not self._aborted:
            self._abort(
                'LIFECYCLE_NOT_ACTIVE',
                service,
                state_id,
                State.PRIMARY_STATE_ACTIVE,
            )

    def _refresh_endpoint_state(self, now):
        self._missing_publishers = [
            topic
            for topic in self._required_publisher_topics
            if not self.get_publishers_info_by_topic(topic)
        ]
        self._last_endpoint_check = now

    def _readiness_snapshot(self, now):
        lifecycle_ready = all(
            entry['active']
            and entry['active_seen']
            and entry['last_response_wall'] is not None
            and now - entry['last_response_wall'] <= self._lifecycle_stale
            for entry in self._lifecycle.values()
        )
        odom_ready = all(
            topic in self._last_odom_wall
            and now - self._last_odom_wall[topic] <= self._odom_stale
            for topic in self._odom_topics
        )
        clock_ready = (
            self._clock_has_advanced
            and self._last_clock_wall is not None
            and now - self._last_clock_wall <= self._clock_stale
        )
        services_ready = (
            self._manage_client.service_is_ready()
            and all(
                client.service_is_ready()
                for client in self._cancel_clients.values()
            )
        )
        publishers_ready = not self._missing_publishers
        return {
            'clock_ready': clock_ready,
            'odom_ready': odom_ready,
            'lifecycle_ready': lifecycle_ready,
            'services_ready': services_ready,
            'publishers_ready': publishers_ready,
            'missing_publishers': self._missing_publishers,
        }

    def _monitor_stop_phase(self, now):
        if self._stop_phase_wall is None or self._stop_confirmed:
            return

        elapsed = now - self._stop_phase_wall
        if not self._aborted:
            readiness = self._readiness_snapshot(now)
            unhealthy = {
                key: readiness[key]
                for key in (
                    'clock_ready',
                    'lifecycle_ready',
                    'services_ready',
                    'publishers_ready',
                )
                if not readiness[key]
            }
            if unhealthy:
                self._stop_failure(
                    'POST_GOAL_HEALTH_FAILURE',
                    {
                        **unhealthy,
                        'missing_publishers': readiness[
                            'missing_publishers'
                        ],
                    },
                    'clock, lifecycle, abort services, and required '
                    'publishers remain healthy until stop confirmation',
                )
                return

        command_state = {}
        commands_stopped = True
        for topic in self._required_stop_command_topics:
            value = self._latest_velocity.get(topic)
            publishers_present = bool(
                self.get_publishers_info_by_topic(topic)
            )
            current_zero = (
                value is not None
                and value[2] >= self._stop_phase_wall
                and value[0] <= self._pre_goal_command_epsilon
                and value[1] <= self._pre_goal_command_epsilon
            )
            publisher_required = topic in self._required_publisher_topics
            zero_by_deadline = self._command_zero_by_deadline.get(
                topic,
                False,
            )
            inactive_optional_path = (
                not publisher_required
                and not publishers_present
                and (value is None or value[2] < self._stop_phase_wall)
            )
            valid = (
                current_zero and zero_by_deadline
            ) or inactive_optional_path
            command_state[topic] = {
                'linear': None if value is None else value[0],
                'angular': None if value is None else value[1],
                'post_stop_message': (
                    value is not None
                    and value[2] >= self._stop_phase_wall
                ),
                'zero_seen_by_deadline': zero_by_deadline,
                'publishers_present': publishers_present,
                'publisher_required': publisher_required,
            }
            commands_stopped = commands_stopped and valid

        self._command_stop_confirmed = commands_stopped
        if (
            not commands_stopped
            and elapsed >= self._post_goal_command_stop_timeout
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'COMMAND_STOP_TIMEOUT',
                command_state,
                'fresh post-stop zero on each active/required command stage '
                f'within {self._post_goal_command_stop_timeout} s',
            )

        for topic in self._odom_topics:
            last_sample = self._last_odom_wall.get(topic)
            if (
                last_sample is None
                or now - last_sample > self._odom_stale
            ):
                # A stale interval breaks the continuous stationary hold. A
                # later fresh sample must start a new interval.
                self._odom_settled_since[topic] = None

        odom_currently_settled = all(
            self._odom_settled_since.get(topic) is not None
            and topic in self._last_odom_wall
            and now - self._last_odom_wall[topic] <= self._odom_stale
            for topic in self._odom_topics
        )
        settle_deadline_missed = any(
            settled_since is None
            or settled_since - self._stop_phase_wall
            > self._post_goal_settle_timeout
            for settled_since in self._odom_settled_since.values()
        )
        if (
            elapsed >= self._post_goal_settle_timeout
            and settle_deadline_missed
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'ODOMETRY_SETTLE_TIMEOUT',
                {
                    topic: self._latest_velocity.get(topic)
                    for topic in self._odom_topics
                },
                {
                    'linear': self._post_goal_linear,
                    'angular': self._post_goal_angular,
                    'settle_within_sec': self._post_goal_settle_timeout,
                },
            )

        odom_held = odom_currently_settled and all(
            now - self._odom_settled_since[topic]
            >= self._post_goal_stationary_hold
            for topic in self._odom_topics
        )
        if (
            self._command_stop_confirmed
            and odom_held
            and (
                not self._aborted
                or self._stop_requests_confirmed is True
            )
            and not self._stop_failure_published
        ):
            self._stop_confirmed = True
            event = (
                'ABORT_STOP_CONFIRMED'
                if self._aborted
                else 'POST_GOAL_STOP_CONFIRMED'
            )
            self._publish_event(
                event,
                reason=self._abort_reason,
                goal_id=self._goal_id,
                terminal_status=self._goal_terminal_status,
            )
            self._shutdown_at = now + 0.25

    def _stop_failure(self, reason, measured, limit):
        if self._stop_failure_published:
            return
        self._stop_failure_published = True
        if not self._aborted:
            self._abort(reason, 'stop_verification', measured, limit)
            return
        self._publish_event(
            'STOP_VERIFICATION_FAILED',
            reason=reason,
            measured=measured,
            limit=limit,
        )
        self.get_logger().fatal(
            f'STOP VERIFICATION FAILED {reason}: {measured}'
        )

    def _check_stop_request_results(self, now):
        if self._stop_request_deadline is None or self._stop_request_reported:
            return
        if now < self._stop_request_deadline and any(
            value is None for value in self._stop_request_results.values()
        ):
            return
        failures = [
            name
            for name, value in self._stop_request_results.items()
            if value is not True
        ]
        self._stop_request_reported = True
        self._stop_requests_confirmed = not failures
        if failures:
            self._publish_event(
                'STOP_REQUEST_UNCONFIRMED',
                reason=self._abort_reason,
                failed_or_timed_out=failures,
            )
            self.get_logger().fatal(
                f'stop requests failed or timed out: {failures}'
            )
        else:
            self._publish_event(
                'STOP_REQUESTS_CONFIRMED',
                reason=self._abort_reason,
            )

    def _tick(self):
        now = time.monotonic()
        if self._shutdown_at is not None and now >= self._shutdown_at:
            self.get_logger().info('watchdog monitoring complete; exiting')
            rclpy.shutdown()
            return

        if now - self._last_lifecycle_poll >= self._lifecycle_poll:
            self._request_lifecycle_states(now)
        if now - self._last_endpoint_check >= self._lifecycle_poll:
            self._refresh_endpoint_state(now)

        if self._aborted:
            self._check_stop_request_results(now)
            self._monitor_stop_phase(now)
            return

        if not self._ready:
            readiness = self._readiness_snapshot(now)
            prerequisites_ready = all(
                readiness[key]
                for key in (
                    'clock_ready',
                    'odom_ready',
                    'lifecycle_ready',
                    'services_ready',
                    'publishers_ready',
                )
            )
            if prerequisites_ready:
                if self._readiness_since is None:
                    self._readiness_since = now
                stationary_ready = (
                    now - self._readiness_since >= self._stationary_ready
                )
            else:
                self._readiness_since = None
                stationary_ready = False
            if stationary_ready:
                self._ready = True
                self._publish_event(
                    'READY',
                    observed_stationary_sec=self._stationary_ready,
                    max_linear_velocity_mps=self._max_linear,
                    max_angular_velocity_radps=self._max_angular,
                    goal_timeout_sec=self._goal_timeout,
                )
                self.get_logger().info(
                    'READY: the watchdog may now monitor exactly one '
                    'NavigateToPose goal'
                )
            elif now - self._start_wall > self._initialization_timeout:
                self._abort(
                    'INITIALIZATION_TIMEOUT',
                    'watchdog',
                    {**readiness, 'stationary_ready': stationary_ready},
                    'all prerequisites plus five observed stationary seconds',
                )
            return

        if self._stop_phase_wall is not None:
            self._monitor_stop_phase(now)
            return

        readiness = self._readiness_snapshot(now)
        if not readiness['clock_ready']:
            self._abort(
                'SIMULATION_CLOCK_STALE',
                self._clock_topic,
                None if self._last_clock_wall is None
                else now - self._last_clock_wall,
                self._clock_stale,
            )
            return
        if not readiness['odom_ready']:
            self._abort(
                'ODOMETRY_STALE',
                'odometry',
                {
                    topic: self._last_odom_wall.get(topic)
                    for topic in self._odom_topics
                },
                self._odom_stale,
            )
            return
        if not readiness['lifecycle_ready']:
            self._abort(
                'LIFECYCLE_RESPONSE_STALE',
                'Nav2 lifecycle services',
                'inactive or stale',
                self._lifecycle_stale,
            )
            return
        if not readiness['services_ready']:
            self._abort(
                'ABORT_SERVICE_UNAVAILABLE',
                'Nav2 cancel/pause services',
                False,
                True,
            )
            return
        if not readiness['publishers_ready']:
            self._abort(
                'REQUIRED_PUBLISHER_MISSING',
                'ROS graph',
                readiness['missing_publishers'],
                'no missing publishers',
            )
            return

        if (
            self._goal_start_wall is not None
            and self._goal_terminal_wall is None
            and now - self._goal_start_wall >= self._goal_timeout
        ):
            self._abort(
                'GOAL_TIMEOUT',
                self._navigate_status_topic,
                now - self._goal_start_wall,
                self._goal_timeout,
            )

    def _abort(self, reason, source, measured, limit):
        if self._aborted:
            if self._stop_confirmed:
                now = time.monotonic()
                self._begin_stop_phase(now, restart=True)
                self._stop_failure_published = True
                self._publish_event(
                    'STOP_CONFIRMATION_REVOKED',
                    reason=reason,
                    source=source,
                    measured=measured,
                    limit=limit,
                    goal_id=self._goal_id,
                )
                self.get_logger().fatal(
                    'motion resumed after abort stop confirmation; '
                    'automatic exit canceled'
                )
            return
        now = time.monotonic()
        self._aborted = True
        self._abort_reason = reason
        self._abort_wall = now
        self._begin_stop_phase(now, restart=True)
        self._publish_event(
            'ABORT',
            reason=reason,
            source=source,
            measured=measured,
            limit=limit,
            goal_id=self._goal_id,
        )
        self.get_logger().fatal(
            f'ABORT {reason}: source={source}, measured={measured}, '
            f'limit={limit}'
        )

        self._stop_request_results = {}
        self._stop_requests_confirmed = None
        for action_name, client in self._cancel_clients.items():
            result_name = f'cancel:{action_name}'
            self._stop_request_results[result_name] = None
            if client.service_is_ready():
                future = client.call_async(CancelGoal.Request())
                future.add_done_callback(
                    partial(self._cancel_response, action_name, result_name)
                )
            else:
                self._stop_request_results[result_name] = False

        self._stop_request_results['lifecycle_pause'] = None
        if self._manage_client.service_is_ready():
            request = ManageLifecycleNodes.Request()
            request.command = ManageLifecycleNodes.Request.PAUSE
            future = self._manage_client.call_async(request)
            future.add_done_callback(self._manage_response)
        else:
            self._stop_request_results['lifecycle_pause'] = False
        self._stop_request_deadline = now + 1.0

    def _cancel_response(self, action_name, result_name, future):
        try:
            response = future.result()
            return_code = int(response.return_code)
            confirmed = return_code in {
                CancelGoal.Response.ERROR_NONE,
                CancelGoal.Response.ERROR_GOAL_TERMINATED,
            }
            self._stop_request_results[result_name] = confirmed
            self._publish_event(
                'CANCEL_RESPONSE',
                action=action_name,
                return_code=return_code,
                confirmed=confirmed,
            )
        except Exception as error:  # rclpy future failures are runtime-specific
            self._stop_request_results[result_name] = False
            self.get_logger().error(
                f'cancel request failed for {action_name}: {error}'
            )

    def _manage_response(self, future):
        try:
            response = future.result()
            confirmed = response is not None and bool(response.success)
            self._stop_request_results['lifecycle_pause'] = confirmed
            self._publish_event(
                'LIFECYCLE_PAUSE_RESPONSE',
                confirmed=confirmed,
            )
        except Exception as error:  # rclpy future failures are runtime-specific
            self._stop_request_results['lifecycle_pause'] = False
            self.get_logger().error(
                f'lifecycle pause request failed: {error}'
            )

    def _publish_event(self, state, **details):
        payload = {
            'state': state,
            'wall_monotonic_sec': time.monotonic(),
            **details,
        }
        message = String()
        message.data = json.dumps(payload, sort_keys=True, allow_nan=False)
        self._event_publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = None
    exit_code = 0
    try:
        node = FirstMotionWatchdog()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            if node._abort_reason is not None:
                exit_code = 42
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
