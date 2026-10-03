# [collect() & main()] Cluster

> 80 nodes · cohesion 0.04

## Key Concepts

- [.update()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L321) (47 connections)
- [collect()](file:///home/holetown/resource_aware_exploration/scripts/bootstrap_eval.py#L36) (14 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L102) (9 connections)
- [telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L1) (8 connections)
- [SettleTracker](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L310) (7 connections)
- [stats()](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py#L31) (6 connections)
- [pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py#L52) (6 connections)
- [boot_diff()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L49) (6 connections)
- [check_one()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L56) (6 connections)
- [.reset()](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py#L317) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/compare_evals_common.py#L28) (5 connections)
- [resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L1) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/paper_table1.py#L31) (5 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/compare_views.py#L29) (4 connections)
- [dataset_stats.py](file:///home/holetown/resource_aware_exploration/scripts/dataset_stats.py#L1) (4 connections)
- [pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L1) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py#L30) (4 connections)
- [boot_pairs()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L75) (4 connections)
- [rmse()](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py#L41) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py#L23) (4 connections)
- [detect_bumper()](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py#L41) (4 connections)
- [Handler](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py#L270) (4 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py#L43) (4 connections)
- [H](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py#L742) (4 connections)
- *... and 55 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class Handler {
        +resource_dashboard.py()
        +.log_message()
        +.do_GET()
    }
    class SettleTracker {
        +spawn_guard.py()
        +.__init__()
        +.reset()
        +.update()
    }
    class H {
        +telemetry_dashboard.py()
        +.log_message()
        +.do_GET()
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
- [/home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py](file:///home/holetown/resource_aware_exploration/scripts/mpsim_prior_throttle_baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/paper_table1.py](file:///home/holetown/resource_aware_exploration/scripts/paper_table1.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py](file:///home/holetown/resource_aware_exploration/scripts/pc_compare_evals.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_eval_report.py](file:///home/holetown/resource_aware_exploration/scripts/pc_eval_report.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/pc_merge_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_registration_check.py](file:///home/holetown/resource_aware_exploration/scripts/pc_registration_check.py)
- [/home/holetown/resource_aware_exploration/scripts/resource_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/resource_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/run_corridor_session.py](file:///home/holetown/resource_aware_exploration/scripts/run_corridor_session.py)
- [/home/holetown/resource_aware_exploration/scripts/spawn_guard.py](file:///home/holetown/resource_aware_exploration/scripts/spawn_guard.py)
- [/home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py](file:///home/holetown/resource_aware_exploration/scripts/telemetry_dashboard.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)

## Audit Trail

- EXTRACTED: 192 (65%)
- INFERRED: 103 (35%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
