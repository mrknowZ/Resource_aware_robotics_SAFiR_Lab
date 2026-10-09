# [OPEN & main()] Cluster

> 89 nodes · cohesion 0.03

## Key Concepts

- [OPEN](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13) (105 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L104) (14 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (12 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L96) (11 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (8 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [load_passes()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L74) (6 connections)
- [Lidar](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L68) (6 connections)
- [build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py#L48) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py#L39) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py#L67) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py#L26) (5 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py#L34) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py#L61) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py#L1) (5 connections)
- [read_active_settings()](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py#L28) (5 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (5 connections)
- [.test_existing_results_latex_table_syntax()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L466) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (4 connections)
- [find_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L66) (4 connections)
- [read_table()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L51) (4 connections)
- [trapz_window()](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py#L88) (4 connections)
- *... and 64 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Lidar {
        +build_trajectory_labels.py()
        +.__init__()
        +.scan()
        +.unit()
    }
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

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/colour_ridge_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_outdoor_patch_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_trajectory_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py](file:///home/holetown/resource_aware_exploration/scripts/field/check_outdoor_tables.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_real_sim_labels.py)
- [/home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py](file:///home/holetown/resource_aware_exploration/scripts/field/compare_sessions.py)
- [/home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py](file:///home/holetown/resource_aware_exploration/scripts/field/make_block_folds.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/diagnose_and_set_spawn.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/monitor_spawn_agent.py)
- [/home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py](file:///home/holetown/resource_aware_exploration/scripts/hercules_diagnostics/step_by_step_solve.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py](file:///home/holetown/resource_aware_exploration/scripts/pc_contact_sheet.py)
- [/home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py](file:///home/holetown/resource_aware_exploration/scripts/run_cesium_cold_test.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py](file:///home/holetown/resource_aware_exploration/scripts/tt_strip_stats.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py](file:///home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py)

## Audit Trail

- EXTRACTED: 213 (53%)
- INFERRED: 192 (47%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
