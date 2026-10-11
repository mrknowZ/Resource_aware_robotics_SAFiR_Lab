# [main() & main()] Cluster

> 55 nodes · cohesion 0.06

## Key Concepts

- [build_test_track.py](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L1) (22 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L49) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L395) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L67) (13 connections)
- [ground_survey()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L175) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera_motion.py#L47) (6 connections)
- [Rec](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L35) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L79) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/start_cesium_sim.py#L65) (5 connections)
- [collision_z()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L284) (4 connections)
- [depth_points()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L157) (4 connections)
- [drone_state()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L126) (4 connections)
- [move_drone()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L141) (4 connections)
- [place_strip()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L345) (4 connections)
- [place()](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py#L59) (4 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L36) (4 connections)
- [clear_vehicle()](file:///home/holetown/resource_aware_exploration/scripts/hercules_preflight_clear_spawn.py#L47) (4 connections)
- [_blocked()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L280) (3 connections)
- [collision_survey()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L298) (3 connections)
- [imu_rate()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L381) (3 connections)
- [ned_to_geopoint()](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py#L272) (3 connections)
- [ground_H()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L62) (3 connections)
- [.img()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L54) (3 connections)
- [check_front_camera_calibration.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L1) (3 connections)
- [hercules_preflight_clear_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_preflight_clear_spawn.py#L1) (3 connections)
- *... and 30 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Rec {
        +check_front_camera_calibration.py()
        +.__init__()
        +.pose()
        +.img()
        +.straight()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/build_test_track.py](file:///home/holetown/resource_aware_exploration/scripts/build_test_track.py)
- [/home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py](file:///home/holetown/resource_aware_exploration/scripts/capture_landscape_runs.py)
- [/home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera_motion.py](file:///home/holetown/resource_aware_exploration/scripts/field/calibrate_front_camera_motion.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_preflight_clear_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_preflight_clear_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/pin_until_ground.py](file:///home/holetown/resource_aware_exploration/scripts/pin_until_ground.py)
- [/home/holetown/resource_aware_exploration/scripts/start_cesium_sim.py](file:///home/holetown/resource_aware_exploration/scripts/start_cesium_sim.py)

## Audit Trail

- EXTRACTED: 158 (77%)
- INFERRED: 46 (23%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
