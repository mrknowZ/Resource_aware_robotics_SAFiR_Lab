# [PathFollower & main()] Cluster

> 73 nodes · cohesion 0.04

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (37 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L102) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L48) (8 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L36) (7 connections)
- [pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L1) (6 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L49) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [.point_at()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L40) (4 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py#L30) (4 connections)
- [boot_pairs()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L75) (4 connections)
- [rmse()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L41) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- [state_worker()](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L181) (4 connections)
- **BaseHTTPRequestHandler** (3 connections)
- *... and 48 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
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

- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)

## Audit Trail

- EXTRACTED: 173 (67%)
- INFERRED: 84 (33%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
