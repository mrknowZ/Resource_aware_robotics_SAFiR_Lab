# [collect() & main()] Cluster

> 62 nodes · cohesion 0.05

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (53 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L36) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L102) (9 connections)
- [SettleTracker](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L310) (7 connections)
- [stats()](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py#L31) (6 connections)
- [pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py#L47) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py#L52) (6 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L49) (6 connections)
- [check_one()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (6 connections)
- [.reset()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L317) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/compare_evals_common.py#L28) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_table1.py#L31) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py#L35) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/compare_views.py#L29) (4 connections)
- [dataset_stats.py](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py#L1) (4 connections)
- [pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L1) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py#L30) (4 connections)
- [boot_pairs()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L75) (4 connections)
- [rmse()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L41) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [detect_bumper()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L41) (4 connections)
- [test_end_to_end_resnet18_on_fixture()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L102) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L67) (3 connections)
- [spearman()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L29) (3 connections)
- *... and 37 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class SettleTracker {
        +spawn_guard.py()
        +.__init__()
        +.reset()
        +.update()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_evals_common.py](file:///home/holetown/resource_aware_exploration/scripts/compare_evals_common.py)
- [/home/holetown/resource_aware_exploration/scripts/compare_views.py](file:///home/holetown/resource_aware_exploration/scripts/compare_views.py)
- [/home/holetown/resource_aware_exploration/scripts/dataset_stats.py](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py)
- [/home/holetown/resource_aware_exploration/scripts/dedupe_imu.py](file:///home/holetown/resource_aware_exploration/scripts/dedupe_imu.py)
- [/home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py](file:///home/holetown/resource_aware_exploration/scripts/distance_ablation_report.py)
- [/home/holetown/resource_aware_exploration/scripts/imu_logger.py](file:///home/holetown/resource_aware_exploration/scripts/imu_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_table1.py](file:///home/holetown/resource_aware_exploration/scripts/paper_table1.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py](file:///home/holetown/resource_aware_exploration/scripts/plan_routes_from_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 149 (58%)
- INFERRED: 106 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
