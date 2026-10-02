# [write() & stage_tables()] Cluster

> 61 nodes · cohesion 0.06

## Key Concepts

- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (28 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (13 connections)
- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L197) (12 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (11 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L288) (7 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L152) (7 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L234) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L68) (6 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L116) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L100) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L46) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L58) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L224) (5 connections)
- [log()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L50) (4 connections)
- [snapshot()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L124) (4 connections)
- [_write_ppm()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L115) (4 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L56) (4 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L52) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py#L31) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L51) (4 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L86) (4 connections)
- *... and 36 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/front_camera_logger.py](file:///home/holetown/resource_aware_exploration/scripts/front_camera_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/lidar_logger.py](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)

## Audit Trail

- EXTRACTED: 182 (76%)
- INFERRED: 59 (24%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
