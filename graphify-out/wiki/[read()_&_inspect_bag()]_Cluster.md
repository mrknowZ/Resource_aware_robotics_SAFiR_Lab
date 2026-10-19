# [read() & inspect_bag()] Cluster

> 41 nodes · cohesion 0.08

## Key Concepts

- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (24 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L37) (11 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (9 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L25) (7 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (4 connections)
- [.stsd_format()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L78) (4 connections)
- [paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L1) (4 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L51) (4 connections)
- [do_drone()](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py#L109) (3 connections)
- [read_slice()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L40) (3 connections)
- [timing()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L20) (3 connections)
- [.handler()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L73) (3 connections)
- [.tracks()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L54) (3 connections)
- [test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py#L1) (3 connections)
- [source_index.py](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L1) (3 connections)
- [inventory()](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py#L19) (3 connections)
- *... and 16 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py](file:///home/holetown/resource_aware_exploration/scripts/maintenance/source_index.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py)

## Audit Trail

- EXTRACTED: 114 (61%)
- INFERRED: 73 (39%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
