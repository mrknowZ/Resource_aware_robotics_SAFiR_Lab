# [inspect_bag() & main()] Cluster

> 59 nodes · cohesion 0.05

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (35 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (8 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [SettleTracker](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L310) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [.reset()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L317) (6 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (4 connections)
- [choose_heading()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L56) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- [state_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L181) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (3 connections)
- [timing()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L20) (3 connections)
- [depth_clearance()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L52) (3 connections)
- **BaseHTTPRequestHandler** (3 connections)
- [test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py#L1) (3 connections)
- [imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L1) (3 connections)
- [pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L1) (3 connections)
- [reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L1) (3 connections)
- [detect_bumper()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L41) (3 connections)
- *... and 34 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
    class SettleTracker {
        +spawn_guard.py()
        +.__init__()
        +.reset()
        +.update()
    }
    class H {
        +telemetry_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)

## Audit Trail

- EXTRACTED: 137 (66%)
- INFERRED: 70 (34%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
