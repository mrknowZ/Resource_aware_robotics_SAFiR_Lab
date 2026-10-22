# [load_backbone() & main()] Cluster

> 76 nodes · cohesion 0.04

## Key Concepts

- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (20 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L190) (14 connections)
- [solve()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L140) (14 connections)
- [register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L1) (13 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L69) (11 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [extract()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L50) (9 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (7 connections)
- [slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L91) (7 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L1) (6 connections)
- [peaks()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L118) (6 connections)
- [.structure()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L68) (6 connections)
- [to_enu()](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L105) (6 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L1) (5 connections)
- [pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L1) (5 connections)
- [model_record()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py#L4) (5 connections)
- [Session](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py#L54) (5 connections)
- [test_real_model_loading_and_features()](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L36) (5 connections)
- [test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L68) (5 connections)
- [backbone()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py#L26) (4 connections)
- *... and 51 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py)
- [/home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py](file:///home/holetown/resource_aware_exploration/scripts/field/register_sessions_lidar.py)
- [/home/holetown/resource_aware_exploration/scripts/field/slope_check.py](file:///home/holetown/resource_aware_exploration/scripts/field/slope_check.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py)

## Audit Trail

- EXTRACTED: 212 (67%)
- INFERRED: 106 (33%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
