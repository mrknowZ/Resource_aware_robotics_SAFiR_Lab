# [Parameters & load_backbone()] Cluster

> 86 nodes · cohesion 0.04

## Key Concepts

- [Parameters](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13) (26 connections)
- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (20 connections)
- [estimate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L53) (13 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (11 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [TerrainMapper](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L23) (9 connections)
- [extract()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L50) (9 connections)
- [test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L1) (8 connections)
- [transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L46) (7 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py#L1) (7 connections)
- [core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L1) (7 connections)
- [test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L1) (7 connections)
- [test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L1) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L91) (7 connections)
- [surface()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L7) (7 connections)
- [rotation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L35) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L1) (6 connections)
- [features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py#L1) (6 connections)
- [.receive()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L51) (6 connections)
- [head()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L312) (6 connections)
- [test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py#L1) (5 connections)
- [node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L1) (5 connections)
- [pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L1) (5 connections)
- *... and 61 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
    Parameters --> TerrainMapper
    TerrainMapper --> Parameters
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
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_frame_features.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py)

## Audit Trail

- EXTRACTED: 202 (55%)
- INFERRED: 168 (45%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
