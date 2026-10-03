# [str & save()] Cluster

> 161 nodes · cohesion 0.02

## Key Concepts

- **str** (149 connections)
- [save()](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30) (43 connections)
- [positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L1) (20 connections)
- [test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py#L1) (19 connections)
- [TestCLIErrorHandlingStress](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L539) (16 connections)
- [.run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py#L542) (16 connections)
- [export_evaluation_artifacts()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py#L40) (14 connections)
- [classify_point()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L128) (11 connections)
- [blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L1) (10 connections)
- [make_table()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L95) (8 connections)
- [_run_cli()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L18) (8 connections)
- [log_entry()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L241) (7 connections)
- [sh()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L250) (7 connections)
- [step_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L317) (7 connections)
- [cmd_run()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L127) (6 connections)
- [ground_pixel_height()](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py#L37) (6 connections)
- [test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py#L1) (6 connections)
- [pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L1) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py#L42) (6 connections)
- [cluster_bootstrap_rmse_mae()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L197) (6 connections)
- [compute_labels()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L156) (6 connections)
- [step_oracle()](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py#L355) (6 connections)
- [main()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py#L130) (6 connections)
- [test_views_field_and_dino_path_with_stub()](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py#L133) (6 connections)
- [test_export_evaluation_artifacts_generates_all_files()](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py#L49) (6 connections)
- *... and 136 more nodes in this community*

## Class Diagram

```mermaid
classDiagram
    class TestCLIErrorHandlingStress {
        +test_adversarial_stress.py()
        +.run_cli()
        +.test_missing_input_path_exit_code_1()
        +.test_quarantined_input_exit_code_2()
        +.test_quarantined_weights_exit_code_2()
        +.test_invalid_start_format_exit_code_2()
        +.test_invalid_model_choice_exit_code_2()
        +.test_invalid_connectivity_choice_exit_code_2()
        +.test_out_of_bounds_start_exit_code_3()
        +.test_out_of_bounds_goal_exit_code_3()
    }
```

## Relationships

- No strong cross-community connections detected

## Source Files

- [/home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py](file:///home/holetown/resource_aware_exploration/experiments/aerial_demo/spawn_fix/prepare_spawn.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/run_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_adversarial_stress.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_e2e_evaluation.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/tests/test_visualize.py)
- [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/visualize.py)
- [/home/holetown/resource_aware_exploration/scripts/blur_ablation.py](file:///home/holetown/resource_aware_exploration/scripts/blur_ablation.py)
- [/home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py](file:///home/holetown/resource_aware_exploration/scripts/build_knowledge_graph.py)
- [/home/holetown/resource_aware_exploration/scripts/build_route_dataset.py](file:///home/holetown/resource_aware_exploration/scripts/build_route_dataset.py)
- [/home/holetown/resource_aware_exploration/scripts/expand_views.py](file:///home/holetown/resource_aware_exploration/scripts/expand_views.py)
- [/home/holetown/resource_aware_exploration/scripts/lidar_logger.py](file:///home/holetown/resource_aware_exploration/scripts/lidar_logger.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py](file:///home/holetown/resource_aware_exploration/scripts/pc_exclude_samples.py)
- [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py)
- [/home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py](file:///home/holetown/resource_aware_exploration/scripts/split_capture_clean_segments.py)
- [/home/holetown/resource_aware_exploration/scripts/survey_topview.py](file:///home/holetown/resource_aware_exploration/scripts/survey_topview.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py)
- [/home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py](file:///home/holetown/resource_aware_exploration/scripts/tests/test_positive_control_pipeline.py)
- [/home/holetown/resource_aware_exploration/scripts/trim_to_clean_segment.py](file:///home/holetown/resource_aware_exploration/scripts/trim_to_clean_segment.py)
- [/home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py](file:///home/holetown/resource_aware_exploration/scripts/tt_summarize_runs.py)

## Audit Trail

- EXTRACTED: 420 (58%)
- INFERRED: 307 (42%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
