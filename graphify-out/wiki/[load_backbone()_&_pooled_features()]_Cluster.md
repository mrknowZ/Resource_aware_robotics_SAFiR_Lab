# [load_backbone() & pooled_features()] Cluster

> 38 nodes · cohesion 0.09

## Key Concepts

- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (15 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (9 connections)
- [extract()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L50) (8 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (7 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L1) (6 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L1) (5 connections)
- [pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L91) (5 connections)
- [test_real_model_loading_and_features()](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L36) (5 connections)
- [test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L68) (5 connections)
- [.forward_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L28) (4 connections)
- [load_rgb()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L45) (3 connections)
- [test_grid_size_rejects_non_multiples_and_too_small()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L24) (3 connections)
- [test_load_backbone_rejects_hash_mismatch_without_touching_torch_hub()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L58) (3 connections)
- [test_preprocess_matches_manual_imagenet_normalization()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L32) (3 connections)
- [test_preprocess_rejects_bad_shape_and_nonfinite()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L40) (3 connections)
- [Frozen DINOv2 (ViT-S/14) feature extraction. No fine-tuning; loads from a local](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (2 connections)
- [_imagenet()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L77) (2 connections)
- [ridge_fit()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L83) (2 connections)
- [.forward()](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py#L59) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L44) (2 connections)
- *... and 13 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py)

## Audit Trail

- EXTRACTED: 95 (64%)
- INFERRED: 54 (36%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
