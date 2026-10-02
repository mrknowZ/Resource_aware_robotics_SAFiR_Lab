# [Parameters & estimate()] Cluster

> 41 nodes · cohesion 0.09

## Key Concepts

- [Parameters](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13) (23 connections)
- [estimate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L53) (12 connections)
- [TerrainMapper](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L23) (9 connections)
- [test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L1) (8 connections)
- [transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L46) (7 connections)
- [core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L1) (7 connections)
- [test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L1) (7 connections)
- [test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L1) (7 connections)
- [.receive()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L51) (6 connections)
- [rotation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L35) (5 connections)
- [node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L1) (5 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L24) (4 connections)
- [test_surface_mesh_generation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L111) (4 connections)
- [surface()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L7) (4 connections)
- [message()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L23) (4 connections)
- [visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py#L1) (3 connections)
- [test_estimate_flat_ground()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L48) (3 connections)
- [test_estimate_steep_slope_obstacle()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L72) (3 connections)
- [test_estimate_step_discontinuity()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L96) (3 connections)
- [test_rotation_and_transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L27) (3 connections)
- [test_flat_surface_and_unknown()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L17) (3 connections)
- [test_invalid_parameters_and_bounds()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L55) (3 connections)
- [test_known_ramp_measures_grade_and_threshold()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L24) (3 connections)
- [test_vertical_obstacle_and_step_are_hazardous()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L32) (3 connections)
- [mapper()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L14) (3 connections)
- *... and 16 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py)

## Audit Trail

- EXTRACTED: 93 (53%)
- INFERRED: 81 (47%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
