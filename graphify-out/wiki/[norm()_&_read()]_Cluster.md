# [norm() & read()] Cluster

> 60 nodes · cohesion 0.06

## Key Concepts

- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L50) (34 connections)
- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (24 connections)
- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L142) (17 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (11 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L86) (8 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L115) (8 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/track_robot_in_drone_video.py#L86) (8 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L73) (7 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [mount_from_corners()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L39) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L222) (5 connections)
- [plane_parallax()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L71) (5 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [camera_mount_from_chessboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (4 connections)
- [intrinsics()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L34) (4 connections)
- [Flow](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L60) (4 connections)
- *... and 35 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
    class Mp4 {
        +extract_dji_telemetry.py()
        +.__init__()
        +.boxes()
        +.child()
        +.tracks()
        +.samples()
        +.handler()
        +.stsd_format()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/field/track_robot_in_drone_video.py](file:///home/holetown/resource_aware_exploration/scripts/field/track_robot_in_drone_video.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py)

## Audit Trail

- EXTRACTED: 185 (62%)
- INFERRED: 112 (38%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
