# [prepare() & main()] Cluster

> 105 nodes · cohesion 0.04

## Key Concepts

- [test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L1) (31 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (27 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L120) (21 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [train()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L335) (16 connections)
- [compute_mz()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L177) (16 connections)
- [compute_momega()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L258) (14 connections)
- [welch_psd()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L68) (14 connections)
- [labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L1) (12 connections)
- [compute_mp_sim()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L322) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py#L17) (10 connections)
- [interval_labels()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py#L24) (10 connections)
- [gpu_labels()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L124) (9 connections)
- [report()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L422) (9 connections)
- [gaussian_smooth_1d()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L145) (9 connections)
- [test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py#L1) (8 connections)
- [sha()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L40) (8 connections)
- [front_images()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L172) (7 connections)
- [_smooth_finite()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L163) (7 connections)
- [interval_indices()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py#L7) (7 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L78) (6 connections)
- [build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L1) (6 connections)
- [rmse()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L409) (6 connections)
- [spatial_roles()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L66) (6 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L132) (6 connections)
- *... and 80 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/energy/status.py](file:///home/holetown/resource_aware_exploration/ml/energy/status.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 281 (58%)
- INFERRED: 203 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
