import ast
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import pytest


WATCHDOG_PATH = (
    Path(__file__).resolve().parents[1]
    / 'scripts'
    / 'j100_first_motion_watchdog.py'
)
SPEC = importlib.util.spec_from_file_location(
    'j100_first_motion_watchdog_stop_test',
    WATCHDOG_PATH,
)
WATCHDOG = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = WATCHDOG
SPEC.loader.exec_module(WATCHDOG)

UPSTREAM = '/j100_0000/cmd_vel_nav'
SMOOTHED = '/j100_0000/cmd_vel'
MUXED = '/j100_0000/platform/cmd_vel_unstamped'
OPTIONAL_DIRECT = '/j100_0000/platform/cmd_vel'
CONTROLLER = '/j100_0000/platform_velocity_controller/cmd_vel_out'
COMMAND_TOPICS = (
    UPSTREAM,
    SMOOTHED,
    MUXED,
    OPTIONAL_DIRECT,
    CONTROLLER,
)
REQUIRED_PUBLISHERS = (
    UPSTREAM,
    SMOOTHED,
    MUXED,
    CONTROLLER,
)
RAW_ODOM = '/j100_0000/platform/odom'
FILTERED_ODOM = '/j100_0000/platform/odom/filtered'
ODOM_TOPICS = (RAW_ODOM, FILTERED_ODOM)


def command_evidence(**overrides):
    stop_wall = overrides.pop('stop_wall', 100.0)
    latest_velocity = {
        # r01's final upstream zero preceded terminal status by 0.039 s.
        UPSTREAM: (0.0, 0.0, stop_wall - 0.039),
        SMOOTHED: (0.0, 0.0, stop_wall + 0.10),
        MUXED: (0.0, 0.0, stop_wall + 0.10),
        CONTROLLER: (0.0, 0.0, stop_wall + 0.10),
    }
    latest_velocity.update(overrides.pop('latest_velocity', {}))
    zero_by_deadline = {
        topic: topic in {SMOOTHED, MUXED, CONTROLLER}
        for topic in COMMAND_TOPICS
    }
    zero_by_deadline.update(overrides.pop('zero_by_deadline', {}))
    nonzero_after_stop = {
        topic: False for topic in COMMAND_TOPICS
    }
    nonzero_after_stop.update(
        overrides.pop('nonzero_after_stop', {})
    )
    publishers_present = {
        topic: topic in REQUIRED_PUBLISHERS
        for topic in COMMAND_TOPICS
    }
    publishers_present.update(overrides.pop('publishers_present', {}))
    goal_start_wall = overrides.get('goal_start_wall', stop_wall - 10.0)
    goal_terminal_wall = overrides.get('goal_terminal_wall', stop_wall)
    aborted = overrides.get('aborted', False)
    terminal_quiescence_at_stop = overrides.pop(
        'terminal_quiescence_at_stop',
        WATCHDOG.capture_terminal_quiescence_evidence(
            stop_wall=stop_wall,
            goal_start_wall=goal_start_wall,
            goal_terminal_wall=goal_terminal_wall,
            aborted=aborted,
            command_timeout=1.0,
            zero_epsilon=0.001,
            terminal_quiescent_topics=(UPSTREAM,),
            latest_velocity=latest_velocity,
        ),
    )
    arguments = {
        'now': stop_wall + 1.0,
        'stop_wall': stop_wall,
        'goal_start_wall': goal_start_wall,
        'goal_terminal_wall': goal_terminal_wall,
        'aborted': aborted,
        'command_timeout': 1.0,
        'zero_epsilon': 0.001,
        'required_topics': COMMAND_TOPICS,
        'terminal_quiescent_topics': (UPSTREAM,),
        'terminal_quiescence_at_stop': terminal_quiescence_at_stop,
        'required_publisher_topics': REQUIRED_PUBLISHERS,
        'latest_velocity': latest_velocity,
        'zero_by_deadline': zero_by_deadline,
        'nonzero_after_stop': nonzero_after_stop,
        'publishers_present': publishers_present,
    }
    arguments.update(overrides)
    return WATCHDOG.evaluate_stop_commands(**arguments)


def odometry_evidence(**overrides):
    stop_wall = overrides.pop('stop_wall', 100.0)
    now = overrides.pop('now', stop_wall + 2.2)
    latest_velocity = {
        topic: (0.0, 0.0, now) for topic in ODOM_TOPICS
    }
    latest_velocity.update(overrides.pop('latest_velocity', {}))
    last_odom_wall = {topic: now for topic in ODOM_TOPICS}
    last_odom_wall.update(overrides.pop('last_odom_wall', {}))
    settled_since = {
        topic: stop_wall + 0.1 for topic in ODOM_TOPICS
    }
    settled_since.update(overrides.pop('settled_since', {}))
    arguments = {
        'now': now,
        'stop_wall': stop_wall,
        'odom_topics': ODOM_TOPICS,
        'latest_velocity': latest_velocity,
        'last_odom_wall': last_odom_wall,
        'settled_since': settled_since,
        'stale_timeout': 1.0,
        'settle_timeout': 2.0,
        'stationary_hold': 2.0,
    }
    arguments.update(overrides)
    return WATCHDOG.evaluate_stop_odometry(**arguments)


def test_r01_upstream_silence_is_correlated_not_treated_as_stop_alone():
    result = command_evidence()

    assert result['confirmed']
    upstream = result['topics'][UPSTREAM]
    assert not upstream['post_stop_message']
    assert upstream['terminal_quiescence_qualified']
    assert all(
        result['topics'][topic]['fresh_post_stop_zero']
        for topic in (SMOOTHED, MUXED, CONTROLLER)
    )


@pytest.mark.parametrize(
    'upstream_value',
    [
        None,
        (0.0, 0.0, 98.999),
        (0.0, 0.0, 89.999),
        (0.01, 0.0, 99.75),
    ],
)
def test_unsafe_upstream_silence_times_out(upstream_value):
    latest = {UPSTREAM: upstream_value}
    if upstream_value is None:
        latest = {UPSTREAM: None}
    result = command_evidence(latest_velocity=latest)

    assert not result['confirmed']
    assert result['timed_out']
    assert not result['topics'][UPSTREAM][
        'terminal_quiescence_qualified'
    ]


def test_upstream_quiescence_is_never_allowed_during_abort_stop():
    result = command_evidence(aborted=True)

    assert not result['confirmed']
    assert result['timed_out']
    assert not result['topics'][UPSTREAM][
        'terminal_quiescence_qualified'
    ]


@pytest.mark.parametrize('aborted, expected', [(False, True), (True, False)])
def test_stop_phase_snapshots_quiescence_only_for_normal_terminal(
    aborted,
    expected,
):
    harness = SimpleNamespace(
        _stop_phase_wall=None,
        _stop_confirmed=False,
        _shutdown_at=None,
        _command_stop_confirmed=False,
        _odom_topics=list(ODOM_TOPICS),
        _required_stop_command_topics=list(COMMAND_TOPICS),
        _terminal_quiescent_command_topics=[UPSTREAM],
        _goal_start_wall=90.0,
        _goal_terminal_wall=100.0,
        _aborted=aborted,
        _post_goal_command_stop_timeout=1.0,
        _pre_goal_command_epsilon=0.001,
        _latest_velocity={UPSTREAM: (0.0, 0.0, 99.961)},
        _last_command_stop_evaluation=None,
        _last_odometry_stop_evaluation=None,
    )

    WATCHDOG.FirstMotionWatchdog._begin_stop_phase(harness, 100.0)

    assert harness._terminal_quiescence_at_stop[UPSTREAM] is expected
    assert all(
        not value for value in harness._command_nonzero_after_stop.values()
    )


@pytest.mark.parametrize('topic', [UPSTREAM, SMOOTHED, MUXED, CONTROLLER])
def test_any_later_nonzero_command_invalidates_stop(topic):
    result = command_evidence(nonzero_after_stop={topic: True})

    assert not result['confirmed']
    assert topic in result['nonzero_topics']
    assert not result['topics'][topic]['valid']


@pytest.mark.parametrize('topic', [SMOOTHED, MUXED, CONTROLLER])
def test_downstream_preterminal_zero_is_not_accepted(topic):
    result = command_evidence(
        latest_velocity={topic: (0.0, 0.0, 99.9)},
        zero_by_deadline={topic: False},
    )

    assert not result['confirmed']
    assert result['timed_out']
    assert not result['topics'][topic]['terminal_quiescence_allowed']


@pytest.mark.parametrize(
    'sample_offset, zero_seen, expected',
    [
        (0.999, True, True),
        (1.000, True, True),
        (1.001, False, False),
    ],
)
def test_downstream_zero_deadline_boundary(
    sample_offset,
    zero_seen,
    expected,
):
    result = command_evidence(
        now=101.001,
        latest_velocity={SMOOTHED: (0.0, 0.0, 100.0 + sample_offset)},
        zero_by_deadline={SMOOTHED: zero_seen},
    )

    assert result['topics'][SMOOTHED]['valid'] is expected
    assert result['confirmed'] is expected


def test_later_continuous_zero_preserves_on_time_zero_evidence():
    result = command_evidence(
        now=102.2,
        latest_velocity={
            SMOOTHED: (0.0, 0.0, 102.2),
            MUXED: (0.0, 0.0, 102.2),
            CONTROLLER: (0.0, 0.0, 102.2),
        },
    )

    assert result['confirmed']
    assert all(
        result['topics'][topic]['fresh_post_stop_zero']
        for topic in (SMOOTHED, MUXED, CONTROLLER)
    )


def test_late_upstream_zero_does_not_erase_quiescence_snapshot():
    result = command_evidence(
        now=102.2,
        latest_velocity={UPSTREAM: (0.0, 0.0, 102.2)},
        terminal_quiescence_at_stop={UPSTREAM: True},
    )

    assert result['confirmed']
    assert result['topics'][UPSTREAM][
        'terminal_quiescence_observed_at_stop'
    ]
    assert result['topics'][UPSTREAM][
        'terminal_quiescence_qualified'
    ]


def test_optional_direct_path_absent_with_no_sample_is_safe_inactive():
    result = command_evidence()

    assert result['confirmed']
    assert result['topics'][OPTIONAL_DIRECT]['inactive_optional_path']


def test_optional_direct_path_with_publisher_requires_fresh_zero():
    result = command_evidence(
        publishers_present={OPTIONAL_DIRECT: True},
    )

    assert not result['confirmed']
    assert result['timed_out']


def test_optional_direct_path_retained_nonzero_cannot_fail_open():
    result = command_evidence(
        latest_velocity={OPTIONAL_DIRECT: (0.1, 0.0, 99.5)},
    )

    assert not result['confirmed']
    assert result['timed_out']
    assert not result['topics'][OPTIONAL_DIRECT][
        'inactive_optional_path'
    ]


@pytest.mark.parametrize('moving_topic', ODOM_TOPICS)
def test_raw_or_filtered_motion_independently_blocks_confirmation(
    moving_topic,
):
    result = odometry_evidence(
        latest_velocity={moving_topic: (0.03, 0.0, 102.2)},
        settled_since={moving_topic: None},
    )

    assert not result['confirmed']
    assert result['settle_timed_out']
    assert not result['topics'][moving_topic]['currently_settled']


@pytest.mark.parametrize('stale_topic', ODOM_TOPICS)
def test_stale_raw_or_filtered_odometry_is_explicitly_unsafe(stale_topic):
    result = odometry_evidence(
        last_odom_wall={stale_topic: 101.199},
    )

    assert not result['confirmed']
    assert stale_topic in result['stale_topics']


def test_delayed_stationary_evidence_requires_full_continuous_hold():
    before = odometry_evidence(
        now=103.899,
        last_odom_wall={RAW_ODOM: 103.899, FILTERED_ODOM: 103.899},
        settled_since={RAW_ODOM: 100.1, FILTERED_ODOM: 101.9},
    )
    boundary = odometry_evidence(
        now=103.9,
        last_odom_wall={RAW_ODOM: 103.9, FILTERED_ODOM: 103.9},
        settled_since={RAW_ODOM: 100.1, FILTERED_ODOM: 101.9},
    )

    assert not before['confirmed']
    assert boundary['confirmed']


def test_stationary_evidence_starting_after_settle_deadline_times_out():
    result = odometry_evidence(
        now=104.1,
        last_odom_wall={RAW_ODOM: 104.1, FILTERED_ODOM: 104.1},
        settled_since={RAW_ODOM: 100.1, FILTERED_ODOM: 102.001},
    )

    assert not result['confirmed']
    assert result['settle_timed_out']


class StopPhaseHarness:
    _monitor_stop_phase = WATCHDOG.FirstMotionWatchdog._monitor_stop_phase

    def __init__(self, *, aborted=False):
        self._stop_phase_wall = 100.0
        self._stop_confirmed = False
        self._aborted = aborted
        self._abort_reason = 'TEST_ABORT' if aborted else None
        self._goal_start_wall = 90.0
        self._goal_terminal_wall = None if aborted else 100.0
        self._goal_terminal_status = 4
        self._goal_id = '01'
        self._post_goal_command_stop_timeout = 1.0
        self._pre_goal_command_epsilon = 0.001
        self._required_stop_command_topics = list(COMMAND_TOPICS)
        self._terminal_quiescent_command_topics = [UPSTREAM]
        self._required_publisher_topics = list(REQUIRED_PUBLISHERS)
        self._latest_velocity = {
            UPSTREAM: (0.0, 0.0, 99.75),
            SMOOTHED: (0.0, 0.0, 102.2),
            MUXED: (0.0, 0.0, 102.2),
            CONTROLLER: (0.0, 0.0, 102.2),
            RAW_ODOM: (0.0, 0.0, 102.2),
            FILTERED_ODOM: (0.0, 0.0, 102.2),
        }
        self._command_zero_by_deadline = {
            topic: topic in {SMOOTHED, MUXED, CONTROLLER}
            for topic in COMMAND_TOPICS
        }
        self._command_nonzero_after_stop = {
            topic: False for topic in COMMAND_TOPICS
        }
        self._terminal_quiescence_at_stop = {
            UPSTREAM: not aborted,
        }
        self._command_stop_confirmed = False
        self._last_command_stop_evaluation = None
        self._odom_topics = list(ODOM_TOPICS)
        self._last_odom_wall = {
            RAW_ODOM: 102.2,
            FILTERED_ODOM: 102.2,
        }
        self._odom_settled_since = {
            RAW_ODOM: 100.1,
            FILTERED_ODOM: 100.1,
        }
        self._odom_stale = 1.0
        self._post_goal_settle_timeout = 2.0
        self._post_goal_stationary_hold = 2.0
        self._post_goal_linear = 0.02
        self._post_goal_angular = 0.05
        self._last_odometry_stop_evaluation = None
        self._stop_failure_published = False
        self._stop_requests_confirmed = True if aborted else None
        self._shutdown_at = None
        self.failures = []
        self.events = []

    def _readiness_snapshot(self, _now):
        return {
            'clock_ready': True,
            'lifecycle_ready': True,
            'services_ready': True,
            'publishers_ready': True,
            'missing_publishers': [],
        }

    def get_publishers_info_by_topic(self, topic):
        return [object()] if topic in REQUIRED_PUBLISHERS else []

    def _stop_failure(self, reason, measured, limit):
        self._stop_failure_published = True
        self.failures.append((reason, measured, limit))

    def _publish_event(self, state, **details):
        self.events.append((state, details))


def test_complete_correlated_evidence_emits_formal_normal_confirmation():
    harness = StopPhaseHarness()

    harness._monitor_stop_phase(102.2)

    assert harness.failures == []
    assert harness._stop_confirmed
    assert harness.events[0][0] == 'POST_GOAL_STOP_CONFIRMED'
    assert harness.events[0][1]['command_evidence'][UPSTREAM][
        'terminal_quiescence_qualified'
    ]
    assert harness.events[0][1]['odometry_evidence'][RAW_ODOM][
        'stationary_hold_complete'
    ]
    assert harness._shutdown_at == pytest.approx(102.45)


def test_nonzero_downstream_command_requests_fail_safe_abort():
    harness = StopPhaseHarness()
    harness._command_nonzero_after_stop[MUXED] = True

    harness._monitor_stop_phase(100.2)

    assert harness.failures[0][0] == 'POST_STOP_NONZERO_COMMAND'
    assert not harness._stop_confirmed


def test_stale_odometry_requests_fail_safe_abort():
    harness = StopPhaseHarness()
    harness._last_odom_wall[RAW_ODOM] = 100.0

    harness._monitor_stop_phase(101.1)

    assert harness.failures[0][0] == 'POST_STOP_ODOMETRY_STALE'
    assert harness._odom_settled_since[RAW_ODOM] is None
    assert not harness._stop_confirmed


def test_abort_stop_requires_fresh_upstream_zero_and_stays_abort():
    harness = StopPhaseHarness(aborted=True)
    harness._latest_velocity[UPSTREAM] = (0.0, 0.0, 100.1)
    harness._command_zero_by_deadline[UPSTREAM] = True

    harness._monitor_stop_phase(102.2)

    assert harness.failures == []
    assert harness._abort_reason == 'TEST_ABORT'
    assert harness._stop_confirmed
    assert harness.events[0][0] == 'ABORT_STOP_CONFIRMED'


def test_stop_evidence_failure_remains_latched_for_human_shutdown():
    harness = StopPhaseHarness(aborted=True)
    harness._latest_velocity[UPSTREAM] = (0.0, 0.0, 100.1)
    harness._command_zero_by_deadline[UPSTREAM] = True
    harness._stop_failure_published = True

    harness._monitor_stop_phase(102.2)

    assert harness._abort_reason == 'TEST_ABORT'
    assert not harness._stop_confirmed
    assert harness.events == []
    assert harness._shutdown_at is None


@pytest.mark.parametrize(
    'abort_reason, expected_exit',
    [(None, 0), ('POST_STOP_NONZERO_COMMAND', 42)],
)
def test_main_preserves_normal_and_abort_exit_codes(
    abort_reason,
    expected_exit,
):
    node = SimpleNamespace(
        _abort_reason=abort_reason,
        destroy_node=lambda: None,
    )
    with (
        patch.object(WATCHDOG.rclpy, 'init'),
        patch.object(WATCHDOG, 'FirstMotionWatchdog', return_value=node),
        patch.object(WATCHDOG.rclpy, 'spin'),
        patch.object(WATCHDOG.rclpy, 'try_shutdown'),
    ):
        assert WATCHDOG.main() == expected_exit


def test_terminal_quiescence_policy_is_locked_to_upstream_source():
    harness = SimpleNamespace(
        _max_linear=0.25,
        _max_angular=0.40,
        _goal_timeout=60.0,
        _stationary_ready=5.0,
        _lifecycle_poll=0.5,
        _lifecycle_stale=2.0,
        _initialization_timeout=20.0,
        _post_goal_settle_timeout=2.0,
        _post_goal_stationary_hold=2.0,
        _post_goal_command_stop_timeout=1.0,
        _odom_topics=list(ODOM_TOPICS),
        _twist_topics=[UPSTREAM, SMOOTHED, MUXED, OPTIONAL_DIRECT],
        _twist_stamped_topics=[CONTROLLER],
        _required_stop_command_topics=list(COMMAND_TOPICS),
        _required_publisher_topics=[
            *REQUIRED_PUBLISHERS,
            RAW_ODOM,
            FILTERED_ODOM,
            '/navigate/status',
            '/navigate_through/status',
        ],
        _terminal_quiescent_command_topics=[UPSTREAM, SMOOTHED],
    )

    with pytest.raises(ValueError, match='only .*cmd_vel_nav'):
        WATCHDOG.FirstMotionWatchdog._validate_configuration(
            harness,
            getattr(
                WATCHDOG,
                'REQUIRED_LIFECYCLE_NODES',
                tuple(f'/node_{index}' for index in range(9)),
            ),
        )


def test_watchdog_has_no_robot_motion_publisher_or_goal_action_client():
    source = WATCHDOG_PATH.read_text(encoding='utf-8')
    tree = ast.parse(source)
    publisher_types = []
    for call in (
        node for node in ast.walk(tree) if isinstance(node, ast.Call)
    ):
        function = call.func
        if (
            isinstance(function, ast.Attribute)
            and function.attr == 'create_publisher'
            and call.args
            and isinstance(call.args[0], ast.Name)
        ):
            publisher_types.append(call.args[0].id)

    assert publisher_types == ['String']
    assert all(
        not (isinstance(node, ast.Name) and node.id == 'ActionClient')
        for node in ast.walk(tree)
    )
