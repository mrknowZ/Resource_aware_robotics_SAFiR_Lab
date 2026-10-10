# [stage_tables() & StubBackbone] Cluster

> 42 nodes · cohesion 0.08

## Key Concepts

- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L197) (13 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (11 connections)
- [StubBackbone](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L16) (10 connections)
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
- [stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py#L1) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L51) (4 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L86) (4 connections)
- [.feed()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L104) (3 connections)
- [.tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L123) (3 connections)
- [segment_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L145) (3 connections)
- [stamp()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L48) (3 connections)
- [.forward()](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py#L29) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L17) (3 connections)
- [StubConfig](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py#L8) (3 connections)
- [StubOutput](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py#L12) (3 connections)
- *... and 17 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Nmea {
        +extract_outdoor_session.py()
        +.__init__()
        +.feed()
        +.tables()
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
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)

## Audit Trail

- EXTRACTED: 140 (86%)
- INFERRED: 22 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
