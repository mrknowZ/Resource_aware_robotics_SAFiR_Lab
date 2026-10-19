# [build_experiments_index() & Listener] Cluster

> 81 nodes · cohesion 0.04

## Key Concepts

- [index_records.py](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L1) (28 connections)
- [build_experiments_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L426) (21 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (10 connections)
- [build_results_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L576) (10 connections)
- [build_datasets_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L665) (9 connections)
- [search()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L215) (9 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (9 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [load_json()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L80) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py#L44) (6 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [md_cell()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L87) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [.test_existing_results_latex_table_syntax()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L466) (6 connections)
- [first_git_date()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L108) (5 connections)
- [folder_note()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L372) (5 connections)
- [git_tracked_counts()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L118) (5 connections)
- [load_sessions()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L200) (5 connections)
- [results_status()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L534) (5 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (5 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py#L28) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L222) (4 connections)
- [j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp#L1) (4 connections)
- [citation_texts()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L393) (4 connections)
- *... and 56 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +field_dashboard.py()
        +.do_GET()
        +.log_message()
    }
    class Listener {
        +field_dashboard.py()
        +.__init__()
        +.imu()
        +.odom()
        +.gps()
        +.bat()
        +.img()
        +.att()
        +.cmd()
    }
    class MapFreshnessProbe {
        +j100_map_freshness_probe.cpp()
        +.MapFreshnessProbe()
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

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/index_records.py](file:///home/holetown/resource_aware_exploration/scripts/index_records.py)

## Audit Trail

- EXTRACTED: 266 (86%)
- INFERRED: 44 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
