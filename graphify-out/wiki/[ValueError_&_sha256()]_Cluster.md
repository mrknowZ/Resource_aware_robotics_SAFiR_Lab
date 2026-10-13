# [ValueError & sha256()] Cluster

> 208 nodes · cohesion 0.02

## Key Concepts

- **ValueError** (115 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (42 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L125) (35 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (22 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (21 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L475) (21 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (21 connections)
- [.tensor()](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L131) (20 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (18 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L155) (16 connections)
- [validate_samples()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py#L5) (15 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L80) (13 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L352) (13 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (13 connections)
- [validate_splits()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L101) (13 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_fused_view_dataset.py#L32) (12 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L178) (12 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (11 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (10 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- *... and 183 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Patches {
        +baseline.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
    }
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
    class DinoV2Regressor {
        +regressor.py()
        +.__init__()
        +.forward()
    }
    class DinoV3Regressor {
        +regressor.py()
        +.__init__()
        +.forward()
    }
    class Patches {
        +regressor.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
        +regressor.py()
    }
    class StubBackbone {
        +stub_backbone.py()
        +.__init__()
        +.forward()
        +stub_backbone.py()
        +.forward_features()
    }
    class StubConfig {
        +stub_backbone.py()
        +.__init__()
    }
    class StubOutput {
        +stub_backbone.py()
        +.__init__()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py)
- [/home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py](file:///home/holetown/resource_aware_exploration/ml/costmap/test_costmap.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/boundaries.py)
- [/home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)
- [/home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py)

## Audit Trail

- EXTRACTED: 586 (47%)
- INFERRED: 660 (53%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
