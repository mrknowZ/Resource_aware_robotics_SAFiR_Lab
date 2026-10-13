# [build_experiments_index() & build_results_index()] Cluster

> 62 nodes · cohesion 0.06

## Key Concepts

- [index_records.py](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L1) (28 connections)
- [build_experiments_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L426) (21 connections)
- [build_results_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L576) (10 connections)
- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [build_datasets_index()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L665) (9 connections)
- [search()](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py#L215) (9 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [load_json()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L80) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [md_cell()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L87) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [.test_existing_results_latex_table_syntax()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L466) (6 connections)
- [first_git_date()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L108) (5 connections)
- [folder_note()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L372) (5 connections)
- [git_tracked_counts()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L118) (5 connections)
- [load_sessions()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L200) (5 connections)
- [results_status()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L534) (5 connections)
- [citation_texts()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L393) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L706) (4 connections)
- [shorten()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L165) (4 connections)
- [cited_in()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L419) (3 connections)
- [count_files()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L133) (3 connections)
- [date_from_name()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L99) (3 connections)
- [environment()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L231) (3 connections)
- [first_heading_and_paragraph()](file:///home/holetown/resource_aware_exploration/scripts/index_records.py#L141) (3 connections)
- *... and 37 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py](file:///home/holetown/resource_aware_exploration/ml/costmap/multiobjective.py)
- [/home/holetown/resource_aware_exploration/scripts/index_records.py](file:///home/holetown/resource_aware_exploration/scripts/index_records.py)

## Audit Trail

- EXTRACTED: 211 (86%)
- INFERRED: 35 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
