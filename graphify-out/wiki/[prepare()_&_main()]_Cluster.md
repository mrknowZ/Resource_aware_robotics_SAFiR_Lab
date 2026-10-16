# [prepare() & main()] Cluster

> 126 nodes · cohesion 0.03

## Key Concepts

- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L223) (34 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (27 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (24 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [train()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L335) (16 connections)
- [validate_samples()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L5) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (14 connections)
- [mlp_head()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L172) (13 connections)
- [test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L1) (13 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (12 connections)
- [stage1()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L90) (11 connections)
- [dino_whole_frame.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L1) (11 connections)
- [deploy_figure()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L288) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L210) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py#L17) (10 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L322) (10 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (10 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L267) (10 connections)
- [make_kfold()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L238) (10 connections)
- [dinov2()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L57) (9 connections)
- *... and 101 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py](file:///home/holetown/resource_aware_exploration/scripts/field/backbone_comparison.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame_controls.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame_controls.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 394 (54%)
- INFERRED: 329 (46%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
