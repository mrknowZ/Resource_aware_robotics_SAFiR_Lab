# [inspect_bag() & main()] Cluster

> 43 nodes · cohesion 0.08

## Key Concepts

- [.read()](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L56) (24 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (9 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (6 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [sim_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L1) (5 connections)
- [Host](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L39) (5 connections)
- [Poller](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L77) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (4 connections)
- [.stsd_format()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L78) (4 connections)
- [.tracks()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L54) (4 connections)
- [_cpu()](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L52) (4 connections)
- [.run()](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L96) (4 connections)
- [read_slice()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L40) (3 connections)
- [timing()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L20) (3 connections)
- [.handler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L73) (3 connections)
- [test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py#L1) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py#L41) (3 connections)
- [test_module_is_numpy_only()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L259) (3 connections)
- *... and 18 more nodes in this community*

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
    class Host {
        +sim_dashboard.py()
        +.__init__()
        +.read()
    }
    class Poller {
        +sim_dashboard.py()
        +.__init__()
        +.run()
        +.snapshot()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/dashboard/sim_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)

## Audit Trail

- EXTRACTED: 123 (67%)
- INFERRED: 61 (33%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
