# [main() & main()] Cluster

> 101 nodes · cohesion 0.04

## Key Concepts

- [.run()](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py#L144) (35 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [validate_samples()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L5) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (14 connections)
- [test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L1) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (12 connections)
- [sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py#L1) (11 connections)
- [test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py#L1) (10 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L322) (10 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (10 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L267) (10 connections)
- [make_kfold()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L238) (10 connections)
- [.add()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L206) (9 connections)
- [to_model_input()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L227) (9 connections)
- [._init_paper()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L93) (8 connections)
- [sample()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py#L8) (8 connections)
- [validate_folds()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L26) (7 connections)
- [ImageStore](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L199) (7 connections)
- [sha256_file()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L100) (7 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (7 connections)
- [head()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L312) (6 connections)
- [_val_split()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L259) (6 connections)
- *... and 76 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Predictor {
        +build_costmap.py()
        +.__init__()
        +._init_paper()
        +._paper_batch()
        +.tensor()
        +.__call__()
    }
    class ImageStore {
        +paper_protocol_cv.py()
        +.__init__()
        +.add()
        +.stack()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py)
- [/home/holetown/resource_aware_exploration/ml/energy/battery.py](file:///home/holetown/resource_aware_exploration/ml/energy/battery.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/field/tests/test_scientific_boundaries.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/sim_status.py](file:///home/holetown/resource_aware_exploration/scripts/sim_status.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py)

## Audit Trail

- EXTRACTED: 302 (60%)
- INFERRED: 203 (40%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
