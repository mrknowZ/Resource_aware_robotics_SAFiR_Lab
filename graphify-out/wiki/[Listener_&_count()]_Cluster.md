# [Listener & count()] Cluster

> 24 nodes · cohesion 0.11

## Key Concepts

- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (10 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L222) (4 connections)
- [j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L1) (4 connections)
- [.do_GET()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L223) (3 connections)
- [.imu()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L56) (3 connections)
- [rec_status_loop()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L116) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L280) (3 connections)
- [.bat()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L86) (2 connections)
- [.gps()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L81) (2 connections)
- [.img()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L92) (2 connections)
- [.odom()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L67) (2 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L242) (2 connections)
- [snapshot()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L134) (2 connections)
- [elapsed_seconds()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L44) (2 connections)
- [MapFreshnessProbe](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L57) (2 connections)
- [.log_message()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L238) (1 connections)
- [.att()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L102) (1 connections)
- [.cmd()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L111) (1 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L44) (1 connections)
- [Poll robot recording status over SSH (read-only: tmux ls, du).](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L117) (1 connections)
- [.MapFreshnessProbe()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L60) (1 connections)
- [stamp_nanoseconds()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L51) (1 connections)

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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)

## Audit Trail

- EXTRACTED: 60 (86%)
- INFERRED: 10 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
