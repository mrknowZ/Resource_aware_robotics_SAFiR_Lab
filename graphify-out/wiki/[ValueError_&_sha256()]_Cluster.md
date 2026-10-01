# [ValueError & sha256()] Cluster

> 148 nodes · cohesion 0.03

## Key Concepts

- **ValueError** (66 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (28 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123) (24 connections)
- [j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1) (17 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (16 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L149) (15 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (14 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (13 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (11 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L172) (11 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L38) (10 connections)
- [StubBackbone](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L16) (10 connections)
- [test_fixture_training_evaluation_and_integrity()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py#L41) (10 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (9 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L43) (9 connections)
- [test_research_integrity.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L1) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L85) (9 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (9 connections)
- [build_model()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L97) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L59) (9 connections)
- [regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L1) (8 connections)
- *... and 123 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Patches {
        +baseline.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
    }
    class Predictor {
        +build_costmap.py()
        +.__init__()
        +.tensor()
        +.__call__()
    }
    class LifecycleNodeReadiness {
        +j100_first_motion_watchdog.py()
    }
    class LifecycleReadinessStatus {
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
    class StubBackbone {
        +stub_backbone.py()
        +.__init__()
        +.forward()
        +stub_backbone.py()
        +.forward_features()
    }
    class StubConfig {
        +stub_backbone.py()
        +.__init__()
    }
    class StubOutput {
        +stub_backbone.py()
        +.__init__()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/loro_cv.py](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py)

## Audit Trail

- EXTRACTED: 414 (53%)
- INFERRED: 362 (47%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
