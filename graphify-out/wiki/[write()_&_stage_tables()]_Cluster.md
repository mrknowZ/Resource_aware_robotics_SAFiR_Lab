# [write() & stage_tables()] Cluster

> 95 nodes · cohesion 0.03

## Key Concepts

- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (34 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (14 connections)
- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L205) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (12 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (11 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L160) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L242) (9 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L64) (7 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L296) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L124) (7 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L76) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (5 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L108) (5 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L66) (5 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L94) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L232) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py#L12) (4 connections)
- [drive_distance_bounded()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L68) (4 connections)
- *... and 70 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Nmea {
        +extract_outdoor_session.py()
        +.__init__()
        +.feed()
        +.tables()
    }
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
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
    class H {
        +telemetry_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)

## Audit Trail

- EXTRACTED: 274 (75%)
- INFERRED: 91 (25%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
