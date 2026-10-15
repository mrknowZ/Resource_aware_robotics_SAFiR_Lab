# [load_backbone() & main()] Cluster

> 91 nodes · cohesion 0.04

## Key Concepts

- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (20 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L190) (14 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (13 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L140) (13 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L69) (11 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L63) (9 connections)
- [extract()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L50) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py#L75) (8 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (7 connections)
- [s3_result_figures.py](file:///home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py#L1) (7 connections)
- [slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L91) (7 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L1) (6 connections)
- [lidar_baseline_eval.py](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L118) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L68) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L105) (6 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L1) (5 connections)
- [colour_ridge_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py#L1) (5 connections)
- [pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L1) (5 connections)
- *... and 66 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Session {
        +register_sessions_lidar.py()
        +.__init__()
        +.pose()
        +.structure()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/dinov2/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py](file:///home/holetown/resource_aware_exploration/scripts/field/lidar_baseline_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py](file:///home/holetown/resource_aware_exploration/scripts/field/s3_result_figures.py)
- [/home/holetown/resource_aware_exploration/scripts/field/slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py)

## Audit Trail

- EXTRACTED: 261 (68%)
- INFERRED: 123 (32%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
