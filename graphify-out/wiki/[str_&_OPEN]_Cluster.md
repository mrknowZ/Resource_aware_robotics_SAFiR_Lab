# [str & OPEN] Cluster

> 451 nodes · cohesion 0.01

## Key Concepts

- **str** (235 connections)
- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (185 connections)
- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (158 connections)
- [guard_outputs()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L10) (110 connections)
- [output_safety.py](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L1) (109 connections)
- [load()](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L37) (104 connections)
- [add_overwrite_argument()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L21) (78 connections)
- [.update()](file:///home/holetown/resource_aware_exploration/scripts/path_follow.py#L56) (75 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (47 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L59) (41 connections)
- [norm()](file:///home/holetown/resource_aware_exploration/scripts/field/check_registration_bev.py#L50) (34 connections)
- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L223) (34 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (27 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (24 connections)
- [consume_overwrite_flag()](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L25) (24 connections)
- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (24 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L120) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/real_costmap_routes.py#L49) (18 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_front_drone_pixels.py#L83) (17 connections)
- [load_calib()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L37) (17 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/strip_align_front_drone.py#L50) (16 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/check_front_camera_calibration.py#L75) (15 connections)
- [camera_pose()](file:///home/holetown/resource_aware_exploration/scripts/field/front_camera_model.py#L66) (15 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L44) (14 connections)
- *... and 426 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Lidar {
        +build_trajectory_labels.py()
        +.__init__()
        +.scan()
        +.unit()
    }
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

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/launch/terrain.launch.py)
- [/home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py](file:///home/holetown/resource_aware_exploration/scripts/analyze_drive_test.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)

## Audit Trail

- EXTRACTED: 1188 (35%)
- INFERRED: 2170 (65%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
