# [Listener & audit_bag()] Cluster

> 71 nodes · cohesion 0.05

## Key Concepts

- [.add()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L105) (24 connections)
- [test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L1) (18 connections)
- [record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L1) (14 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [audit_bag()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L278) (11 connections)
- [config()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L19) (11 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (10 connections)
- [Samples](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L94) (10 connections)
- [assess()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L185) (9 connections)
- [digest()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L38) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L403) (8 connections)
- [record_process()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L335) (8 connections)
- [live_probe()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L243) (7 connections)
- [write_json()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L32) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py#L44) (6 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [load_config()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L46) (6 connections)
- [fixture_selection()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L23) (6 connections)
- [test_argv_preserves_spaces_without_shell_eval()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L93) (6 connections)
- [.report()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L165) (5 connections)
- [select_topics()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L68) (5 connections)
- [source_provenance()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L390) (5 connections)
- [test_blocked_preflight_cannot_start_recorder()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L161) (5 connections)
- [test_fifty_hz_capture_is_not_a_thirty_hz_label_pass()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L63) (5 connections)
- [test_rejects_recording_failures()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L80) (5 connections)
- *... and 46 more nodes in this community*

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
        +.att()
        +.cmd()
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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/merge_datasets.py)

## Audit Trail

- EXTRACTED: 222 (69%)
- INFERRED: 99 (31%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
