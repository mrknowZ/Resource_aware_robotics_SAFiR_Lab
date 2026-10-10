# [ValueError & sha256()] Cluster

> 188 nodes · cohesion 0.02

## Key Concepts

- **ValueError** (100 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (37 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123) (34 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (22 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (18 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (18 connections)
- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L149) (16 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (13 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L172) (12 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (10 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- [test_research_integrity.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L85) (10 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L38) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L59) (10 connections)
- [test_fixture_training_evaluation_and_integrity()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py#L41) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L43) (9 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- *... and 163 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Patches {
        +baseline.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
    }
    class LifecycleNodeReadiness {
        +j100_first_motion_watchdog.py()
    }
    class DinoV2Regressor {
        +regressor.py()
        +.__init__()
        +.forward()
    }
    class DinoV3Regressor {
        +regressor.py()
        +.__init__()
        +.forward()
    }
    class Patches {
        +regressor.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
        +regressor.py()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)

## Audit Trail

- EXTRACTED: 506 (49%)
- INFERRED: 519 (51%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
