# [main() & Mp4] Cluster

> 21 nodes · cohesion 0.17

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (9 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- [.stsd_format()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L78) (4 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L51) (4 connections)
- [.handler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L73) (3 connections)
- [.tracks()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L54) (3 connections)
- [source_index.py](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L1) (3 connections)
- [inventory()](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L19) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L71) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L30) (2 connections)
- [quat_euler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L127) (2 connections)
- [s64()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L123) (2 connections)
- [varint()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L84) (2 connections)
- [test_watchdog_has_no_robot_motion_publisher_or_goal_action_client()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L823) (2 connections)
- [(offset, size) of every sample; assumes one sample per chunk (true for DJI files](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L59) (1 connections)
- [Generic protobuf walk → {dotted field path: first value}; nested messages are re](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L96) (1 connections)

## Class Diagram

```mermaid
classDiagram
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

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py)

## Audit Trail

- EXTRACTED: 70 (80%)
- INFERRED: 18 (20%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
