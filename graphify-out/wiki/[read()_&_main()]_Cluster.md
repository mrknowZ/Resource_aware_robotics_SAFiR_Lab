# [read() & main()] Cluster

> 27 nodes · cohesion 0.14

## Key Concepts

- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (24 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L37) (11 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (8 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L25) (7 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L56) (4 connections)
- [.stsd_format()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L78) (4 connections)
- [paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L1) (4 connections)
- [read_slice()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L40) (3 connections)
- [.handler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L73) (3 connections)
- [.tracks()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L54) (3 connections)
- [test_module_is_numpy_only()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L259) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L30) (2 connections)
- [quat_euler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L127) (2 connections)
- [s64()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L123) (2 connections)
- [varint()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L84) (2 connections)
- [ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L1) (2 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L29) (2 connections)
- [test_watchdog_has_no_robot_motion_publisher_or_goal_action_client()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L823) (2 connections)
- [Read a file, optionally only its head/tail, so huge logs stay affordable.](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L41) (1 connections)
- *... and 2 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py)

## Audit Trail

- EXTRACTED: 83 (61%)
- INFERRED: 52 (39%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
