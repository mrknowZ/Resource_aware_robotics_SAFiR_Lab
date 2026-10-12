# [train() & train()] Cluster

> 117 nodes · cohesion 0.03

## Key Concepts

- [train()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L90) (21 connections)
- [train()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L107) (21 connections)
- [load_backbone()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L57) (20 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L155) (16 connections)
- [evaluate()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L178) (12 connections)
- [patch_tokens()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L80) (11 connections)
- [dino_whole_frame.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L1) (11 connections)
- [load_manifest()](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L29) (10 connections)
- [deploy_figure()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L274) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L196) (10 connections)
- [pooled_features()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L93) (10 connections)
- [preprocess()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L42) (10 connections)
- [baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L1) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L38) (10 connections)
- [StubBackbone](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/stub_backbone.py#L16) (10 connections)
- [test_fixture_training_evaluation_and_integrity()](file:///home/holetown/resource_aware_exploration/ml/dinov2/tests/test_regressor.py#L41) (10 connections)
- [Patches](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py#L43) (9 connections)
- [mlp_head()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L158) (9 connections)
- [grid_size()](file:///home/holetown/resource_aware_exploration/ml/dinov2/features.py#L33) (9 connections)
- [extract()](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py#L50) (9 connections)
- [build_model()](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L97) (9 connections)
- [crop_features()](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py#L131) (8 connections)
- [regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L1) (8 connections)
- [regressor.py](file:///home/holetown/resource_aware_exploration/ml/dinov3/regressor.py#L1) (8 connections)
- [DinoV2Regressor](file:///home/holetown/resource_aware_exploration/ml/dinov2/regressor.py#L64) (8 connections)
- *... and 92 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Patches {
        +baseline.py()
        +.__init__()
        +.__len__()
        +.__getitem__()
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

- [/home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py](file:///home/holetown/resource_aware_exploration/ml/data_readiness/model_provenance.py)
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
- [/home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame.py)
- [/home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame_controls.py](file:///home/holetown/resource_aware_exploration/scripts/field/dino_whole_frame_controls.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py](file:///home/holetown/resource_aware_exploration/scripts/pc_linear_probe.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_model_provenance_boundary.py)

## Audit Trail

- EXTRACTED: 331 (59%)
- INFERRED: 234 (41%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
