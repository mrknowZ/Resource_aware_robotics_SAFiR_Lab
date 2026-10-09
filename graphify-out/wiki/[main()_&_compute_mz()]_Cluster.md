# [main() & compute_mz()] Cluster

> 71 nodes · cohesion 0.05

## Key Concepts

- [test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L1) (31 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L104) (14 connections)
- [compute_mz()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L177) (14 connections)
- [welch_psd()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L68) (14 connections)
- [compute_momega()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L258) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L96) (11 connections)
- [labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L1) (11 connections)
- [compute_mp_sim()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L322) (11 connections)
- [gaussian_smooth_1d()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L145) (8 connections)
- [_smooth_finite()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L163) (7 connections)
- [load_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L74) (6 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L68) (6 connections)
- [build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L1) (6 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L132) (6 connections)
- [_sine()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L32) (6 connections)
- [build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L1) (5 connections)
- [find_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L66) (4 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L51) (4 connections)
- [trapz_window()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L88) (4 connections)
- [.unit()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L82) (4 connections)
- [maybe_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L47) (4 connections)
- [test_band_power_sine_in_band()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L89) (4 connections)
- [test_band_power_sine_out_of_band()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L96) (4 connections)
- [cumdist()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L84) (3 connections)
- [.scan()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L77) (3 connections)
- *... and 46 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)

## Audit Trail

- EXTRACTED: 180 (63%)
- INFERRED: 106 (37%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
