# [main() & Mp4] Cluster

> 17 nodes · cohesion 0.22

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L126) (9 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L21) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L87) (7 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (6 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L41) (5 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L50) (5 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L27) (4 connections)
- [.stsd_format()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L70) (3 connections)
- [.tracks()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L46) (3 connections)
- [.handler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L65) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L22) (2 connections)
- [quat_euler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L119) (2 connections)
- [s64()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L115) (2 connections)
- [varint()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L76) (2 connections)
- [test_watchdog_has_no_robot_motion_publisher_or_goal_action_client()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L823) (2 connections)
- [(offset, size) of every sample; assumes one sample per chunk (true for DJI files](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L51) (1 connections)
- [Generic protobuf walk → {dotted field path: first value}; nested messages are re](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L88) (1 connections)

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

## Audit Trail

- EXTRACTED: 59 (91%)
- INFERRED: 6 (9%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
