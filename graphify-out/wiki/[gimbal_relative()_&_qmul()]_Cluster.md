# [gimbal_relative() & qmul()] Cluster

> 40 nodes · cohesion 0.09

## Key Concepts

- [gimbal_relative()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L60) (10 connections)
- [qmul()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L22) (9 connections)
- [gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L1) (9 connections)
- [ReadOnlyLidar](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L29) (8 connections)
- [hercules_readonly.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L1) (8 connections)
- [optical_axis_tilt_deg()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L68) (7 connections)
- [q_axis()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L36) (7 connections)
- [.vehicles()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L121) (7 connections)
- [body()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L12) (7 connections)
- [rotate()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L106) (6 connections)
- [test_gimbal_cancels_roll_and_pitch_and_keeps_yaw()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L24) (6 connections)
- [q()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py#L8) (6 connections)
- [nadir_world()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L55) (5 connections)
- [rotate()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L49) (5 connections)
- [test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L1) (5 connections)
- [test_body_fixed_mount_is_nadir_only_when_level()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L18) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L150) (4 connections)
- [nwu_quat()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L101) (4 connections)
- [test_vehicle_markers.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py#L1) (4 connections)
- [test_level_drone_needs_the_normal_mount()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py#L34) (4 connections)
- [test_identity_keeps_wheel_offsets()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py#L19) (4 connections)
- [test_ned_heading_east_becomes_nwu_yaw_minus_90()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py#L12) (4 connections)
- [qconj()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L32) (3 connections)
- [yaw_of()](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py#L43) (3 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py#L30) (3 connections)
- *... and 15 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class ReadOnlyLidar {
        +hercules_readonly.py()
        +.__init__()
        +.poll()
        +.mesh()
        +.vehicles()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/hercules_readonly.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/test/test_vehicle_markers.py)
- [/home/holetown/resource_aware_exploration/scripts/gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/gimbal.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_gimbal.py)

## Audit Trail

- EXTRACTED: 116 (71%)
- INFERRED: 47 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
