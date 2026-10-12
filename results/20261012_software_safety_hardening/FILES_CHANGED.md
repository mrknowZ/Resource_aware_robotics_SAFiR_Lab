# Files changed

Compared with starting_hashes.json, not merely HEAD: prior audit changes were already present. No commits/pushes. All task artifacts are in results/20261012_software_safety_hardening/.

## Existing source/documents changed in this continuation

- `docs/HANDOFF.md`
- `docs/SAFIR_MASTER_EXECUTION_PLAN.md`
- `docs/knowledge_base/README.md`
- `ml/aerial_features/pipeline.py`
- `ml/costmap/costmap.py`
- `ml/costmap/multiobjective.py`
- `ml/costmap/test_multiobjective.py`
- `ml/dinov2/regressor.py`
- `ml/dinov3/features.py`
- `ml/dinov3/regressor.py`
- `ml/trajectory/geometry.py`
- `ml/traversability/baseline.py`
- `scripts/analyze_drive_test.py`
- `scripts/blur_ablation.py`
- `scripts/bootstrap_eval.py`
- `scripts/build_test_track.py`
- `scripts/check_homography_alignment.py`
- `scripts/colour_ridge_baseline.py`
- `scripts/compare_evals_common.py`
- `scripts/compare_views.py`
- `scripts/dataset_stats.py`
- `scripts/distance_ablation_report.py`
- `scripts/drive_straight_capture.py`
- `scripts/drone_tilt_registration_check.py`
- `scripts/field/align_drone_robot_clock.py`
- `scripts/field/analyze_outdoor_session.py`
- `scripts/field/annotate_frames.py`
- `scripts/field/audit_camera_imu_lag.py`
- `scripts/field/audit_sites_driving.py`
- `scripts/field/audit_stream_timing.py`
- `scripts/field/build_drone_patch_dataset.py`
- `scripts/field/build_front_session_dataset.py`
- `scripts/field/build_fused_view_dataset.py`
- `scripts/field/build_lidar_patch_features.py`
- `scripts/field/build_odom_mosaic.py`
- `scripts/field/build_outdoor_patch_labels.py`
- `scripts/field/build_paired_view_datasets.py`
- `scripts/field/build_prior_map_dataset.py`
- `scripts/field/build_steady_dataset.py`
- `scripts/field/build_trajectory_labels.py`
- `scripts/field/camera_mount_from_depth.py`
- `scripts/field/check_front_camera_calibration.py`
- `scripts/field/check_outdoor_tables.py`
- `scripts/field/check_registration_bev.py`
- `scripts/field/compare_front_drone_pixels.py`
- `scripts/field/compare_real_sim_labels.py`
- `scripts/field/compare_sessions.py`
- `scripts/field/cut_drone_patches.py`
- `scripts/field/cut_front_camera_patches.py`
- `scripts/field/cut_mosaic_patches.py`
- `scripts/field/decode_velodyne_scans.py`
- `scripts/field/drone_dem.py`
- `scripts/field/drone_flow_geometry.py`
- `scripts/field/drone_patch_report.py`
- `scripts/field/drone_sfm.py`
- `scripts/field/energy_audit.py`
- `scripts/field/estimate_camera_mount.py`
- `scripts/field/eval_clean_retrain.py`
- `scripts/field/eval_prior_map.py`
- `scripts/field/extract_color_frames.py`
- `scripts/field/extract_depth_frames.py`
- `scripts/field/extract_dji_telemetry.py`
- `scripts/field/extract_outdoor_session.py`
- `scripts/field/extract_points_npz.py`
- `scripts/field/extract_session_light.py`
- `scripts/field/lidar_baseline_eval.py`
- `scripts/field/lidar_patch_features.py`
- `scripts/field/make_block_folds.py`
- `scripts/field/make_verification_exclusions.py`
- `scripts/field/planner_eval_cross_day.py`
- `scripts/field/real_costmap_routes.py`
- `scripts/field/refine_registration_paint.py`
- `scripts/field/register_sessions_lidar.py`
- `scripts/field/repeatability_drivers.py`
- `scripts/field/route_level_prior_map.py`
- `scripts/field/route_sheet.py`
- `scripts/field/s3_fusion_sensitivity_report.py`
- `scripts/field/s3_result_figures.py`
- `scripts/field/s3_route_figure.py`
- `scripts/field/s3_route_level_and_slope.py`
- `scripts/field/s3_table1_report.py`
- `scripts/field/screen_people_in_views.py`
- `scripts/field/slope_check.py`
- `scripts/field/strip_align_front_drone.py`
- `scripts/field/track_robot_in_drone_video.py`
- `scripts/field/verify_label_windows.py`
- `scripts/field/verify_robot_track.py`
- `scripts/front_camera_logger.py`
- `scripts/geometric_predictors.py`
- `scripts/imu_logger.py`
- `scripts/lidar_logger.py`
- `scripts/make_field_spec.py`
- `scripts/mpsim_prior_throttle_baseline.py`
- `scripts/overlay_labels_on_frames.py`
- `scripts/paper_protocol_cv.py`
- `scripts/paper_table1.py`
- `scripts/pc_compare_evals.py`
- `scripts/pc_contact_sheet.py`
- `scripts/pc_eval_report.py`
- `scripts/pc_figures.py`
- `scripts/pc_patch_overlap.py`
- `scripts/pc_registration_check.py`
- `scripts/plan_drive_paths.py`
- `scripts/plan_multiobjective.py`
- `scripts/plan_routes_from_topview.py`
- `scripts/plot_round_results.py`
- `scripts/positive_control_pipeline.py`
- `scripts/ra01_surface_repeatability.py`
- `scripts/record_manual_drive_capture.py`
- `scripts/run_route_session.py`
- `scripts/search_routes.py`
- `scripts/split_capture_clean_segments.py`
- `scripts/survey_topview.py`
- `scripts/test_husky_physics.py`
- `scripts/trajectory_outcomes.py`
- `scripts/trajectory_stall_test.py`
- `scripts/trajectory_test.py`
- `scripts/tt_mosaic.py`
- `scripts/tt_probe.py`
- `scripts/tt_strip_stats.py`
- `scripts/tt_summarize_runs.py`
- `scripts/ue54_parity_probe.py`
- `scripts/verify_control_clock.py`
- `scripts/wheel_energy_logger.py`

## New source/documents

- `ml/costmap/feasibility.py`
- `ml/costmap/test_feasibility.py`
- `ml/data_readiness/boundaries.py`
- `ml/data_readiness/model_provenance.py`
- `ml/energy/status.py`
- `scripts/field/output_safety.py`
- `scripts/tests/test_safety_data_boundaries.py`
- `scripts/tests/test_model_provenance_boundary.py`
- `docs/knowledge_base/software_safety_hardening.md`

## Generated/evidence outputs

- `graphify-out/`: regenerated offline graph, source hashes, cache and wiki artifacts; generated deletions/replacements are not research-data deletion.
- `results/20261012_software_safety_hardening/`: all requested reports, writer inventory, provenance sidecar, logs, golden/replay scripts and JSON; tmp_* and sentinel_* are explicitly synthetic test artifacts.

## Preservation

- No historical tracked scientific file differs from the starting snapshot among Git-changed paths. All 88 golden reference hashes were rechecked at handoff.
- Existing previous-audit source/config/docs changes remain; starting.patch records them. The earlier results/20261011_code_health_audit folder was not targeted by this work.
- No calibration values, raw data, trained weights, datasets or recorded split files were modified. No full raw-corpus rehash was performed.

Final Git check: HEAD advanced externally during this session from 146e71fc95bbb950a184d45264e01b7d46e78ea5 to 5d1d394ab092fb73d56f9cb67060aba885c4a3f1 (paper-comparison documentation and one knowledge-base lesson only). This agent issued no commit/push and did not revert that commit. Safety-hardening changes remain uncommitted; tested code was unaffected.
