# [stage_tables() & drive()] Cluster

> 34 nodes · cohesion 0.11

## Key Concepts

- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (14 connections)
- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L205) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (12 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L160) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L242) (9 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L64) (7 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L296) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L124) (7 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L76) (6 connections)
- [Nmea](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L108) (5 connections)
- [claim()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L66) (5 connections)
- [lift()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L94) (5 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L232) (5 connections)
- [open_reader()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L46) (4 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L60) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L59) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L355) (3 connections)
- [.feed()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L112) (3 connections)
- [.tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L131) (3 connections)
- [segment_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L153) (3 connections)
- [stamp()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L56) (3 connections)
- [dm()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L100) (2 connections)
- [nmea_ok()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L90) (2 connections)
- [qa()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L193) (2 connections)
- [short()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L85) (2 connections)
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

- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)

## Audit Trail

- EXTRACTED: 122 (81%)
- INFERRED: 29 (19%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
