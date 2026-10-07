# [count() & Listener] Cluster

> 59 nodes · cohesion 0.04

## Key Concepts

- [build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L1) (26 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L38) (10 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L42) (9 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [runs()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L17) (4 connections)
- [WARN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L208) (4 connections)
- [j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L1) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- **BaseHTTPRequestHandler** (3 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L209) (3 connections)
- [.img()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L89) (3 connections)
- [.imu()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L53) (3 connections)
- [rec_status_loop()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L109) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L280) (3 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L81) (3 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L274) (3 connections)
- [poller()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L103) (3 connections)
- [bullet()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L24) (2 connections)
- [caption()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L26) (2 connections)
- [figure()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L55) (2 connections)
- [num()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L25) (2 connections)
- [p()](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L16) (2 connections)
- [.bat()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L83) (2 connections)
- *... and 34 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)

## Audit Trail

- EXTRACTED: 139 (89%)
- INFERRED: 18 (11%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
