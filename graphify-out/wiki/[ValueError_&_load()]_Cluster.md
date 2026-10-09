# [ValueError & load()] Cluster

> 241 nodes · cohesion 0.02

## Key Concepts

- **ValueError** (100 connections)
- [load()](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39) (47 connections)
- [sha256()](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py#L12) (35 connections)
- [build()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123) (34 connections)
- [make_fixture()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/fixture.py#L11) (22 connections)
- [paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L1) (21 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L459) (20 connections)
- [test_pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/tests/test_pipeline.py#L1) (19 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (18 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (18 connections)
- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_final_train.py#L32) (17 connections)
- [.stack()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L221) (17 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py#L73) (17 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L149) (16 connections)
- [test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L1) (15 connections)
- [train_one()](file:///home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py#L337) (13 connections)
- [aligned_patch()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L45) (13 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L172) (12 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (10 connections)
- [Predictor](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L64) (10 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L1) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- *... and 216 more nodes in this community*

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
- [/home/holetown/resource_aware_exploration/ml/data_readiness/audit.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/audit.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/stub_backbone.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_features.py)
- [/home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/tests/test_regressor.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/tests/test_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/capture_rgb.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/represent.py)
- [/home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py](file:///home/holetown/resource_aware_exploration/scripts/aerial_demo/tests/test_demo.py)
- [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py)

## Audit Trail

- EXTRACTED: 663 (49%)
- INFERRED: 695 (51%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
