# [load() & main()] Cluster

> 52 nodes · cohesion 0.05

## Key Concepts

- [load()](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L41) (22 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L121) (9 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L79) (8 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [segment_stats()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L96) (6 connections)
- [analyse()](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L48) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (6 connections)
- [check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L1) (5 connections)
- [_m()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L67) (4 connections)
- [parse_segments()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L73) (4 connections)
- [track_distance()](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py#L89) (4 connections)
- [choose_heading()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L56) (4 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (4 connections)
- [validate_wp5_route_metrics_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L353) (4 connections)
- [depth_clearance()](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py#L52) (3 connections)
- [tick()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py#L26) (3 connections)
- [monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L1) (3 connections)
- [ra01_surface_repeatability.py](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L1) (3 connections)
- [reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L1) (3 connections)
- [read_active_settings()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L28) (3 connections)
- [tick()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L36) (3 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py#L78) (3 connections)
- [sector_clearances()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L27) (3 connections)
- [steering_from_angle()](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py#L99) (3 connections)
- *... and 27 more nodes in this community*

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
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py](file:///home/holetown/resource_aware_exploration/scripts/autonomous_avoid_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/check_capture.py](file:///home/holetown/resource_aware_exploration/scripts/check_capture.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py](file:///home/holetown/resource_aware_exploration/scripts/ra01_surface_repeatability.py)
- [/home/holetown/resource_aware_exploration/scripts/reactive_nav.py](file:///home/holetown/resource_aware_exploration/scripts/reactive_nav.py)
- [/home/holetown/resource_aware_exploration/scripts/record_human_drive.py](file:///home/holetown/resource_aware_exploration/scripts/record_human_drive.py)
- [/home/holetown/resource_aware_exploration/scripts/search_routes.py](file:///home/holetown/resource_aware_exploration/scripts/search_routes.py)

## Audit Trail

- EXTRACTED: 118 (70%)
- INFERRED: 51 (30%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
