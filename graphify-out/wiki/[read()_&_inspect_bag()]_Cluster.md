# [read() & inspect_bag()] Cluster

> 75 nodes · cohesion 0.05

## Key Concepts

- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (25 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L105) (25 connections)
- [test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L1) (18 connections)
- [record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L1) (14 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L37) (11 connections)
- [audit_bag()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L278) (11 connections)
- [config()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L19) (11 connections)
- [Samples](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L94) (10 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [assess()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L185) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L403) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (8 connections)
- [digest()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L38) (8 connections)
- [record_process()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L335) (8 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L25) (7 connections)
- [live_probe()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L243) (7 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [load_config()](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py#L46) (6 connections)
- [fixture_selection()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L23) (6 connections)
- [test_argv_preserves_spaces_without_shell_eval()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py#L93) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- *... and 50 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py)

## Audit Trail

- EXTRACTED: 249 (63%)
- INFERRED: 147 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
