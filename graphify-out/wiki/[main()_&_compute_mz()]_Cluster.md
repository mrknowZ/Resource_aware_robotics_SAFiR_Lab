# [main() & compute_mz()] Cluster

> 94 nodes · cohesion 0.04

## Key Concepts

- [test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L1) (31 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L104) (15 connections)
- [compute_mz()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L177) (14 connections)
- [welch_psd()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L68) (14 connections)
- [compute_momega()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L258) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L96) (11 connections)
- [labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L1) (11 connections)
- [compute_mp_sim()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L322) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L121) (10 connections)
- [gaussian_smooth_1d()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L145) (9 connections)
- [analyze()](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py#L52) (8 connections)
- [segment_stats()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L96) (8 connections)
- [_smooth_finite()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L163) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py#L35) (7 connections)
- [load_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L74) (6 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L68) (6 connections)
- [track_distance()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L89) (6 connections)
- [build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L1) (6 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L132) (6 connections)
- [analyse()](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L48) (6 connections)
- [_sine()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L32) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py#L109) (5 connections)
- [find_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L66) (5 connections)
- [check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L1) (5 connections)
- [build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L1) (5 connections)
- *... and 69 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Lidar {
        +build_trajectory_labels.py()
        +.__init__()
        +.scan()
        +.unit()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py](file:///home/holetown/resource_aware_exploration/scripts/field/verify_label_windows.py)
- [/home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py)

## Audit Trail

- EXTRACTED: 239 (62%)
- INFERRED: 145 (38%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
