import importlib.util
import os
from collections import Counter
from pathlib import Path
import tempfile
from unittest.mock import patch

import pytest
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


os.environ['ROS_LOCALHOST_ONLY'] = '1'
os.environ['ROS_DOMAIN_ID'] = '231'
TEST_LOG_DIRECTORY = tempfile.TemporaryDirectory(
    prefix='safir_watchdog_cleanup_'
)
os.environ.setdefault('ROS_LOG_DIR', TEST_LOG_DIRECTORY.name)

WATCHDOG_PATH = (
    Path(__file__).resolve().parents[1]
    / 'scripts'
    / 'j100_first_motion_watchdog.py'
)
SPEC = importlib.util.spec_from_file_location(
    'j100_first_motion_watchdog', WATCHDOG_PATH
)
WATCHDOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WATCHDOG)


@pytest.fixture
def watchdog_node():
    node = None
    try:
        rclpy.init(
            args=[
                '--ros-args',
                '-r',
                '__ns:=/j100_0000',
                '-p',
                'use_sim_time:=true',
            ]
        )
        node = WATCHDOG.FirstMotionWatchdog()
        yield node
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()


def test_subscription_ownership_and_normal_cleanup(watchdog_node):
    subscriptions = list(watchdog_node.subscriptions)

    assert len(subscriptions) == len({id(item) for item in subscriptions})
    assert watchdog_node._time_source._clock_sub in subscriptions

    topic_counts = Counter(item.topic_name for item in subscriptions)
    assert topic_counts['/clock'] == 2
    for topic in (
        '/j100_0000/platform/odom',
        '/j100_0000/platform/odom/filtered',
        '/j100_0000/cmd_vel_nav',
        '/j100_0000/cmd_vel',
        '/j100_0000/platform/cmd_vel_unstamped',
        '/j100_0000/platform/cmd_vel',
        '/j100_0000/platform_velocity_controller/cmd_vel_out',
        '/j100_0000/navigate_to_pose/_action/status',
        '/j100_0000/navigate_through_poses/_action/status',
    ):
        assert topic_counts[topic] == 1

    watchdog_node.destroy_node()


def test_cleanup_called_twice_destroys_base_node_once(watchdog_node):
    base_destroy_calls = []
    original_destroy_node = Node.destroy_node

    def counted_destroy_node(node):
        base_destroy_calls.append(node)
        return original_destroy_node(node)

    with patch.object(Node, 'destroy_node', new=counted_destroy_node):
        watchdog_node.destroy_node()
        watchdog_node.destroy_node()

    assert base_destroy_calls == [watchdog_node]


def test_sigint_style_cleanup_path():
    class FakeWatchdog:
        _abort_reason = None

        def __init__(self):
            self.destroy_calls = 0

        def destroy_node(self):
            self.destroy_calls += 1

    node = FakeWatchdog()
    with (
        patch.object(WATCHDOG.rclpy, 'init') as init,
        patch.object(WATCHDOG, 'FirstMotionWatchdog', return_value=node),
        patch.object(
            WATCHDOG.rclpy, 'spin', side_effect=KeyboardInterrupt
        ),
        patch.object(WATCHDOG.rclpy, 'try_shutdown') as try_shutdown,
    ):
        assert WATCHDOG.main() == 0

    init.assert_called_once_with(args=None)
    assert node.destroy_calls == 1
    try_shutdown.assert_called_once_with()


def test_external_sigint_cleanup_uses_idempotent_context_shutdown():
    class FakeWatchdog:
        _abort_reason = None

        def __init__(self):
            self.destroy_calls = 0

        def destroy_node(self):
            self.destroy_calls += 1

    node = FakeWatchdog()
    with (
        patch.object(WATCHDOG.rclpy, 'init'),
        patch.object(WATCHDOG, 'FirstMotionWatchdog', return_value=node),
        patch.object(
            WATCHDOG.rclpy,
            'spin',
            side_effect=ExternalShutdownException,
        ),
        patch.object(WATCHDOG.rclpy, 'try_shutdown') as try_shutdown,
    ):
        assert WATCHDOG.main() == 0

    assert node.destroy_calls == 1
    try_shutdown.assert_called_once_with()


def test_node_cleanup_after_context_shutdown(watchdog_node):
    rclpy.try_shutdown()
    watchdog_node.destroy_node()
    watchdog_node.destroy_node()


def test_node_destruction_after_subscription_cleanup(watchdog_node):
    time_source_subscription = watchdog_node._time_source._clock_sub
    application_subscription = next(
        item
        for item in watchdog_node.subscriptions
        if item is not time_source_subscription
    )

    assert watchdog_node.destroy_subscription(application_subscription)
    watchdog_node.destroy_node()
    watchdog_node.destroy_node()
