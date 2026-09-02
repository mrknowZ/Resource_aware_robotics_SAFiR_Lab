import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
from lifecycle_msgs.msg import State


WATCHDOG_PATH = (
    Path(__file__).resolve().parents[1]
    / 'scripts'
    / 'j100_first_motion_watchdog.py'
)
SPEC = importlib.util.spec_from_file_location(
    'j100_first_motion_watchdog_lifecycle_test',
    WATCHDOG_PATH,
)
WATCHDOG = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = WATCHDOG
SPEC.loader.exec_module(WATCHDOG)


class FakeFuture:
    """Small Humble-like future whose cancelled state is not done."""

    def __init__(self, *, result=None, error=None, done=False):
        self._result = result
        self._error = error
        self._done = done
        self._cancelled = False
        self.cancel_calls = 0

    def done(self):
        return self._done

    def cancelled(self):
        return self._cancelled

    def cancel(self):
        self.cancel_calls += 1
        self._cancelled = True

    def result(self):
        if self._error is not None:
            raise self._error
        return self._result

    def complete(self, result):
        self._result = result
        self._done = True


class FakeClient:
    def __init__(self, *, ready=True, outcomes=None):
        self.ready = ready
        self.outcomes = list(outcomes or [])
        self.call_count = 0
        self.removed = []

    def service_is_ready(self):
        return self.ready

    def call_async(self, _request):
        self.call_count += 1
        if not self.outcomes:
            return FakeFuture()
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def remove_pending_request(self, future):
        self.removed.append(future)


def lifecycle_response(state_id=State.PRIMARY_STATE_ACTIVE, label='active'):
    return SimpleNamespace(
        current_state=SimpleNamespace(id=state_id, label=label)
    )


def completed_response(state_id=State.PRIMARY_STATE_ACTIVE, label='active'):
    return FakeFuture(
        result=lifecycle_response(state_id, label),
        done=True,
    )


def clients_with_completed_active_responses():
    return {
        name: FakeClient(outcomes=[completed_response()])
        for name in WATCHDOG.REQUIRED_LIFECYCLE_NODES
    }


def make_monitor(clients=None, **overrides):
    if clients is None:
        clients = clients_with_completed_active_responses()
    arguments = {
        'namespace': 'j100_0000',
        'node_names': WATCHDOG.REQUIRED_LIFECYCLE_NODES,
        'clients': clients,
        'start_wall': 100.0,
        'request_timeout_sec': 1.0,
        'stale_timeout_sec': 2.0,
        'initialization_timeout_sec': 20.0,
    }
    arguments.update(overrides)
    return WATCHDOG.LifecycleReadinessMonitor(**arguments)


def poll_completed_responses(monitor, request_time=100.0):
    monitor.poll(request_time)
    monitor.poll(request_time + 0.1)
    return monitor.snapshot(request_time + 0.1)


def test_all_required_nodes_active_makes_lifecycle_ready():
    monitor = make_monitor()

    initial = monitor.snapshot(100.0)
    assert not initial['ready']
    assert {
        node['status'] for node in initial['nodes'].values()
    } == {WATCHDOG.LifecycleReadinessStatus.UNKNOWN.value}

    snapshot = poll_completed_responses(monitor)

    assert snapshot['ready']
    assert snapshot['blockers'] == []
    assert {
        node['status'] for node in snapshot['nodes'].values()
    } == {WATCHDOG.LifecycleReadinessStatus.ACTIVE.value}


def test_one_inactive_node_blocks_readiness_with_exact_detail():
    clients = clients_with_completed_active_responses()
    clients['behavior_server'] = FakeClient(
        outcomes=[
            completed_response(
                State.PRIMARY_STATE_INACTIVE,
                'inactive',
            )
        ]
    )
    monitor = make_monitor(clients)

    snapshot = poll_completed_responses(monitor)

    assert not snapshot['ready']
    assert len(snapshot['blockers']) == 1
    blocker = snapshot['blockers'][0]
    assert blocker['node'] == 'behavior_server'
    assert blocker['status'] == 'INACTIVE'
    assert blocker['state_id'] == State.PRIMARY_STATE_INACTIVE
    assert blocker['service'] == (
        '/j100_0000/behavior_server/get_state'
    )


def test_temporarily_unavailable_service_is_discovering_not_error():
    clients = clients_with_completed_active_responses()
    delayed = FakeClient(ready=False, outcomes=[completed_response()])
    clients['planner_server'] = delayed
    monitor = make_monitor(clients)

    monitor.poll(100.0)
    monitor.poll(100.1)
    snapshot = monitor.snapshot(100.1)

    blocker = snapshot['blockers'][0]
    assert blocker['node'] == 'planner_server'
    assert blocker['status'] == 'DISCOVERING'
    assert 'not discovered yet' in blocker['detail']
    assert not snapshot['timed_out']
    assert delayed.call_count == 0


def test_delayed_service_appearance_can_reach_active_before_deadline():
    clients = clients_with_completed_active_responses()
    delayed_future = FakeFuture()
    delayed = FakeClient(ready=False, outcomes=[delayed_future])
    clients['planner_server'] = delayed
    monitor = make_monitor(clients, stale_timeout_sec=10.0)

    monitor.poll(100.0)
    monitor.poll(100.2)
    assert delayed.call_count == 0
    assert not monitor.initialization_timed_out(105.0)

    delayed.ready = True
    monitor.poll(105.0)
    assert delayed.call_count == 1
    assert monitor.entries['planner_server'].status.value == 'DISCOVERING'

    delayed_future.complete(lifecycle_response())
    monitor.poll(105.1)
    assert monitor.snapshot(105.1)['ready']


@pytest.mark.parametrize('namespace', ['j100_0000', '/j100_0000/'])
def test_namespaced_service_resolution_is_canonical(namespace):
    monitor = make_monitor(namespace=namespace)

    assert monitor.namespace == '/j100_0000'
    assert monitor.entries['controller_server'].service_name == (
        '/j100_0000/controller_server/get_state'
    )
    assert monitor.entries['local_costmap/local_costmap'].service_name == (
        '/j100_0000/local_costmap/local_costmap/get_state'
    )
    assert monitor.entries['global_costmap/global_costmap'].service_name == (
        '/j100_0000/global_costmap/global_costmap/get_state'
    )
    assert all(
        '/j100_0000/j100_0000/' not in entry.service_name
        for entry in monitor.entries.values()
    )


def test_lifecycle_manager_is_excluded_from_required_nodes():
    manager = 'lifecycle_manager_navigation'

    assert manager not in WATCHDOG.REQUIRED_LIFECYCLE_NODES
    monitor = make_monitor()
    assert manager not in monitor.entries
    assert all(
        manager not in entry.service_name
        for entry in monitor.entries.values()
    )

    with pytest.raises(ValueError, match='validated set'):
        WATCHDOG.LifecycleReadinessMonitor.validate_node_names(
            (*WATCHDOG.REQUIRED_LIFECYCLE_NODES[:-1], manager)
        )


def test_exact_required_node_set_rejects_missing_or_duplicate_nodes():
    with pytest.raises(ValueError, match='validated set'):
        WATCHDOG.LifecycleReadinessMonitor.validate_node_names(
            WATCHDOG.REQUIRED_LIFECYCLE_NODES[:-1]
        )

    with pytest.raises(ValueError, match='unique'):
        WATCHDOG.LifecycleReadinessMonitor.validate_node_names(
            (
                *WATCHDOG.REQUIRED_LIFECYCLE_NODES,
                WATCHDOG.REQUIRED_LIFECYCLE_NODES[0],
            )
        )


def test_initialization_timeout_uses_monotonic_boundary():
    monitor = make_monitor(start_wall=50.0, initialization_timeout_sec=20.0)

    assert not monitor.initialization_timed_out(69.999)
    assert monitor.initialization_timed_out(70.0)
    assert monitor.snapshot(70.0)['timed_out']


def test_pending_lost_response_expires_detaches_and_retries():
    clients = clients_with_completed_active_responses()
    lost_future = FakeFuture()
    retry_future = completed_response()
    affected = FakeClient(outcomes=[lost_future, retry_future])
    clients['controller_server'] = affected
    monitor = make_monitor(clients, request_timeout_sec=1.0)

    monitor.poll(100.0)
    monitor.poll(100.1)
    assert affected.call_count == 1
    assert monitor.entries['controller_server'].future is lost_future

    monitor.poll(101.0)
    entry = monitor.entries['controller_server']
    assert entry.status.value == 'ERROR'
    assert 'response timeout' in entry.detail
    assert entry.future is None
    assert affected.removed == [lost_future]
    assert lost_future.cancel_calls == 1
    assert lost_future.cancelled()
    assert not lost_future.done()

    monitor.poll(101.1)
    assert affected.call_count == 2
    assert entry.status.value == 'DISCOVERING'
    monitor.poll(101.2)
    assert monitor.snapshot(101.2)['ready']


@pytest.mark.parametrize(
    'future, expected_detail',
    [
        (FakeFuture(result=None, done=True), 'malformed or failed'),
        (
            FakeFuture(error=RuntimeError('transport failed'), done=True),
            'transport failed',
        ),
    ],
)
def test_malformed_or_failed_response_is_error(future, expected_detail):
    clients = clients_with_completed_active_responses()
    clients['waypoint_follower'] = FakeClient(outcomes=[future])
    monitor = make_monitor(clients)

    snapshot = poll_completed_responses(monitor)

    assert not snapshot['ready']
    blocker = snapshot['blockers'][0]
    assert blocker['node'] == 'waypoint_follower'
    assert blocker['status'] == 'ERROR'
    assert expected_detail in blocker['detail']


def test_failed_response_is_retried_and_can_recover_before_timeout():
    clients = clients_with_completed_active_responses()
    clients['velocity_smoother'] = FakeClient(
        outcomes=[
            FakeFuture(error=RuntimeError('temporary failure'), done=True),
            completed_response(),
        ]
    )
    monitor = make_monitor(clients)

    monitor.poll(100.0)
    monitor.poll(100.1)
    assert monitor.entries['velocity_smoother'].status.value == 'ERROR'

    monitor.poll(100.2)
    monitor.poll(100.3)
    assert monitor.snapshot(100.3)['ready']


def test_active_response_becomes_blocking_when_stale():
    monitor = make_monitor(stale_timeout_sec=2.0)
    assert poll_completed_responses(monitor)['ready']

    snapshot = monitor.snapshot(102.101)

    assert not snapshot['ready']
    assert len(snapshot['blockers']) == len(
        WATCHDOG.REQUIRED_LIFECYCLE_NODES
    )
    assert {
        blocker['status'] for blocker in snapshot['blockers']
    } == {'DISCOVERING'}
    assert all(
        'last ACTIVE response stale' in blocker['detail']
        for blocker in snapshot['blockers']
    )


def test_request_creation_failure_is_error_and_names_exact_blocker():
    clients = clients_with_completed_active_responses()
    clients['smoother_server'] = FakeClient(
        outcomes=[RuntimeError('request creation failed')]
    )
    monitor = make_monitor(clients)

    monitor.poll(100.0)
    snapshot = monitor.snapshot(100.0)

    blocker = next(
        item
        for item in snapshot['blockers']
        if item['node'] == 'smoother_server'
    )
    assert blocker['status'] == 'ERROR'
    assert 'request creation failed' in blocker['detail']
    assert WATCHDOG.LifecycleReadinessMonitor.format_blockers(
        snapshot
    ).startswith('controller_server=DISCOVERING')
    assert 'smoother_server=ERROR' in (
        WATCHDOG.LifecycleReadinessMonitor.format_blockers(snapshot)
    )
