# [count() & Listener] Cluster

> 35 nodes · cohesion 0.07

## Key Concepts

- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (11 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L222) (4 connections)
- [j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L1) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- **BaseHTTPRequestHandler** (3 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L223) (3 connections)
- [.imu()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L56) (3 connections)
- [rec_status_loop()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L116) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L280) (3 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L81) (3 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L274) (3 connections)
- [poller()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L103) (3 connections)
- [.bat()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L86) (2 connections)
- [.gps()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L81) (2 connections)
- [.img()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L92) (2 connections)
- [.odom()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L67) (2 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L242) (2 connections)
- [snapshot()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L134) (2 connections)
- [elapsed_seconds()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L44) (2 connections)
- [MapFreshnessProbe](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L57) (2 connections)
- [_spawn_off()](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L49) (2 connections)
- [.log_message()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L238) (1 connections)
- *... and 10 more nodes in this community*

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
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)

## Audit Trail

- EXTRACTED: 84 (86%)
- INFERRED: 14 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
