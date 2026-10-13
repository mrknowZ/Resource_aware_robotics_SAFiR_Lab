# [main() & solve()] Cluster

> 27 nodes · cohesion 0.14

## Key Concepts

- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L190) (14 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (13 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L140) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L69) (11 connections)
- [slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L1) (7 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L118) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L68) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L105) (6 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L54) (5 connections)
- [local_ground()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L84) (4 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L65) (4 connections)
- [enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L96) (3 connections)
- [icp()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L168) (3 connections)
- [rigid()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L100) (3 connections)
- [visits()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L153) (3 connections)
- [windows()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L177) (3 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L54) (3 connections)
- [ridge()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L63) (3 connections)
- [sp()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L44) (3 connections)
- [raster()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L113) (2 connections)
- [boot_mean()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L49) (2 connections)
- [rk()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L40) (2 connections)
- [Rigid odometry → ENU fit over [t0, t1] (odometry at GNSS times).](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L106) (1 connections)
- [Top-K distinct (R, t, score) with B ≈ R·A + t from occupancy cross-correlation o](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L119) (1 connections)
- [ICP from each coarse peak; returns best (R, t, share, rms) and the margin to the](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L141) (1 connections)
- *... and 2 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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

- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/field/slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py)

## Audit Trail

- EXTRACTED: 97 (78%)
- INFERRED: 27 (22%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
