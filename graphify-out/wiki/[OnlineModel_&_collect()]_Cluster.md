# [OnlineModel & collect()] Cluster

> 61 nodes · cohesion 0.06

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L33) (79 connections)
- [OnlineModel](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L20) (21 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L44) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L110) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py#L60) (8 connections)
- [.factors()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L43) (8 connections)
- [test_correct_applies_factors_and_keeps_the_base()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py#L38) (8 connections)
- [pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L1) (7 connections)
- [.correct()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L58) (7 connections)
- [check_one()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L64) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L98) (7 connections)
- [test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py#L1) (6 connections)
- [.summary()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L70) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/monitoring/resource_logger.py#L71) (6 connections)
- [parse_nvidia_smi()](file:///home/holetown/resource_aware_exploration/scripts/monitoring/resource_logger.py#L28) (6 connections)
- [test_converges_to_the_true_per_surface_factors()](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py#L16) (6 connections)
- [cmd_report()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L155) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L75) (5 connections)
- [pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L1) (5 connections)
- [resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/monitoring/resource_logger.py#L1) (5 connections)
- [test_resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_resource_logger.py#L1) (5 connections)
- [.mz()](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L53) (5 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L57) (5 connections)
- [detect_bumper()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L49) (5 connections)
- [sample()](file:///home/holetown/resource_aware_exploration/scripts/monitoring/resource_logger.py#L62) (5 connections)
- *... and 36 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class OnlineModel {
        +online.py()
        +.__init__()
        +._vec()
        +.update()
        +.factors()
        +.mz()
        +.correct()
        +.summary()
        +.save()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py)
- [/home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/tests/test_online.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/monitoring/resource_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_resource_logger.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_resource_logger.py)

## Audit Trail

- EXTRACTED: 160 (47%)
- INFERRED: 178 (53%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
