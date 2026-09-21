# [load_backbone() & grid_size()] Cluster

> 30 nodes · cohesion 0.11

## Key Concepts

- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (12 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (9 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (9 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (9 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (7 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L1) (6 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L1) (5 connections)
- [test_real_model_loading_and_features()](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L36) (4 connections)
- [test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L68) (4 connections)
- [test_grid_size_rejects_non_multiples_and_too_small()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L24) (3 connections)
- [test_load_backbone_rejects_hash_mismatch_without_touching_torch_hub()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L58) (3 connections)
- [test_preprocess_matches_manual_imagenet_normalization()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L32) (3 connections)
- [test_preprocess_rejects_bad_shape_and_nonfinite()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L40) (3 connections)
- [Frozen DINOv2 (ViT-S/14) feature extraction. No fine-tuning; loads from a local](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (2 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L44) (2 connections)
- [ml/dinov2/features.py tests.  Real, network-free coverage: grid-size validation,](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (2 connections)
- [test_load_backbone_missing_paths_raise()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L50) (2 connections)
- [DINOv3 tiles the input into non-overlapping 16x16 patches; reject sizes that](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L17) (1 connections)
- [rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.     App](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L25) (1 connections)
- [DINOv2 tiles the input into non-overlapping 14x14 patches; reject sizes that](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L34) (1 connections)
- [Load the frozen pretrained ViT-S/16 from HuggingFace transformers.](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L39) (1 connections)
- [rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.     App](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L43) (1 connections)
- [x: (batch,3,H,W) normalized tensor, H=W a multiple of 16.     Returns (batch, nu](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L48) (1 connections)
- *... and 5 more nodes in this community*

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/dinov2/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py)

## Audit Trail

- EXTRACTED: 75 (68%)
- INFERRED: 36 (32%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
