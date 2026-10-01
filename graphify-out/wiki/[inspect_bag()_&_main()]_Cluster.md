# [inspect_bag() & main()] Cluster

> 59 nodes · cohesion 0.05

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (37 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L121) (9 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [segment_stats()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L96) (7 connections)
- [analyze()](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py#L41) (6 connections)
- [analyse()](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L48) (6 connections)
- [track_distance()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L89) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L1) (5 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py#L80) (4 connections)
- [_m()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L67) (4 connections)
- [parse_segments()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L73) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L746) (4 connections)
- [state_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L181) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (3 connections)
- [timing()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L20) (3 connections)
- **BaseHTTPRequestHandler** (3 connections)
- *... and 34 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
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
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)

## Audit Trail

- EXTRACTED: 139 (62%)
- INFERRED: 85 (38%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
