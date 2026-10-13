# [run() & main()] Cluster

> 51 nodes · cohesion 0.07

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L142) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L190) (14 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (13 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L140) (13 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L69) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L82) (9 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L115) (9 connections)
- [slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L1) (7 connections)
- [calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L118) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L68) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L105) (6 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L53) (5 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L30) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L222) (5 connections)
- [plane_parallax()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L71) (5 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L54) (5 connections)
- [ground_points()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L40) (4 connections)
- [score()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L69) (4 connections)
- [Flow](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L60) (4 connections)
- [heights()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L98) (4 connections)
- [local_ground()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L84) (4 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L65) (4 connections)
- [K_for()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L49) (3 connections)
- *... and 26 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Flow {
        +drone_flow_geometry.py()
        +.__init__()
    }
    class Session {
        +register_sessions_lidar.py()
        +.__init__()
        +.pose()
        +.structure()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py)
- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/field/slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py)

## Audit Trail

- EXTRACTED: 179 (77%)
- INFERRED: 52 (23%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
