# [write() & stage_tables()] Cluster

> 46 nodes · cohesion 0.08

## Key Concepts

- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (27 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (14 connections)
- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L205) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (12 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L160) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L242) (9 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L64) (7 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L296) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L124) (7 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L76) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (5 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L108) (5 connections)
- [write_csv()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L525) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L66) (5 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L94) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L232) (5 connections)
- [drive_distance_bounded()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L68) (4 connections)
- [log()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L50) (4 connections)
- [snapshot()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L124) (4 connections)
- [open_reader()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L46) (4 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L60) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L59) (4 connections)
- [wait_for_port()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L54) (3 connections)
- *... and 21 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Nmea {
        +extract_outdoor_session.py()
        +.__init__()
        +.feed()
        +.tables()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)

## Audit Trail

- EXTRACTED: 159 (73%)
- INFERRED: 59 (27%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
