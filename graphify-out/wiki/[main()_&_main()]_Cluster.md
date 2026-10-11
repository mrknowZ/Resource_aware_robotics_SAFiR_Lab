# [main() & main()] Cluster

> 56 nodes · cohesion 0.07

## Key Concepts

- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L221) (23 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L459) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (14 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L337) (13 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (11 connections)
- [dino_extractor()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L307) (9 connections)
- [load_samples()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L119) (9 connections)
- [make_kfold()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L236) (8 connections)
- [to_model_input()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L225) (8 connections)
- [ImageStore](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L197) (7 connections)
- [make_explicit_folds()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L260) (7 connections)
- [sha256_file()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L100) (7 connections)
- [_val_split()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L252) (6 connections)
- [wait_for_gpu()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L73) (6 connections)
- [._paper_batch()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L121) (5 connections)
- [blur_vertical()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L183) (5 connections)
- [test_paper_table1_paired_comparison()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L214) (5 connections)
- [.__call__()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L138) (4 connections)
- [decode_packets()](file:///home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py#L36) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py#L58) (4 connections)
- [hash_rank()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L114) (4 connections)
- [vertical_gaussian_kernel()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L175) (4 connections)
- *... and 31 more nodes in this community*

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

- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py](file:///home/holetown/resource_aware_exploration/scripts/field/decode_velodyne_scans.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_final_train.py](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 181 (61%)
- INFERRED: 115 (39%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
