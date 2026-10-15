# [ValueError & build()] Cluster

> 173 nodes · cohesion 0.02

## Key Concepts

- **ValueError** (120 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L125) (35 connections)
- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L223) (34 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (27 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (24 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (21 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [train()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L335) (16 connections)
- [validate_samples()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L5) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L80) (13 connections)
- [test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L1) (13 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (12 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (11 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L322) (10 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (10 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L267) (10 connections)
- *... and 148 more nodes in this community*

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
    class LifecycleNodeReadiness {
        +j100_first_motion_watchdog.py()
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
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/energy/status.py](file:///home/holetown/resource_aware_exploration/ml/energy/status.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/path_follow.py](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_final_train.py)

## Audit Trail

- EXTRACTED: 509 (49%)
- INFERRED: 535 (51%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
