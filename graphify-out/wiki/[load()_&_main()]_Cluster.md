# [load() & main()] Cluster

> 64 nodes · cohesion 0.04

## Key Concepts

- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39) (28 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L71) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (9 connections)
- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L1) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [choose_heading()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py#L40) (4 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (4 connections)
- [validate_wp5_route_metrics_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L353) (4 connections)
- [style()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L30) (3 connections)
- [windows()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L53) (3 connections)
- [depth_clearance()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L52) (3 connections)
- [tick()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py#L26) (3 connections)
- [monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L1) (3 connections)
- [reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L1) (3 connections)
- [read_active_settings()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L28) (3 connections)
- [tick()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L36) (3 connections)
- [sector_clearances()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L27) (3 connections)
- [steering_from_angle()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L99) (3 connections)
- [tick()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py#L22) (3 connections)
- *... and 39 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class TestArtifactValidation {
        +test_adversarial_stress.py()
        +.test_existing_results_json_schema()
        +.test_existing_results_png_dpi_and_dimensions()
        +.test_existing_results_latex_table_syntax()
        +.test_artifact_export_with_varied_parameters()
    }
    class TestMultiPatchStitchingStress {
        +test_adversarial_stress.py()
        +.test_disjoint_patches_unobserved_masking()
        +.test_non_overlapping_abutting_bounding_boxes()
        +.test_negative_world_coordinates()
        +.test_multi_patch_weighted_accumulation_accuracy()
        +.test_stitching_invalid_inputs_raise_value_error()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py)
- [/home/holetown/resource_aware_exploration/scripts/record_human_drive.py](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py)
- [/home/holetown/resource_aware_exploration/scripts/search_routes.py](file:///home/holetown/resource_aware_exploration/scripts/search_routes.py)

## Audit Trail

- EXTRACTED: 135 (66%)
- INFERRED: 70 (34%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
