# [main() & compute_mz()] Cluster

> 78 nodes · cohesion 0.05

## Key Concepts

- [test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L1) (31 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L120) (21 connections)
- [compute_mz()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L177) (15 connections)
- [welch_psd()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L68) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L104) (13 connections)
- [compute_momega()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L258) (13 connections)
- [labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L1) (11 connections)
- [compute_mp_sim()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L322) (11 connections)
- [gaussian_smooth_1d()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L145) (9 connections)
- [build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L1) (7 connections)
- [_smooth_finite()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L163) (7 connections)
- [load_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L82) (6 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L78) (6 connections)
- [build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L1) (6 connections)
- [band_power()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/labels.py#L132) (6 connections)
- [_sine()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L32) (6 connections)
- [find_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L74) (5 connections)
- [.unit()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L92) (5 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L59) (4 connections)
- [trapz_window()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L96) (4 connections)
- [maybe_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L57) (4 connections)
- [status.py](file:///home/holetown/resource_aware_exploration/ml/energy/status.py#L1) (4 connections)
- [energy_record()](file:///home/holetown/resource_aware_exploration/ml/energy/status.py#L7) (4 connections)
- [subtract_idle()](file:///home/holetown/resource_aware_exploration/ml/energy/status.py#L21) (4 connections)
- [test_band_power_sine_in_band()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py#L89) (4 connections)
- *... and 53 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 192 (59%)
- INFERRED: 131 (41%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
