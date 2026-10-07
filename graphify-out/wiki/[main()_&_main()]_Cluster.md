# [main() & main()] Cluster

> 23 nodes · cohesion 0.13

## Key Concepts

- [test_research_integrity.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L1) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L85) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L59) (10 connections)
- [run_checked()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L64) (7 connections)
- [validate_predictions()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L72) (7 connections)
- [write_fold()](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L41) (6 connections)
- [test_scripted_import_does_not_certify_unknown_clock()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L79) (6 connections)
- [loro_cv.py](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L1) (5 connections)
- [write_fold()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L42) (4 connections)
- [test_isolated_imu_gap_blocks_run_unless_per_window_policy()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L98) (4 connections)
- [split_cv.py](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L1) (2 connections)
- [spearman()](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L28) (2 connections)
- [test_failed_command_preserves_log_and_stops()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L14) (2 connections)
- [test_never_overwrite_existing_fold()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L39) (2 connections)
- [test_reject_incomplete_or_corrupted_predictions()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L27) (2 connections)
- [test_site_leakage_rejected()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L46) (2 connections)
- [test_valid_reordered_predictions()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L32) (2 connections)
- [Copy the dataset, reassigning splits so test_run is held out.](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L43) (1 connections)
- [Preserve subprocess evidence; a failed fold can never become a result.](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L65) (1 connections)
- [Require exact test membership, finite values and unchanged targets.](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py#L73) (1 connections)
- [Copy the dataset with splits from the fold spec; drop runs not in the fold.](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py#L42) (1 connections)
- [Explicit fixture-only tests of research orchestration; no research training.](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L1) (1 connections)
- [2026-10-02: an isolated IMU gap blocks the whole run by default; with --imu-gaps](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py#L99) (1 connections)

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/scripts/loro_cv.py](file:///home/holetown/resource_aware_exploration/scripts/loro_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/split_cv.py](file:///home/holetown/resource_aware_exploration/scripts/split_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_research_integrity.py)

## Audit Trail

- EXTRACTED: 52 (58%)
- INFERRED: 37 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
