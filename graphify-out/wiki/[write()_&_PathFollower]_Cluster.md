# [write() & PathFollower] Cluster

> 81 nodes · cohesion 0.04

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (37 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (25 connections)
- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L48) (9 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L46) (5 connections)
- [log()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L50) (4 connections)
- [snapshot()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L124) (4 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py#L31) (4 connections)
- [.point_at()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L40) (4 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py#L40) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- *... and 56 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/front_camera_logger.py](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/record_human_drive.py](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py)
- [/home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)

## Audit Trail

- EXTRACTED: 185 (62%)
- INFERRED: 113 (38%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
