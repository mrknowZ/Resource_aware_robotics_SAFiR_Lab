# [run() & main()] Cluster

> 60 nodes · cohesion 0.06

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L142) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L190) (14 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (13 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L140) (13 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L69) (11 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L115) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L63) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L51) (7 connections)
- [slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L1) (7 connections)
- [rk()](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L29) (6 connections)
- [calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L1) (6 connections)
- [lidar_baseline_eval.py](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L118) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L68) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L105) (6 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L53) (5 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L30) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L222) (5 connections)
- [plane_parallax()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L71) (5 connections)
- [eval_prior_map.py](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L1) (5 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L54) (5 connections)
- [ground_points()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L40) (4 connections)
- [score()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L69) (4 connections)
- [Flow](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L60) (4 connections)
- *... and 35 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/field/slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py)

## Audit Trail

- EXTRACTED: 209 (78%)
- INFERRED: 59 (22%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
