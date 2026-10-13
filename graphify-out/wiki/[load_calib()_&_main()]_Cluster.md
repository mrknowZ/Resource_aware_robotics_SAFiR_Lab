# [load_calib() & main()] Cluster

> 43 nodes · cohesion 0.08

## Key Concepts

- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L75) (15 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L66) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L55) (12 connections)
- [.pose()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L57) (10 connections)
- [test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py#L36) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L86) (8 connections)
- [project()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L74) (8 connections)
- [selftest()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L73) (7 connections)
- [Rec](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L43) (6 connections)
- [mount_from_corners()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L39) (5 connections)
- [rot()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L30) (5 connections)
- [camera_mount_from_chessboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L1) (5 connections)
- [calibration()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L15) (5 connections)
- [test_fresh_pairing_preserves_sample_labels_groups_and_pixels()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L85) (5 connections)
- [intrinsics()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L34) (4 connections)
- [.__init__()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L44) (4 connections)
- [check_front_camera_calibration.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L1) (4 connections)
- [check_registration_bev.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L1) (4 connections)
- [front_camera_model.py](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L1) (4 connections)
- [test_legacy_pose_parity_and_six_axis_effect()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L45) (4 connections)
- [test_pairing_refuses_all_existing_destinations_before_input_io()](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L61) (4 connections)
- [mount_from_upright_board()](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py#L55) (3 connections)
- [ground_H()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L70) (3 connections)
- *... and 18 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_pairs.py)
- [/home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/camera_mount_from_chessboard.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py)
- [/home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py)

## Audit Trail

- EXTRACTED: 111 (53%)
- INFERRED: 99 (47%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
