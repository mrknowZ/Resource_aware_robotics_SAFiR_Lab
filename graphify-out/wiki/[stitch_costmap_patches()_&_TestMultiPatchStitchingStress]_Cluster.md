# [stitch_costmap_patches() & TestMultiPatchStitchingStress] Cluster

> 44 nodes · cohesion 0.05

## Key Concepts

- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L1) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [TestArtifactValidation](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L436) (6 connections)
- [.test_artifact_export_with_varied_parameters()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L495) (5 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py#L1) (4 connections)
- [visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L1) (4 connections)
- [validate_wp5_route_metrics_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L353) (4 connections)
- [_get_git_commit()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L26) (4 connections)
- [_build_mlp_head()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L120) (3 connections)
- [Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py#L1) (3 connections)
- [.test_existing_results_json_schema()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L439) (3 connections)
- [.test_disjoint_patches_unobserved_masking()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L139) (3 connections)
- [.test_multi_patch_weighted_accumulation_accuracy()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L214) (3 connections)
- [.test_negative_world_coordinates()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L188) (3 connections)
- [.test_non_overlapping_abutting_bounding_boxes()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L168) (3 connections)
- [.test_stitching_invalid_inputs_raise_value_error()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L243) (3 connections)
- [test_stitch_costmap_patches_weighted_accumulation()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L80) (3 connections)
- [costmap_to_world_coords()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L21) (2 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py#L1) (2 connections)
- [.test_existing_results_latex_table_syntax()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L466) (2 connections)
- [.test_existing_results_png_dpi_and_dimensions()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L450) (2 connections)
- [WP5 Costmap Ingestion, Projection, Stitching, and Integrity Validation.  Parses](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (1 connections)
- [Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L121) (1 connections)
- *... and 19 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py](file:///home/holetown/resource_aware_exploration/ml/terrain_costs/__init__.py)

## Audit Trail

- EXTRACTED: 96 (86%)
- INFERRED: 16 (14%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
