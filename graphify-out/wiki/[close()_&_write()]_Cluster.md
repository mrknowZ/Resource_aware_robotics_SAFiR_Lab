# [close() & write()] Cluster

> 98 nodes · cohesion 0.04

## Key Concepts

- [close()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L38) (35 connections)
- [write()](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py#L25) (34 connections)
- [extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L1) (14 connections)
- [stage_tables()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L205) (13 connections)
- [tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L1) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (11 connections)
- [annotate()](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py#L184) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py#L54) (9 connections)
- [drive()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L160) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L242) (9 connections)
- [flatten()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L64) (7 connections)
- [stage_media()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py#L296) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L148) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L124) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L58) (7 connections)
- [plot_round_results.py](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L1) (6 connections)
- [plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L1) (6 connections)
- [coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L1) (6 connections)
- [unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py#L1) (6 connections)
- [fig2()](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py#L86) (6 connections)
- [fig_bars()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L55) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L170) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py#L40) (6 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py#L76) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py#L141) (5 connections)
- *... and 73 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_recorder.py](file:///home/holetown/resource_aware_exploration/scripts/capture_recorder.py)
- [/home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py)
- [/home/holetown/resource_aware_exploration/scripts/field/drone_lane.py](file:///home/holetown/resource_aware_exploration/scripts/field/drone_lane.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/hold_until_cesium_ground.py](file:///home/holetown/resource_aware_exploration/scripts/hold_until_cesium_ground.py)
- [/home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pair_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_round_results.py](file:///home/holetown/resource_aware_exploration/scripts/plot_round_results.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_wp5_comparison.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_comparison.py)
- [/home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py)
- [/home/holetown/resource_aware_exploration/scripts/reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py)
- [/home/holetown/resource_aware_exploration/scripts/record_human_drive.py](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py)
- [/home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py](file:///home/holetown/resource_aware_exploration/scripts/record_manual_drive_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_probe.py](file:///home/holetown/resource_aware_exploration/scripts/tt_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/cesium/coexistence_probe.py)
- [/home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py](file:///home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py)

## Audit Trail

- EXTRACTED: 294 (64%)
- INFERRED: 163 (36%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
