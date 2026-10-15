# [Parameters & train()] Cluster

> 95 nodes · cohesion 0.04

## Key Concepts

- [Parameters](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13) (26 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (21 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (21 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L155) (16 connections)
- [estimate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L53) (13 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L178) (12 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L38) (10 connections)
- [StubBackbone](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L16) (10 connections)
- [test_fixture_training_evaluation_and_integrity()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py#L41) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L43) (9 connections)
- [TerrainMapper](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L23) (9 connections)
- [build_model()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L97) (9 connections)
- [regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L1) (8 connections)
- [regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py#L1) (8 connections)
- [test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L1) (8 connections)
- [DinoV2Regressor](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L64) (8 connections)
- [test_fixture_training_evaluation_and_integrity()](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py#L25) (8 connections)
- [test_evaluate_rejects_backbone_stub_mismatch()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py#L81) (8 connections)
- [model()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L64) (7 connections)
- [normalization()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L22) (7 connections)
- [transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L46) (7 connections)
- [core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L1) (7 connections)
- [test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L1) (7 connections)
- *... and 70 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Patches {
        +baseline.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
    }
    class Parameters {
        +core.py()
        +.__post_init__()
    }
    class TerrainMapper {
        +node.py()
        +.__init__()
        +.receive()
        +.publish()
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
    Parameters --> TerrainMapper
    TerrainMapper --> Parameters
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py)

## Audit Trail

- EXTRACTED: 267 (56%)
- INFERRED: 213 (44%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
