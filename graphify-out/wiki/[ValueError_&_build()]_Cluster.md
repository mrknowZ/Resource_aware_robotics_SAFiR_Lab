# [ValueError & build()] Cluster

> 196 nodes · cohesion 0.02

## Key Concepts

- **ValueError** (120 connections)
- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L223) (35 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L125) (35 connections)
- [hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L1) (26 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (21 connections)
- [build_images_manifest()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L401) (21 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [validate_samples()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L5) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/drone_tilt_registration_check.py#L96) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [test_tilt_projection.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py#L1) (14 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (14 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py#L32) (12 connections)
- [nadir_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L263) (12 connections)
- [tilted_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L338) (11 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (11 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L322) (10 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (10 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L267) (10 connections)
- *... and 171 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Predictor {
        +build_costmap.py()
        +.__init__()
        +._init_paper()
        +._paper_batch()
        +.tensor()
        +.__call__()
    }
    class ImageStore {
        +paper_protocol_cv.py()
        +.__init__()
        +.add()
        +.stack()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_tilt_projection.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/energy/status.py](file:///home/holetown/resource_aware_exploration/ml/energy/status.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py](file:///home/holetown/resource_aware_exploration/scripts/check_homography_alignment.py)
- [/home/holetown/resource_aware_exploration/scripts/drone_tilt_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/drone_tilt_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py)
- [/home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py](file:///home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 555 (50%)
- INFERRED: 561 (50%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
