# [run() & main()] Cluster

> 53 nodes · cohesion 0.07

## Key Concepts

- [run()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L134) (17 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L182) (12 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L132) (12 connections)
- [drone_flow_geometry.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L1) (10 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L107) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L55) (7 connections)
- [rk()](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L21) (6 connections)
- [calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L110) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L60) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L97) (6 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L53) (5 connections)
- [plane_parallax()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L63) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L43) (5 connections)
- [lidar_baseline_eval.py](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L1) (5 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L46) (5 connections)
- [ground_points()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L40) (4 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L30) (4 connections)
- [score()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L69) (4 connections)
- [Flow](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L52) (4 connections)
- [heights()](file:///home/holetown/resource_aware_exploration/scripts/field/drone_flow_geometry.py#L90) (4 connections)
- [eval_prior_map.py](file:///home/holetown/resource_aware_exploration/scripts/field/eval_prior_map.py#L1) (4 connections)
- [local_ground()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L76) (4 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L57) (4 connections)
- *... and 28 more nodes in this community*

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

## Audit Trail

- EXTRACTED: 182 (81%)
- INFERRED: 42 (19%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
