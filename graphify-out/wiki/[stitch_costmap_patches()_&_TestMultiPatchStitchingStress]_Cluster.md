# [stitch_costmap_patches() & TestMultiPatchStitchingStress] Cluster

> 22 nodes · cohesion 0.11

## Key Concepts

- [stitch_costmap_patches()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L42) (9 connections)
- [TestMultiPatchStitchingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L136) (7 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [_build_mlp_head()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L120) (3 connections)
- [.test_disjoint_patches_unobserved_masking()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L139) (3 connections)
- [.test_multi_patch_weighted_accumulation_accuracy()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L214) (3 connections)
- [.test_negative_world_coordinates()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L188) (3 connections)
- [.test_non_overlapping_abutting_bounding_boxes()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L168) (3 connections)
- [.test_stitching_invalid_inputs_raise_value_error()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L243) (3 connections)
- [test_stitch_costmap_patches_weighted_accumulation()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L80) (3 connections)
- [costmap_to_world_coords()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L21) (2 connections)
- [Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py#L1) (2 connections)
- [Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L121) (1 connections)
- [Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L28) (1 connections)
- [Blends overlapping 2D terrain cost patches using weighted averaging into a globa](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L48) (1 connections)
- [Stress tests for multi-patch stitching across complex geometries.](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L137) (1 connections)
- [Disjoint patches separated by a spatial gap: unobserved cells must be inf.](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L140) (1 connections)
- [Adjacent abutting patches without overlap must stitch cleanly without index erro](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L169) (1 connections)
- [Patches located in negative world coordinates must be handled seamlessly.](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L189) (1 connections)
- [Verify exact arithmetic mean in regions covered by 1, 2, and 3 overlapping patch](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L215) (1 connections)
- [Stitching must reject empty lists, length mismatches, and non-finite patches.](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L244) (1 connections)
- [Test multi-patch stitching with weighted accumulation and unobserved cell maskin](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L81) (1 connections)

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

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)

## Audit Trail

- EXTRACTED: 44 (77%)
- INFERRED: 13 (23%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
