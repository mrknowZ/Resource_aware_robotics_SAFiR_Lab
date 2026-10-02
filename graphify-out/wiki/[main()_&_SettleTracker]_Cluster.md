# [main() & SettleTracker] Cluster

> 54 nodes · cohesion 0.05

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (47 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (9 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [SettleTracker](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L310) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [check_one()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (6 connections)
- [.reset()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L317) (6 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L1) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [detect_bumper()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L41) (4 connections)
- [choose_heading()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L56) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L746) (4 connections)
- [state_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L181) (4 connections)
- [depth_clearance()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L52) (3 connections)
- **BaseHTTPRequestHandler** (3 connections)
- [imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L1) (3 connections)
- [reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L1) (3 connections)
- [_write()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L163) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L90) (3 connections)
- [sector_clearances()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L27) (3 connections)
- *... and 29 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)

## Audit Trail

- EXTRACTED: 125 (61%)
- INFERRED: 80 (39%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
