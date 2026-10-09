# [stage_tables() & stage_media()] Cluster

> 34 nodes · cohesion 0.11

## Key Concepts

- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L197) (13 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (11 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L288) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L116) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L234) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L68) (6 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L100) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L58) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L224) (5 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L56) (4 connections)
- [open_reader()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L38) (4 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L52) (4 connections)
- [.forward_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L28) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L51) (4 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L86) (4 connections)
- [.feed()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L104) (3 connections)
- [.tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L123) (3 connections)
- [segment_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L145) (3 connections)
- [stamp()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L48) (3 connections)
- [.forward()](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py#L29) (3 connections)
- [dm()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L92) (2 connections)
- [nmea_ok()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L82) (2 connections)
- [qa()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L185) (2 connections)
- [short()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L77) (2 connections)
- *... and 9 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Nmea {
        +extract_outdoor_session.py()
        +.__init__()
        +.feed()
        +.tables()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)

## Audit Trail

- EXTRACTED: 118 (86%)
- INFERRED: 19 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
