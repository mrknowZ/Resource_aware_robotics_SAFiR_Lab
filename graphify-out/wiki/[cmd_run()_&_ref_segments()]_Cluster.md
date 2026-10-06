# [cmd_run() & ref_segments()] Cluster

> 20 nodes · cohesion 0.17

## Key Concepts

- [trajectory_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L1) (12 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L159) (9 connections)
- [ref_segments()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L106) (6 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L152) (4 connections)
- [cmd_refs()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L51) (4 connections)
- [CostMap](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L86) (4 connections)
- [.corridor()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L91) (4 connections)
- [drive_key()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L44) (4 connections)
- [ridge_cv()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L135) (4 connections)
- [reference_en()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L32) (3 connections)
- [resample()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L69) (3 connections)
- [curvature()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L76) (2 connections)
- [ridge_fit()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L128) (2 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L280) (1 connections)
- [Pre-drive feature rows per 2.5 m reference segment.](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L107) (1 connections)
- [alpha by 5-fold CV grouped by drive (training only).](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L136) (1 connections)
- [Mean(err_a - err_b) over drives with a bootstrap CI (drives resampled).](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L153) (1 connections)
- [Reference polyline [[E, N], ...] of a capture from its route.json (waypoints pat](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L33) (1 connections)
- [Drive name as in trajectory_outcomes' CSVs: capture folder without the 'YYYYMMDD](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L45) (1 connections)
- [Cost-map values over a corridor of the given width around a polyline (E, N).](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L92) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class CostMap {
        +trajectory_test.py()
        +.__init__()
        +.corridor()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/trajectory_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py)

## Audit Trail

- EXTRACTED: 65 (96%)
- INFERRED: 3 (4%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
