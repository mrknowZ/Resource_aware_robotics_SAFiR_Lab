# [read() & inspect_bag()] Cluster

> 95 nodes · cohesion 0.03

## Key Concepts

- [read()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L21) (24 connections)
- [inspect_bag()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L35) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L134) (12 connections)
- [Listener](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L43) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L37) (11 connections)
- [count()](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L39) (10 connections)
- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [Mp4](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L29) (9 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (9 connections)
- [parse()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L95) (8 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L1) (7 connections)
- [photo()](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py#L25) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py#L44) (6 connections)
- [.samples()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L58) (6 connections)
- [field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py#L1) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [.test_existing_results_latex_table_syntax()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L466) (6 connections)
- [.boxes()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L35) (5 connections)
- [.child()](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py#L49) (5 connections)
- [audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L1) (5 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py#L56) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L130) (4 connections)
- *... and 70 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Mp4 {
        +extract_dji_telemetry.py()
        +.__init__()
        +.boxes()
        +.child()
        +.tracks()
        +.samples()
        +.handler()
        +.stsd_format()
    }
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
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/tests/test_audit.py)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/src/j100_map_freshness_probe.cpp)
- [/home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/resource_aware_bringup/test/test_watchdog_stop_confirmation.py)
- [/home/holetown/resource_aware_exploration/scripts/ask_local.py](file:///home/holetown/resource_aware_exploration/scripts/ask_local.py)
- [/home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py](file:///home/holetown/resource_aware_exploration/scripts/field/annotate_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py](file:///home/holetown/resource_aware_exploration/scripts/field/battery_path_energy.py)
- [/home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py](file:///home/holetown/resource_aware_exploration/scripts/field/extract_dji_telemetry.py)
- [/home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/field/field_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_style_figures.py](file:///home/holetown/resource_aware_exploration/scripts/paper_style_figures.py)

## Audit Trail

- EXTRACTED: 237 (69%)
- INFERRED: 107 (31%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
