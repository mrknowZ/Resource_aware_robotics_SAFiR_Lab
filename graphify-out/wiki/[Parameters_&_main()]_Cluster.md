# [Parameters & main()] Cluster

> 74 nodes · cohesion 0.05

## Key Concepts

- [Parameters](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13) (25 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [.destroy_node()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py#L589) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L133) (14 connections)
- [estimate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L53) (12 connections)
- [TerrainMapper](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L23) (9 connections)
- [test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py#L1) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py#L38) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L27) (7 connections)
- [transform()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L46) (7 connections)
- [test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py#L1) (7 connections)
- [core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L1) (7 connections)
- [test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L1) (7 connections)
- [test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L1) (7 connections)
- [test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py#L1) (7 connections)
- [.receive()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L51) (7 connections)
- [decode_rgb()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py#L13) (5 connections)
- [rotation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L35) (5 connections)
- [node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L1) (5 connections)
- [represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L1) (5 connections)
- [astar()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L45) (5 connections)
- [message()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py#L23) (5 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py#L24) (4 connections)
- [cluster()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L18) (4 connections)
- [test_surface_mesh_generation()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py#L111) (4 connections)
- *... and 49 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_cleanup.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/node.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/visualization.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_core.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_geometry.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_ros_messages.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py](file:///home/holetown/resource_aware_exploration/scripts/field/lane_drive_operator.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_record_outdoor.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 160 (50%)
- INFERRED: 163 (50%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
