# [stage_tables() & main()] Cluster

> 72 nodes · cohesion 0.05

## Key Concepts

- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L197) (13 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (13 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L182) (12 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L132) (12 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (11 connections)
- [StubBackbone](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L16) (10 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L152) (9 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L56) (7 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L288) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L116) (7 connections)
- [calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L110) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L60) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L97) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L234) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L68) (6 connections)
- [render()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L53) (5 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L100) (5 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L46) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L58) (5 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L86) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L224) (5 connections)
- [ground_points()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L40) (4 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py#L30) (4 connections)
- *... and 47 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Nmea {
        +extract_outdoor_session.py()
        +.__init__()
        +.feed()
        +.tables()
    }
    class Session {
        +register_sessions_lidar.py()
        +.__init__()
        +.pose()
        +.structure()
    }
    class StubBackbone {
        +stub_backbone.py()
        +.__init__()
        +.forward()
        +stub_backbone.py()
        +.forward_features()
    }
    class StubConfig {
        +stub_backbone.py()
        +.__init__()
    }
    class StubOutput {
        +stub_backbone.py()
        +.__init__()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)

## Audit Trail

- EXTRACTED: 242 (82%)
- INFERRED: 53 (18%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
