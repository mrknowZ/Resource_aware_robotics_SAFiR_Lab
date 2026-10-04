# [ValueError & load_dino_costmap()] Cluster

> 129 nodes · cohesion 0.03

## Key Concepts

- **ValueError** (82 connections)
- [load_dino_costmap()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134) (29 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L459) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (17 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (15 connections)
- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L221) (14 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L337) (12 connections)
- [test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py#L1) (10 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (9 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L307) (9 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (8 connections)
- [make_kfold()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L236) (8 connections)
- [to_model_input()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L225) (8 connections)
- [TestInputShapeAndAnomalyStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L264) (8 connections)
- [TestZeroVarianceStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L59) (8 connections)
- [test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py#L1) (7 connections)
- [ImageStore](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L197) (7 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L204) (7 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L260) (7 connections)
- [costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L1) (6 connections)
- [head()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L297) (6 connections)
- [sha256_file()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L100) (6 connections)
- [_val_split()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L252) (6 connections)
- *... and 104 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class ImageStore {
        +paper_protocol_cv.py()
        +.__init__()
        +.add()
        +.stack()
    }
    class TestInputShapeAndAnomalyStress {
        +test_adversarial_stress.py()
        +.test_non_square_token_counts_raise_runtime_error()
        +.test_unsupported_tensor_dimensions()
        +.test_nan_and_inf_detection()
        +.test_out_of_range_costs_clipping()
        +.test_quarantine_path_strictly_prohibited()
        +.test_fixture_without_allow_fixture_prohibited()
    }
    class TestZeroVarianceStress {
        +test_adversarial_stress.py()
        +.test_strictly_flat_arrays_rejected()
        +.test_std_below_min_acceptable_variance_rejected()
        +.test_std_exactly_at_threshold_rejected()
        +.test_single_pixel_perturbation_rejected()
        +.test_out_of_bounds_clipping_to_constant_rejected()
        +.test_valid_variance_accepted()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/costmap.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 320 (54%)
- INFERRED: 277 (46%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
