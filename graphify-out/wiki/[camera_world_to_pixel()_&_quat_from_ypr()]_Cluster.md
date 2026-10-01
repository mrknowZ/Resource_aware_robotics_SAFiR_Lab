# [camera_world_to_pixel() & quat_from_ypr()] Cluster

> 24 nodes · cohesion 0.12

## Key Concepts

- [camera_world_to_pixel()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L34) (8 connections)
- [test_front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L1) (7 connections)
- [quat_from_ypr()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L12) (6 connections)
- [build_front_images()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L54) (5 connections)
- [quat_wxyz_to_matrix()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L23) (5 connections)
- [front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L1) (5 connections)
- [px()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L20) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py#L30) (4 connections)
- [test_aligned_patch_through_bev_reads_the_right_ground()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L51) (4 connections)
- [test_optical_axis_meets_ground_at_h_over_tan_pitch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L30) (4 connections)
- [test_yaw_east()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L44) (4 connections)
- [test_homography_north_up_east_right()](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py#L16) (3 connections)
- [test_rotation_matrix_is_orthonormal()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L25) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_mosaic.py#L24) (3 connections)
- [ground_distance_ahead()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L48) (2 connections)
- [Bird's-eye view (BEV) of the ground from the robot's front camera, for the paper](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L1) (1 connections)
- [Rotation matrix (body -> world) of a unit quaternion.](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L24) (1 connections)
- [Homography (E, N, 1) -> (u, v, w) for ground points on the horizontal plane z =](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L35) (1 connections)
- [Horizontal distance (m) from the camera to a ground point, and whether it projec](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L49) (1 connections)
- [Manifest entries for a capture's front-camera frames (front_camera_logger.py out](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L55) (1 connections)
- [build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py#L1) (1 connections)
- [tt_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/tt_mosaic.py#L1) (1 connections)
- [Tests of ml/aerial_features/front_bev.py against geometry known in advance. Run:](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L1) (1 connections)
- [AirSim/NED convention: q = Rz(yaw) Ry(pitch) Rx(roll); pitch < 0 = nose down.](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py#L13) (1 connections)

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_mosaic.py](file:///home/holetown/resource_aware_exploration/scripts/tt_mosaic.py)

## Audit Trail

- EXTRACTED: 55 (71%)
- INFERRED: 22 (29%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
