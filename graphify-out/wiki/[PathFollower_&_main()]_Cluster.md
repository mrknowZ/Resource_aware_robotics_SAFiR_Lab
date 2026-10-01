# [PathFollower & main()] Cluster

> 22 nodes · cohesion 0.14

## Key Concepts

- [PathFollower](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L13) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L48) (8 connections)
- [test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (6 connections)
- [.initial_heading()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L51) (6 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L10) (6 connections)
- [.point_at()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L40) (4 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L56) (4 connections)
- [._project()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L27) (3 connections)
- [test_initial_heading_and_bad_input()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L42) (3 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L43) (2 connections)
- [drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py#L1) (2 connections)
- [path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L1) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L14) (2 connections)
- [Offline tests of scripts/path_follow.py: a unicycle model (0.9 m/s, steering = k](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L1) (2 connections)
- [test_l_shaped_path()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L32) (2 connections)
- [test_straight_converges_from_offset()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L27) (2 connections)
- [test_u_turn_does_not_skip_ahead()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py#L37) (2 connections)
- [Pure-pursuit path following for drive_straight_capture.py --waypoints (simulatio](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L1) (1 connections)
- [Closest point on segments seg..seg+search; returns (segment index, arc length, c](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L28) (1 connections)
- [Point on the path at arc length s (clamped).](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L41) (1 connections)
- [Heading (rad, NED) from the start toward the lookahead point: what to face befor](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L52) (1 connections)
- [Returns (desired heading rad, cross-track m, arc length m, done).](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L57) (1 connections)

## Class Diagram

```mermaid
classDiagram
    class PathFollower {
        +path_follow.py()
        +.__init__()
        +._project()
        +.point_at()
        +.initial_heading()
        +.update()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py](file:///home/holetown/resource_aware_exploration/scripts/drive_straight_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_path_follow.py)

## Audit Trail

- EXTRACTED: 52 (72%)
- INFERRED: 20 (28%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
