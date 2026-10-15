# [path & export_evaluation_artifacts()] Cluster

> 108 nodes · cohesion 0.03

## Key Concepts

- [path](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3) (159 connections)
- [trajectory_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L1) (20 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (16 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L297) (14 connections)
- [blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L1) (11 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/field/build_paired_view_datasets.py#L36) (10 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py#L43) (10 connections)
- [cmd_reach_plans()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L100) (10 connections)
- [drive_key()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L62) (10 connections)
- [make_table()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L103) (9 connections)
- [geometry_scores()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L257) (9 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L135) (8 connections)
- [test_trajectory_test_area.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_test_area.py#L1) (8 connections)
- [trajectory_stall_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_stall_test.py#L1) (8 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (8 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L211) (7 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (7 connections)
- [ref_segments()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L204) (7 connections)
- [ground_pixel_height()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L45) (6 connections)
- [source_hashes()](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py#L18) (6 connections)
- [build_front_images()](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py#L54) (6 connections)
- [fit_model()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_stall_test.py#L40) (6 connections)
- [CostMap](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L184) (6 connections)
- [load_known_area()](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py#L126) (6 connections)
- [cmd_report()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L155) (5 connections)
- *... and 83 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class CostMap {
        +trajectory_test.py()
        +.__init__()
        +.corridor()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/__init__.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/front_bev.py)
- [/home/holetown/resource_aware_exploration/ml/traversability/baseline.py](file:///home/holetown/resource_aware_exploration/ml/traversability/baseline.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_front_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_front_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/expand_views.py](file:///home/holetown/resource_aware_exploration/scripts/expand_views.py)
- [/home/holetown/resource_aware_exploration/scripts/field/build_paired_view_datasets.py](file:///home/holetown/resource_aware_exploration/scripts/field/build_paired_view_datasets.py)
- [/home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py](file:///home/holetown/resource_aware_exploration/scripts/overlay_labels_on_frames.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_stall_test.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_stall_test.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_test_area.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_trajectory_test_area.py)
- [/home/holetown/resource_aware_exploration/scripts/trajectory_stall_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_stall_test.py)
- [/home/holetown/resource_aware_exploration/scripts/trajectory_test.py](file:///home/holetown/resource_aware_exploration/scripts/trajectory_test.py)

## Audit Trail

- EXTRACTED: 303 (51%)
- INFERRED: 294 (49%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
