# [audit_bag() & count()] Cluster

> 75 nodes · cohesion 0.05

## Key Concepts

- [test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L1) (17 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L105) (15 connections)
- [record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L1) (14 connections)
- [audit_bag()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L278) (12 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L38) (10 connections)
- [Samples](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L94) (10 connections)
- [config()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L19) (10 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L42) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L403) (9 connections)
- [assess()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L185) (8 connections)
- [record_process()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L335) (8 connections)
- [digest()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L38) (7 connections)
- [live_probe()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L243) (7 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [test_argv_preserves_spaces_without_shell_eval()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L85) (6 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [load_config()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L46) (5 connections)
- [.report()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L165) (5 connections)
- [select_topics()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L68) (5 connections)
- [source_provenance()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L390) (5 connections)
- [fixture_selection()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L23) (5 connections)
- [test_blocked_preflight_cannot_start_recorder()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L153) (5 connections)
- [test_fifty_hz_capture_is_not_a_thirty_hz_label_pass()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L63) (5 connections)
- [test_fixture_sqlite_is_decoded_offline_and_missing_streams_rejected()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L115) (5 connections)
- [test_rejects_recording_failures()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L72) (5 connections)
- *... and 50 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +field_dashboard.py()
        +.do_GET()
        +.log_message()
    }
    class Listener {
        +field_dashboard.py()
        +.__init__()
        +.imu()
        +.odom()
        +.gps()
        +.bat()
        +.img()
    }
    class MapFreshnessProbe {
        +j100_map_freshness_probe.cpp()
        +.MapFreshnessProbe()
    }
    class Samples {
        +record_outdoor.py()
        +.__init__()
        +.add()
        +.report()
    }
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)

## Audit Trail

- EXTRACTED: 223 (71%)
- INFERRED: 89 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
