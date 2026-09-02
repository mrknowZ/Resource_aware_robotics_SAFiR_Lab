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
from dataclasses import dataclass
from enum import Enum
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
from rclpy.executors import ExternalShutdownException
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

TERMINAL_QUIESCENT_COMMAND_TOPICS = (
    '/j100_0000/cmd_vel_nav',
)

REQUIRED_LIFECYCLE_NODES = (
    'controller_server',
    'smoother_server',
    'planner_server',
    'behavior_server',
    'bt_navigator',
    'waypoint_follower',
    'velocity_smoother',
    'local_costmap/local_costmap',
    'global_costmap/global_costmap',
)


class LifecycleReadinessStatus(str, Enum):
    """Explicit state of one required lifecycle node."""

    UNKNOWN = 'UNKNOWN'
    DISCOVERING = 'DISCOVERING'
    INACTIVE = 'INACTIVE'
    ACTIVE = 'ACTIVE'
    ERROR = 'ERROR'


@dataclass
class LifecycleNodeReadiness:
    """Mutable query state for one lifecycle-managed Nav2 node."""

    node_name: str
    service_name: str
    client: object
    status: LifecycleReadinessStatus = LifecycleReadinessStatus.UNKNOWN
    future: object = None
    request_started_wall: float = None
    last_response_wall: float = None
    state_id: int = None
    attempts: int = 0
    service_seen: bool = False
    service_available: bool = False
    detail: str = 'not queried'


class LifecycleReadinessMonitor:
    """Deterministically query the exact lifecycle nodes required for motion."""

    def __init__(
        self,
        namespace,
        node_names,
        clients,
        start_wall,
        request_timeout_sec,
        stale_timeout_sec,
        initialization_timeout_sec,
    ):
        names = self.validate_node_names(node_names)
        if set(clients) != set(names):
            raise ValueError(
                'lifecycle client keys must match the required node names'
            )
        for name, value in (
            ('request_timeout_sec', request_timeout_sec),
            ('stale_timeout_sec', stale_timeout_sec),
            ('initialization_timeout_sec', initialization_timeout_sec),
        ):
            if value <= 0.0:
                raise ValueError(f'{name} must be positive')

        self.namespace = self.normalize_namespace(namespace)
        self.start_wall = start_wall
        self.request_timeout_sec = request_timeout_sec
        self.stale_timeout_sec = stale_timeout_sec
        self.initialization_timeout_sec = initialization_timeout_sec
        self.entries = {
            node_name: LifecycleNodeReadiness(
                node_name=node_name,
                service_name=self.resolve_service_name(
                    self.namespace,
                    node_name,
                ),
                client=clients[node_name],
            )
            for node_name in names
        }

    @staticmethod
    def normalize_namespace(namespace):
        """Return one canonical absolute ROS namespace."""
        if not isinstance(namespace, str) or not namespace.strip('/'):
            raise ValueError('lifecycle namespace must not be empty')
        stripped = namespace.strip('/')
        parts = stripped.split('/')
        if any(not part or part in {'.', '..'} for part in parts):
            raise ValueError(f'invalid lifecycle namespace: {namespace!r}')
        return '/' + '/'.join(parts)

    @staticmethod
    def validate_node_names(node_names):
        """Require the canonical nine nodes and exclude the manager process."""
        names = tuple(node_names)
        invalid = [
            name
            for name in names
            if (
                not isinstance(name, str)
                or not name
                or name != name.strip('/')
                or any(
                    not part or part in {'.', '..'}
                    for part in name.split('/')
                )
            )
        ]
        if invalid:
            raise ValueError(
                f'lifecycle node names must be canonical and relative: '
                f'{invalid}'
            )
        if len(names) != len(set(names)):
            raise ValueError('lifecycle node names must be unique')
        if set(names) != set(REQUIRED_LIFECYCLE_NODES):
            missing = sorted(set(REQUIRED_LIFECYCLE_NODES) - set(names))
            unexpected = sorted(set(names) - set(REQUIRED_LIFECYCLE_NODES))
            raise ValueError(
                'lifecycle nodes must match the validated set; '
                f'missing={missing}, unexpected={unexpected}'
            )
        return names

    @classmethod
    def resolve_service_name(cls, namespace, node_name):
        """Resolve a relative lifecycle node to its absolute GetState service."""
        canonical_namespace = cls.normalize_namespace(namespace)
        if (
            not isinstance(node_name, str)
            or not node_name
            or node_name != node_name.strip('/')
        ):
            raise ValueError(
                f'lifecycle node name must be relative: {node_name!r}'
            )
        parts = node_name.split('/')
        if any(not part or part in {'.', '..'} for part in parts):
            raise ValueError(f'invalid lifecycle node name: {node_name!r}')
        return f'{canonical_namespace}/{node_name}/get_state'

    def poll(self, now):
        """Advance every service query without blocking the ROS executor."""
        for entry in self.entries.values():
            self._poll_entry(entry, now)

    def _poll_entry(self, entry, now):
        future = entry.future
        if future is not None:
            if future.done():
                entry.future = None
                entry.request_started_wall = None
                self._consume_response(entry, future, now)
                return
            if future.cancelled():
                entry.future = None
                entry.request_started_wall = None
                self._mark_error(entry, 'GetState request was cancelled')
                return
            request_age = now - entry.request_started_wall
            if request_age >= self.request_timeout_sec:
                detach_error = None
                try:
                    entry.client.remove_pending_request(future)
                except Exception as error:
                    detach_error = str(error)
                try:
                    future.cancel()
                except Exception as error:
                    if detach_error is None:
                        detach_error = str(error)
                entry.future = None
                entry.request_started_wall = None
                detail = (
                    'GetState response timeout after '
                    f'{request_age:.3f} s; request detached for retry'
                )
                if detach_error is not None:
                    detail += f'; detach error: {detach_error}'
                self._mark_error(entry, detail)
                return
            if entry.last_response_wall is None:
                entry.status = LifecycleReadinessStatus.DISCOVERING
                entry.detail = (
                    f'GetState request pending for {request_age:.3f} s'
                )
            return

        entry.service_available = entry.client.service_is_ready()
        if not entry.service_available:
            if not self._has_fresh_active_response(entry, now):
                entry.status = LifecycleReadinessStatus.DISCOVERING
                entry.detail = 'GetState service not discovered yet'
            return

        entry.service_seen = True
        try:
            entry.future = entry.client.call_async(GetState.Request())
        except Exception as error:
            self._mark_error(
                entry,
                f'GetState request failed: {error}',
            )
            return
        entry.request_started_wall = now
        entry.attempts += 1
        if not self._has_fresh_active_response(entry, now):
            entry.status = LifecycleReadinessStatus.DISCOVERING
            entry.detail = f'GetState request {entry.attempts} pending'

    def _consume_response(self, entry, future, now):
        try:
            response = future.result()
            current_state = response.current_state
            state_id = int(current_state.id)
            state_label = str(current_state.label)
        except Exception as error:
            self._mark_error(
                entry,
                f'malformed or failed GetState response: {error}',
            )
            return

        entry.last_response_wall = now
        entry.state_id = state_id
        entry.detail = f'state={state_label!r} id={state_id}'
        if state_id == State.PRIMARY_STATE_ACTIVE:
            entry.status = LifecycleReadinessStatus.ACTIVE
        else:
            entry.status = LifecycleReadinessStatus.INACTIVE

    @staticmethod
    def _mark_error(entry, detail):
        entry.status = LifecycleReadinessStatus.ERROR
        entry.state_id = None
        entry.detail = detail

    def _has_fresh_active_response(self, entry, now):
        return (
            entry.status == LifecycleReadinessStatus.ACTIVE
            and entry.last_response_wall is not None
            and now - entry.last_response_wall <= self.stale_timeout_sec
        )

    def initialization_timed_out(self, now):
        """Use only monotonic wall time supplied by the caller."""
        return now - self.start_wall >= self.initialization_timeout_sec

    def snapshot(self, now):
        """Return a JSON-safe aggregate with exact per-node blockers."""
        nodes = {}
        blockers = []
        for entry in self.entries.values():
            status = entry.status
            detail = entry.detail
            response_age = None
            if entry.last_response_wall is not None:
                response_age = max(0.0, now - entry.last_response_wall)
            if (
                status == LifecycleReadinessStatus.ACTIVE
                and response_age is not None
                and response_age > self.stale_timeout_sec
            ):
                status = LifecycleReadinessStatus.DISCOVERING
                detail = (
                    f'last ACTIVE response stale by '
                    f'{response_age - self.stale_timeout_sec:.3f} s; '
                    f'{detail}'
                )
            node_state = {
                'service': entry.service_name,
                'status': status.value,
                'state_id': entry.state_id,
                'response_age_sec': response_age,
                'attempts': entry.attempts,
                'service_seen': entry.service_seen,
                'request_pending': entry.future is not None,
                'detail': detail,
            }
            nodes[entry.node_name] = node_state
            if status != LifecycleReadinessStatus.ACTIVE:
                blockers.append(
                    {
                        'node': entry.node_name,
                        **node_state,
                    }
                )
        return {
            'ready': not blockers,
            'namespace': self.namespace,
            'timed_out': self.initialization_timed_out(now),
            'nodes': nodes,
            'blockers': blockers,
        }

    @staticmethod
    def format_blockers(snapshot):
        """Format exact lifecycle blockers for transition-only logging."""
        return '; '.join(
            f"{item['node']}={item['status']} "
            f"({item['service']}: {item['detail']})"
            for item in snapshot['blockers']
        )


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


def capture_terminal_quiescence_evidence(
    *,
    stop_wall,
    goal_start_wall,
    goal_terminal_wall,
    aborted,
    command_timeout,
    zero_epsilon,
    terminal_quiescent_topics,
    latest_velocity,
):
    """Snapshot the exact upstream zero available at the terminal epoch."""
    normal_terminal_stop = (
        not aborted
        and goal_start_wall is not None
        and goal_terminal_wall is not None
        and goal_terminal_wall == stop_wall
    )
    evidence = {}
    for topic in terminal_quiescent_topics:
        value = latest_velocity.get(topic)
        evidence[topic] = (
            normal_terminal_stop
            and value is not None
            and value[0] <= zero_epsilon
            and value[1] <= zero_epsilon
            and value[2] >= goal_start_wall
            and value[2] < stop_wall
            and stop_wall - value[2] <= command_timeout
        )
    return evidence


def update_stop_command_evidence(
    *,
    source,
    linear,
    angular,
    now,
    stop_wall,
    command_timeout,
    zero_epsilon,
    normal_terminal_stop,
    terminal_quiescent_topics,
    zero_by_deadline,
    nonzero_after_qualified_zero,
):
    """Advance one command stage's stop-convergence evidence.

    The upstream controller intent is already qualified when its approved
    terminal snapshot contains a recent zero.  Downstream stages may carry a
    bounded command while the smoother/controller drain, but each must reach
    its first zero by the existing deadline.  Any nonzero after either kind of
    qualifying zero is a fail-safe reactivation and remains latched.
    """
    is_zero = linear <= zero_epsilon and angular <= zero_epsilon
    zero_seen = bool(zero_by_deadline.get(source, False))
    reactivated = bool(
        nonzero_after_qualified_zero.get(source, False)
    )
    strict_terminal_source = (
        normal_terminal_stop
        and source in terminal_quiescent_topics
    )
    within_deadline = (
        0.0 <= now - stop_wall <= command_timeout
    )

    if is_zero and within_deadline:
        zero_seen = True
    elif not is_zero and (strict_terminal_source or zero_seen):
        reactivated = True

    return zero_seen, reactivated


def evaluate_stop_commands(
    *,
    now,
    stop_wall,
    goal_start_wall,
    goal_terminal_wall,
    aborted,
    command_timeout,
    zero_epsilon,
    required_topics,
    terminal_quiescent_topics,
    terminal_quiescence_at_stop,
    required_publisher_topics,
    latest_velocity,
    zero_by_deadline,
    nonzero_after_qualified_zero,
    publishers_present,
):
    """Evaluate command-stop evidence without changing watchdog state.

    A normal action terminal may arrive just after controller_server emits its
    final zero.  Only the explicitly approved, non-actuating upstream source
    may therefore qualify from a recent pre-terminal zero.  Every downstream
    stage still needs an explicit post-terminal zero by the existing deadline.
    """
    normal_terminal_stop = (
        not aborted
        and goal_start_wall is not None
        and goal_terminal_wall is not None
        and goal_terminal_wall == stop_wall
    )
    elapsed = now - stop_wall
    command_state = {}
    commands_stopped = True
    nonzero_topics = []
    stale_topics = []

    for topic in required_topics:
        value = latest_velocity.get(topic)
        publisher_required = topic in required_publisher_topics
        publisher_present = bool(publishers_present.get(topic, False))
        sample_zero = (
            value is not None
            and value[0] <= zero_epsilon
            and value[1] <= zero_epsilon
        )
        post_stop_message = (
            value is not None and value[2] >= stop_wall
        )
        no_later_nonzero = not nonzero_after_qualified_zero.get(
            topic,
            False,
        )
        if not no_later_nonzero:
            nonzero_topics.append(topic)

        sample_fresh = (
            value is not None
            and 0.0 <= now - value[2] <= command_timeout
        )

        normal_terminal_snapshot_required = (
            normal_terminal_stop
            and topic in terminal_quiescent_topics
        )
        fresh_post_stop_zero = (
            not normal_terminal_snapshot_required
            and sample_zero
            and post_stop_message
            and sample_fresh
            and zero_by_deadline.get(topic, False)
            and no_later_nonzero
            and (publisher_present or not publisher_required)
        )
        stale_post_stop_zero = (
            not normal_terminal_snapshot_required
            and sample_zero
            and post_stop_message
            and zero_by_deadline.get(topic, False)
            and no_later_nonzero
            and not sample_fresh
        )
        if stale_post_stop_zero:
            stale_topics.append(topic)
        terminal_quiescence = (
            normal_terminal_stop
            and topic in terminal_quiescent_topics
            and terminal_quiescence_at_stop.get(topic, False)
            and publisher_present
            and sample_zero
            and no_later_nonzero
        )
        inactive_optional_path = (
            not publisher_required
            and not publisher_present
            and no_later_nonzero
            and (
                value is None
                or (sample_zero and value[2] < stop_wall)
            )
        )
        valid = (
            fresh_post_stop_zero
            or terminal_quiescence
            or inactive_optional_path
        )
        command_state[topic] = {
            'linear': None if value is None else value[0],
            'angular': None if value is None else value[1],
            'post_stop_message': post_stop_message,
            'sample_fresh': sample_fresh,
            'zero_seen_by_deadline': zero_by_deadline.get(topic, False),
            'publishers_present': publisher_present,
            'publisher_required': publisher_required,
            'nonzero_after_qualified_zero': not no_later_nonzero,
            'fresh_post_stop_zero': fresh_post_stop_zero,
            'stale_post_stop_zero': stale_post_stop_zero,
            'terminal_quiescence_allowed': (
                topic in terminal_quiescent_topics
            ),
            'terminal_quiescence_observed_at_stop': (
                terminal_quiescence_at_stop.get(topic, False)
            ),
            'terminal_quiescence_qualified': terminal_quiescence,
            'inactive_optional_path': inactive_optional_path,
            'valid': valid,
        }
        commands_stopped = commands_stopped and valid

    return {
        'confirmed': commands_stopped,
        'timed_out': (
            not commands_stopped and elapsed >= command_timeout
        ),
        'nonzero_topics': nonzero_topics,
        'stale_topics': stale_topics,
        'topics': command_state,
    }


def evaluate_stop_odometry(
    *,
    now,
    stop_wall,
    odom_topics,
    latest_velocity,
    last_odom_wall,
    settled_since,
    stale_timeout,
    settle_timeout,
    stationary_hold,
):
    """Evaluate fresh, dual-odometry stationary evidence deterministically."""
    elapsed = now - stop_wall
    topic_state = {}
    stale_topics = []
    all_settled = True
    all_held = True
    settle_deadline_missed = False

    for topic in odom_topics:
        last_sample = last_odom_wall.get(topic)
        settled_wall = settled_since.get(topic)
        fresh = (
            last_sample is not None
            and 0.0 <= now - last_sample <= stale_timeout
        )
        if not fresh:
            stale_topics.append(topic)
        currently_settled = settled_wall is not None and fresh
        held = (
            currently_settled
            and now - settled_wall >= stationary_hold
        )
        settled_by_deadline = (
            settled_wall is not None
            and 0.0 <= settled_wall - stop_wall <= settle_timeout
        )
        if not settled_by_deadline:
            settle_deadline_missed = True
        topic_state[topic] = {
            'latest_velocity': latest_velocity.get(topic),
            'last_sample_wall': last_sample,
            'settled_since_wall': settled_wall,
            'fresh': fresh,
            'currently_settled': currently_settled,
            'stationary_hold_complete': held,
            'settled_by_deadline': settled_by_deadline,
        }
        all_settled = all_settled and currently_settled
        all_held = all_held and held

    return {
        'confirmed': (
            all_settled and all_held and not settle_deadline_missed
        ),
        'stale_topics': stale_topics,
        'settle_timed_out': (
            elapsed >= settle_timeout and settle_deadline_missed
        ),
        'topics': topic_state,
    }


class FirstMotionWatchdog(Node):
    """Observe the approved first-motion envelope and request a safe abort."""

    def __init__(self):
        super().__init__('first_motion_watchdog')
        self._watchdog_destroy_started = False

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
        self._terminal_quiescent_command_topics = list(
            self._parameter(
                'terminal_quiescent_command_topics',
                list(TERMINAL_QUIESCENT_COMMAND_TOPICS),
            )
        )
        lifecycle_nodes = list(
            self._parameter(
                'lifecycle_nodes',
                list(REQUIRED_LIFECYCLE_NODES),
            )
        )

        self._validate_configuration(lifecycle_nodes)

        self._last_lifecycle_poll = 0.0
        self._last_lifecycle_blockers = None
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
        self._command_nonzero_after_qualified_zero = {}
        self._terminal_quiescence_at_stop = {}
        self._last_command_stop_evaluation = None
        self._last_odometry_stop_evaluation = None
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

        clock_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.create_subscription(
            ClockMessage,
            self._clock_topic,
            self._clock_callback,
            clock_qos,
        )
        for topic in self._odom_topics:
            self.create_subscription(
                Odometry,
                topic,
                partial(self._odom_callback, topic),
                qos_profile_sensor_data,
            )
        for topic in self._twist_topics:
            self.create_subscription(
                Twist,
                topic,
                partial(self._twist_callback, topic),
                qos_profile_sensor_data,
            )
        for topic in self._twist_stamped_topics:
            self.create_subscription(
                TwistStamped,
                topic,
                partial(self._twist_stamped_callback, topic),
                qos_profile_sensor_data,
            )
        self.create_subscription(
            GoalStatusArray,
            self._navigate_status_topic,
            self._goal_status_callback,
            qos_profile_action_status_default,
        )
        self.create_subscription(
            GoalStatusArray,
            self._navigate_through_status_topic,
            self._through_goal_status_callback,
            qos_profile_action_status_default,
        )

        lifecycle_namespace = LifecycleReadinessMonitor.normalize_namespace(
            self.get_namespace()
        )
        if lifecycle_namespace != '/j100_0000':
            raise ValueError(
                'first-motion lifecycle monitoring requires namespace '
                '/j100_0000'
            )
        lifecycle_clients = {
            node_name: self.create_client(
                GetState,
                LifecycleReadinessMonitor.resolve_service_name(
                    lifecycle_namespace,
                    node_name,
                ),
            )
            for node_name in lifecycle_nodes
        }
        self._start_wall = time.monotonic()
        self._lifecycle_monitor = LifecycleReadinessMonitor(
            namespace=lifecycle_namespace,
            node_names=lifecycle_nodes,
            clients=lifecycle_clients,
            start_wall=self._start_wall,
            request_timeout_sec=self._lifecycle_stale,
            stale_timeout_sec=self._lifecycle_stale,
            initialization_timeout_sec=self._initialization_timeout,
        )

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

    def destroy_node(self):
        """Destroy the watchdog and its rclpy-owned entities at most once."""
        if self._watchdog_destroy_started:
            return
        self._watchdog_destroy_started = True
        super().destroy_node()

    def _parameter(self, name, default):
        return self.declare_parameter(name, default).value

    def _validate_configuration(self, lifecycle_nodes):
        positive = {
            'max_linear_velocity_mps': self._max_linear,
            'max_angular_velocity_radps': self._max_angular,
            'goal_timeout_sec': self._goal_timeout,
            'stationary_ready_sec': self._stationary_ready,
            'lifecycle_poll_sec': self._lifecycle_poll,
            'lifecycle_stale_sec': self._lifecycle_stale,
            'initialization_timeout_sec': self._initialization_timeout,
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
        LifecycleReadinessMonitor.validate_node_names(lifecycle_nodes)
        monitored_topics = set(
            self._twist_topics + self._twist_stamped_topics
        )
        if not set(self._required_stop_command_topics).issubset(
            monitored_topics
        ):
            raise ValueError('stop-command topics must also be monitored')
        if (
            tuple(self._terminal_quiescent_command_topics)
            != TERMINAL_QUIESCENT_COMMAND_TOPICS
        ):
            raise ValueError(
                'only /j100_0000/cmd_vel_nav may qualify as a '
                'terminal-quiescent command source'
            )
        if not set(self._terminal_quiescent_command_topics).issubset(
            self._required_stop_command_topics
        ):
            raise ValueError(
                'terminal-quiescent command topics must remain required '
                'stop-command topics'
            )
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
            (
                self._command_zero_by_deadline[source],
                self._command_nonzero_after_qualified_zero[source],
            ) = update_stop_command_evidence(
                source=source,
                linear=linear,
                angular=angular,
                now=now,
                stop_wall=self._stop_phase_wall,
                command_timeout=self._post_goal_command_stop_timeout,
                zero_epsilon=self._pre_goal_command_epsilon,
                normal_terminal_stop=(
                    not self._aborted
                    and self._goal_start_wall is not None
                    and self._goal_terminal_wall
                    == self._stop_phase_wall
                ),
                terminal_quiescent_topics=(
                    self._terminal_quiescent_command_topics
                ),
                zero_by_deadline=self._command_zero_by_deadline,
                nonzero_after_qualified_zero=(
                    self._command_nonzero_after_qualified_zero
                ),
            )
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
        self._command_nonzero_after_qualified_zero = {
            topic: False for topic in self._required_stop_command_topics
        }
        self._terminal_quiescence_at_stop = (
            capture_terminal_quiescence_evidence(
                stop_wall=now,
                goal_start_wall=self._goal_start_wall,
                goal_terminal_wall=self._goal_terminal_wall,
                aborted=self._aborted,
                command_timeout=self._post_goal_command_stop_timeout,
                zero_epsilon=self._pre_goal_command_epsilon,
                terminal_quiescent_topics=(
                    self._terminal_quiescent_command_topics
                ),
                latest_velocity=self._latest_velocity,
            )
        )
        self._last_command_stop_evaluation = None
        self._last_odometry_stop_evaluation = None

    def _request_lifecycle_states(self, now):
        self._lifecycle_monitor.poll(now)
        snapshot = self._lifecycle_monitor.snapshot(now)
        fingerprint = tuple(
            (
                item['node'],
                item['status'],
                item['detail'],
            )
            for item in snapshot['blockers']
        )
        if fingerprint != self._last_lifecycle_blockers:
            self._last_lifecycle_blockers = fingerprint
            if snapshot['blockers']:
                self.get_logger().info(
                    'Lifecycle readiness waiting: '
                    + LifecycleReadinessMonitor.format_blockers(snapshot)
                )
            else:
                self.get_logger().info(
                    'Lifecycle readiness: all nine required nodes ACTIVE'
                )
        self._last_lifecycle_poll = now

    def _refresh_endpoint_state(self, now):
        self._missing_publishers = [
            topic
            for topic in self._required_publisher_topics
            if not self.get_publishers_info_by_topic(topic)
        ]
        self._last_endpoint_check = now

    def _readiness_snapshot(self, now):
        lifecycle = self._lifecycle_monitor.snapshot(now)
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
            'lifecycle_ready': lifecycle['ready'],
            'lifecycle': lifecycle,
            'services_ready': services_ready,
            'publishers_ready': publishers_ready,
            'missing_publishers': self._missing_publishers,
        }

    def _monitor_stop_phase(self, now):
        if self._stop_phase_wall is None or self._stop_confirmed:
            return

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

        publishers_present = {
            topic: bool(self.get_publishers_info_by_topic(topic))
            for topic in self._required_stop_command_topics
        }
        command_evaluation = evaluate_stop_commands(
            now=now,
            stop_wall=self._stop_phase_wall,
            goal_start_wall=self._goal_start_wall,
            goal_terminal_wall=self._goal_terminal_wall,
            aborted=self._aborted,
            command_timeout=self._post_goal_command_stop_timeout,
            zero_epsilon=self._pre_goal_command_epsilon,
            required_topics=self._required_stop_command_topics,
            terminal_quiescent_topics=(
                self._terminal_quiescent_command_topics
            ),
            terminal_quiescence_at_stop=(
                self._terminal_quiescence_at_stop
            ),
            required_publisher_topics=self._required_publisher_topics,
            latest_velocity=self._latest_velocity,
            zero_by_deadline=self._command_zero_by_deadline,
            nonzero_after_qualified_zero=(
                self._command_nonzero_after_qualified_zero
            ),
            publishers_present=publishers_present,
        )
        self._last_command_stop_evaluation = command_evaluation
        self._command_stop_confirmed = command_evaluation['confirmed']
        if (
            command_evaluation['nonzero_topics']
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'POST_STOP_NONZERO_COMMAND',
                command_evaluation['topics'],
                'no upstream command after its terminal zero and no '
                'downstream reactivation after a qualifying zero',
            )
            return
        if (
            command_evaluation['stale_topics']
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'POST_STOP_COMMAND_STALE',
                command_evaluation['topics'],
                {
                    'required_topics': (
                        self._required_stop_command_topics
                    ),
                    'freshness_sec': (
                        self._post_goal_command_stop_timeout
                    ),
                },
            )
            return
        if (
            command_evaluation['timed_out']
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'COMMAND_STOP_TIMEOUT',
                command_evaluation['topics'],
                'recent terminal-quiescent zero only on cmd_vel_nav; fresh '
                'post-stop zero on every active downstream command stage '
                f'within {self._post_goal_command_stop_timeout} s',
            )
            return

        odometry_evaluation = evaluate_stop_odometry(
            now=now,
            stop_wall=self._stop_phase_wall,
            odom_topics=self._odom_topics,
            latest_velocity=self._latest_velocity,
            last_odom_wall=self._last_odom_wall,
            settled_since=self._odom_settled_since,
            stale_timeout=self._odom_stale,
            settle_timeout=self._post_goal_settle_timeout,
            stationary_hold=self._post_goal_stationary_hold,
        )
        self._last_odometry_stop_evaluation = odometry_evaluation
        if (
            odometry_evaluation['stale_topics']
            and not self._stop_failure_published
        ):
            for topic in odometry_evaluation['stale_topics']:
                # A stale interval breaks the continuous stationary hold.
                self._odom_settled_since[topic] = None
            self._stop_failure(
                'POST_STOP_ODOMETRY_STALE',
                odometry_evaluation['topics'],
                {
                    'required_topics': self._odom_topics,
                    'freshness_sec': self._odom_stale,
                },
            )
            return
        if (
            odometry_evaluation['settle_timed_out']
            and not self._stop_failure_published
        ):
            self._stop_failure(
                'ODOMETRY_SETTLE_TIMEOUT',
                odometry_evaluation['topics'],
                {
                    'linear': self._post_goal_linear,
                    'angular': self._post_goal_angular,
                    'settle_within_sec': self._post_goal_settle_timeout,
                },
            )
            return

        odom_held = odometry_evaluation['confirmed']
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
                command_evidence=command_evaluation['topics'],
                odometry_evidence=odometry_evaluation['topics'],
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
            initialization_expired = (
                self._lifecycle_monitor.initialization_timed_out(now)
            )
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
            elif initialization_expired:
                self._abort(
                    'INITIALIZATION_TIMEOUT',
                    'watchdog',
                    {**readiness, 'stationary_ready': stationary_ready},
                    'all prerequisites plus five observed stationary seconds '
                    'before the 20-second monotonic deadline',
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
            blockers = readiness['lifecycle']['blockers']
            inactive = next(
                (
                    item
                    for item in blockers
                    if item['status']
                    == LifecycleReadinessStatus.INACTIVE.value
                ),
                None,
            )
            if inactive is not None:
                self._abort(
                    'LIFECYCLE_NOT_ACTIVE',
                    inactive['service'],
                    inactive,
                    {
                        'required_status': (
                            LifecycleReadinessStatus.ACTIVE.value
                        ),
                        'required_state_id': State.PRIMARY_STATE_ACTIVE,
                    },
                )
            else:
                self._abort(
                    'LIFECYCLE_RESPONSE_STALE',
                    'Nav2 lifecycle services',
                    blockers,
                    {
                        'required_status': (
                            LifecycleReadinessStatus.ACTIVE.value
                        ),
                        'freshness_sec': self._lifecycle_stale,
                    },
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
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        try:
            if node is not None:
                if node._abort_reason is not None:
                    exit_code = 42
                node.destroy_node()
        finally:
            rclpy.try_shutdown()
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
