# [ValueError & prepare()] Cluster

> 132 nodes · cohesion 0.03

## Key Concepts

- **ValueError** (119 connections)
- [prepare()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L191) (27 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L1) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L1) (16 connections)
- [train()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L335) (16 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (14 connections)
- [LifecycleReadinessMonitor](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py#L99) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py#L17) (10 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L322) (10 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (10 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L267) (10 connections)
- [make_kfold()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L238) (10 connections)
- [interval_labels()](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py#L24) (10 connections)
- [gpu_labels()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L124) (9 connections)
- [report()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L422) (9 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L206) (9 connections)
- [to_model_input()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L227) (9 connections)
- [._init_paper()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L93) (8 connections)
- [test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py#L1) (8 connections)
- [sha()](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py#L40) (8 connections)
- *... and 107 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class LifecycleNodeReadiness {
        +j100_first_motion_watchdog.py()
    }
    class LifecycleReadinessMonitor {
        +j100_first_motion_watchdog.py()
        +.__init__()
        +.poll()
        +._poll_entry()
        +._consume_response()
        +._has_fresh_active_response()
        +.initialization_timed_out()
        +.snapshot()
    }
    class LifecycleReadinessStatus {
        +j100_first_motion_watchdog.py()
    }
    class ImageStore {
        +paper_protocol_cv.py()
        +.__init__()
        +.add()
        +.stack()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/energy/status.py](file:///home/holetown/resource_aware_exploration/ml/energy/status.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/windows.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/scripts/j100_first_motion_watchdog.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_lifecycle.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py](file:///home/holetown/resource_aware_exploration/scripts/field/jackal_window_sensitivity.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_jackal_patch_study.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 400 (53%)
- INFERRED: 361 (47%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
