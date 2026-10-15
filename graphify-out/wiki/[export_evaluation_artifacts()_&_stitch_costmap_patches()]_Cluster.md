# [export_evaluation_artifacts() & stitch_costmap_patches()] Cluster

> 44 nodes · cohesion 0.06

## Key Concepts

- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (16 connections)
- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (7 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L1) (5 connections)
- [test_visualize_invalid_costmap_raises()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L146) (5 connections)
- [test_visualize_start_equals_goal()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L122) (5 connections)
- [__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py#L1) (4 connections)
- [visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L1) (4 connections)
- [_get_git_commit()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L26) (4 connections)
- [_build_mlp_head()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L120) (3 connections)
- [run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L1) (3 connections)
- [build_parser()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L46) (3 connections)
- [.test_disjoint_patches_unobserved_masking()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L139) (3 connections)
- [.test_multi_patch_weighted_accumulation_accuracy()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L214) (3 connections)
- [.test_negative_world_coordinates()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L188) (3 connections)
- [.test_non_overlapping_abutting_bounding_boxes()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L168) (3 connections)
- [.test_stitching_invalid_inputs_raise_value_error()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L243) (3 connections)
- [test_stitch_costmap_patches_weighted_accumulation()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L80) (3 connections)
- [_dummy_results()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L25) (3 connections)
- [costmap_to_world_coords()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L21) (2 connections)
- [Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (2 connections)
- [parse_coord()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L35) (2 connections)
- *... and 19 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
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
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)

## Audit Trail

- EXTRACTED: 93 (69%)
- INFERRED: 42 (31%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
