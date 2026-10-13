# save()

> God node · 47 connections · [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L38)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as build()
    participant P2 as str
    participant P3 as guard_outputs()
    participant P4 as read_table()
    participant P5 as convert()
    participant P6 as load_dino_costmap()
    participant P7 as prepare()
    participant P8 as main()
    participant P9 as run()
    participant P10 as analyze_capture()
    participant P11 as main()
    participant P12 as train()
    participant P13 as train()
    participant P14 as build_images_manifest()
    participant P15 as load_backbone()
    participant P16 as main()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as main()
    participant P21 as run()
    participant P22 as main()
    participant P23 as export_evaluation_artifacts()
    participant P24 as cmd_track()
    participant P25 as cmd_patches()
    participant P26 as main()
    participant P27 as train()
    participant P28 as main()
    participant P29 as .run_cli()
    participant P30 as validate_path_feasibility()
    participant P31 as main()
    participant P32 as main()
    participant P33 as cmd_sync()
    participant P34 as cmd_speed()
    participant P35 as main()
    participant P36 as validate_samples()
    participant P37 as cmd_run()
    participant P38 as main()
    participant P39 as make_fixture()
    participant P40 as main()
    participant P41 as .sample()
    participant P42 as .run()
    participant P43 as main()
    participant P44 as main()
    participant P45 as inspect_bag()
    participant P46 as ._poll_entry()
    participant P47 as main()
    participant P48 as stage1()
    participant P49 as main()
    participant P50 as main()
    participant P51 as load_nadir_camera_intrinsics()
    participant P52 as main()
    participant P53 as main()
    participant P54 as stage()
    participant P55 as main()
    participant P56 as drone_features()
    participant P57 as main()
    participant P58 as main()
    participant P59 as main()
    participant P60 as main()
    participant P61 as main()
    participant P62 as load_samples()
    participant P63 as make_kfold()
    participant P64 as make_explicit_folds()
    participant P65 as dino_extractor()
    participant P66 as main()
    participant P67 as main()
    participant P68 as cmd_reach_plans()
    participant P69 as main()
    participant P70 as .connect()
    participant P71 as main()
    participant P72 as single_frame_reference()
    participant P73 as deploy_figure()
    participant P74 as main()
    participant P75 as main()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as build_datasets_index()
    participant P80 as .add()
    participant P81 as main()
    participant P82 as make_table()
    participant P83 as main()
    participant P84 as geometry_scores()
    participant P85 as main()
    participant P86 as main()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as report()
    participant P94 as main()
    participant P95 as analyze()
    participant P96 as main()
    participant P97 as cmd_score()
    participant P98 as main()
    participant P99 as cmd_run()
    participant P100 as main()
    participant P101 as main()
    participant P102 as load_frames()
    participant P103 as step_labels()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as main()
    participant P108 as main()
    participant P109 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P110 as _run_cli()
    participant P111 as main()
    participant P112 as main()
    participant P113 as main()
    participant P114 as main()
    participant P115 as build_map()
    participant P116 as main()
    participant P117 as export_control_log()
    participant P118 as main()
    participant P119 as .__init__()
    participant P120 as sh()
    participant P121 as main()
    participant P122 as main()
    participant P123 as still_detections()
    participant P124 as test_views_field_and_dino_path_with_stub()
    participant P125 as main()
    participant P126 as test_export_evaluation_artifacts_generates_all_files()
    participant P127 as validate_folds()
    participant P128 as ._check_velocity()
    participant P129 as import_skeletal_source()
    participant P130 as collect_report()
    participant P131 as md_cell()
    participant P132 as write_report()
    participant P133 as main()
    participant P134 as source_hashes()
    participant P135 as main()
    participant P136 as analyse()
    participant P137 as main()
    participant P138 as main()
    participant P139 as check_run()
    participant P140 as main()
    participant P141 as main()
    participant P142 as load_passes()
    participant P143 as oof()
    participant P144 as preds()
    participant P145 as main()
    participant P146 as iter_video()
    participant P147 as test_argv_preserves_spaces_without_shell_eval()
    participant P148 as test_scripted_import_does_not_certify_unknown_clock()
    participant P149 as test_e2e_cli_live_evaluation_execution()
    participant P150 as build_backbone_metadata()
    participant P151 as path_label_fractions()
    participant P152 as simulation_transit_planner()
    participant P153 as build_front_images()
    participant P154 as ._consume_response()
    participant P155 as finish()
    participant P156 as main()
    participant P157 as first_git_date()
    participant P158 as main()
    participant P159 as main()
    participant P160 as crash_report()
    participant P161 as load_scans()
    participant P162 as check()
    participant P163 as cmd_predict()
    participant P164 as wheel_energy_build_info()
    participant P165 as wheel_energy_line()
    participant P166 as measured_pitch()
    participant P167 as cmd_report()
    participant P168 as main()
    participant P169 as .lidar_ground_estimate()
    participant P170 as step_models()
    participant P171 as read_manifests()
    participant P172 as preds()
    participant P173 as load()
    participant P174 as cols()
    participant P175 as preds()
    participant P176 as shifts()
    participant P177 as init_drone()
    participant P178 as main()
    participant P179 as preds()
    participant P180 as source_provenance()
    participant P181 as test_blocked_preflight_cannot_start_recorder()
    participant P182 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P183 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P184 as make_fixture_capture()
    participant P185 as test_paper_table1_paired_comparison()
    participant P186 as test_explicit_overwrite_cli()
    participant P187 as test_pair_builder_duplicate_is_rejected()
    participant P188 as test_block_fold_builder_refuses_empty_test_group()
    participant P189 as test_e2e_cli_zero_variance_rejected()
    participant P190 as .test_zero_variance_input_exit_code_2()
    participant P191 as .test_non_finite_input_exit_code_1()
    participant P192 as .test_start_inside_obstacle_exit_code_3()
    participant P193 as .test_unreachable_goal_exit_code_3()
    participant P194 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P195 as test_visualize_start_equals_goal()
    participant P196 as test_visualize_invalid_costmap_raises()
    participant P197 as model_record()
    participant P198 as main()
    participant P199 as finish()
    participant P200 as main()
    participant P201 as main()
    participant P202 as state_worker()
    participant P203 as .do_GET()
    participant P204 as camera_info()
    participant P205 as cmd_refs()
    participant P206 as main()
    participant P207 as git_commit()
    participant P208 as step_dataset()
    participant P209 as read_table()
    participant P210 as main()
    participant P211 as main()
    participant P212 as recorder_command()
    participant P213 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P214 as test_end_to_end_resnet18_on_fixture()
    participant P215 as test_active_cli_refuses_existing_output_before_input_io()
    participant P216 as test_score_requires_capture_gates_and_observed_event()
    participant P217 as test_e2e_cli_quarantine_path_rejected()
    participant P218 as test_load_dino_costmap_from_live_tokens()
    participant P219 as test_load_dino_costmap_from_directory()
    participant P220 as test_load_dino_costmap_with_fixture_weights()
    participant P221 as test_fixture_without_allow_fixture_rejected()
    participant P222 as test_quarantine_data_strictly_rejected()
    participant P223 as main()
    participant P224 as find_drone_image_dir()
    participant P225 as generate_launch_description()
    participant P226 as run()
    participant P227 as fmt_num()
    participant P228 as session_gate_summary()
    participant P229 as main()
    participant P230 as get_pose_and_state()
    participant P231 as main()
    participant P232 as .do_GET()
    participant P233 as step_bootstrap()
    participant P234 as rows()
    participant P235 as .img()
    participant P236 as do_front()
    participant P237 as test_recorder_gracefully_stops_only_its_child()
    participant P238 as test_front_cutter_rejects_zip_truncation_before_io()
    participant P239 as test_image_time_uses_spatial_center_and_preserves_legacy_labels()
    participant P240 as test_source_frames_never_cross_spatial_roles()
    participant P241 as test_fixture_refused_without_flag()
    participant P242 as tick()
    participant P243 as run_all_adversarial_tests()
    participant P244 as .takeoff_callback()
    participant P245 as main()
    participant P246 as do_drone()
    participant P247 as .takeoff_cb()
    participant P248 as .land_cb()
    participant P249 as .land_callback()
    participant P250 as .__init__()
    participant P251 as OPEN
    participant P252 as path
    participant P253 as ValueError
    participant P254 as sha256()
    participant P255 as norm()
    participant P256 as validate_splits()
    participant P257 as aligned_patch()
    participant P258 as compute_mp_sim()
    participant P259 as test_fixture_training_evaluation_and_integrity()
    participant P260 as gaussian_smooth_1d()
    participant P261 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P262 as test_fixture_training_evaluation_and_integrity()
    participant P263 as read_csv()
    participant P264 as window_labels()
    participant P265 as test_view_ranking_projects_xy_not_yx()
    participant P266 as interpolate_pose()
    participant P267 as finite_array()
    participant P268 as test_hercules_import_feeds_pipeline_build()
    participant P269 as test_mp_sim_constant_control_gives_known_value()
    participant P270 as test_mp_sim_absent_where_log_does_not_cover_window()
    participant P271 as test_multi_view_lists_every_valid_view()
    participant P272 as fixture_dataset()
    participant P273 as fixture_dataset()
    participant P274 as test_fixture_end_to_end_reproducible()
    participant P275 as test_unverified_calibration_rejected()
    participant P276 as test_stationary_data_cannot_generate_dataset()
    participant P277 as test_clock_offset_and_stale_images_are_rejected()
    participant P278 as test_gap_during_travel_window_rejected()
    participant P279 as test_mp_sim_absent_without_control_log()
    participant P280 as test_min_label_window()
    participant P281 as main()
    participant P282 as close()
    participant P283 as make_fixture()
    participant P284 as make_hercules_fixture()
    participant P285 as measure()
    participant P286 as main()
    participant P287 as main()
    participant P288 as annotate()
    participant P289 as main()
    participant P290 as main()
    participant P291 as main()
    participant P292 as photo()
    participant P293 as main()
    participant P294 as main()
    participant P295 as main()
    participant P296 as test_camera_mount_translation_changes_projection()
    participant P297 as test_manifest_tilt_option_with_level_poses_equals_default()
    participant P298 as test_husky_track_ground_uses_track_height()
    participant P299 as fig_registration()
    participant P300 as fig_scatter()
    participant P301 as .test_non_square_token_counts_raise_runtime_error()
    participant P302 as .test_fixture_without_allow_fixture_prohibited()
    participant P303 as test_zero_variance_costmap_rejection()
    participant P304 as test_invalid_shape_tokens_rejected()
    participant P305 as test_nan_tokens_rejected()
    participant P306 as fig_labels()
    participant P307 as fig_forest()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P8: calls
    P8-->>- P2: return
    P2->>+ P9: calls
    P9-->>- P2: return
    P2->>+ P10: calls
    P10-->>- P2: return
    P2->>+ P11: calls
    P11-->>- P2: return
    P2->>+ P12: calls
    P12-->>- P2: return
    P2->>+ P13: calls
    P13-->>- P2: return
    P2->>+ P14: calls
    P14-->>- P2: return
    P2->>+ P15: calls
    P15-->>- P2: return
    P2->>+ P16: calls
    P16-->>- P2: return
    P2->>+ P17: calls
    P17-->>- P2: return
    P2->>+ P18: calls
    P18-->>- P2: return
    P2->>+ P19: calls
    P19-->>- P2: return
    P2->>+ P20: calls
    P20-->>- P2: return
    P2->>+ P21: calls
    P21-->>- P2: return
    P2->>+ P22: calls
    P22-->>- P2: return
    P2->>+ P23: calls
    P23-->>- P2: return
    P2->>+ P24: calls
    P24-->>- P2: return
    P2->>+ P25: calls
    P25-->>- P2: return
    P2->>+ P26: calls
    P26-->>- P2: return
    P2->>+ P27: calls
    P27-->>- P2: return
    P2->>+ P28: calls
    P28-->>- P2: return
    P2->>+ P29: calls
    P29-->>- P2: return
    P2->>+ P30: calls
    P30-->>- P2: return
    P2->>+ P31: calls
    P31-->>- P2: return
    P2->>+ P32: calls
    P32-->>- P2: return
    P2->>+ P33: calls
    P33-->>- P2: return
    P2->>+ P34: calls
    P34-->>- P2: return
    P2->>+ P35: calls
    P35-->>- P2: return
    P2->>+ P36: calls
    P36-->>- P2: return
    P2->>+ P37: calls
    P37-->>- P2: return
    P2->>+ P38: calls
    P38-->>- P2: return
    P2->>+ P39: calls
    P39-->>- P2: return
    P2->>+ P40: calls
    P40-->>- P2: return
    P2->>+ P41: calls
    P41-->>- P2: return
    P2->>+ P42: calls
    P42-->>- P2: return
    P2->>+ P43: calls
    P43-->>- P2: return
    P2->>+ P44: calls
    P44-->>- P2: return
    P2->>+ P45: calls
    P45-->>- P2: return
    P2->>+ P46: calls
    P46-->>- P2: return
    P2->>+ P47: calls
    P47-->>- P2: return
    P2->>+ P48: calls
    P48-->>- P2: return
    P2->>+ P49: calls
    P49-->>- P2: return
    P2->>+ P50: calls
    P50-->>- P2: return
    P2->>+ P51: calls
    P51-->>- P2: return
    P2->>+ P52: calls
    P52-->>- P2: return
    P2->>+ P53: calls
    P53-->>- P2: return
    P2->>+ P54: calls
    P54-->>- P2: return
    P2->>+ P55: calls
    P55-->>- P2: return
    P2->>+ P56: calls
    P56-->>- P2: return
    P2->>+ P57: calls
    P57-->>- P2: return
    P2->>+ P58: calls
    P58-->>- P2: return
    P2->>+ P59: calls
    P59-->>- P2: return
    P2->>+ P60: calls
    P60-->>- P2: return
    P2->>+ P61: calls
    P61-->>- P2: return
    P2->>+ P62: calls
    P62-->>- P2: return
    P2->>+ P63: calls
    P63-->>- P2: return
    P2->>+ P64: calls
    P64-->>- P2: return
    P2->>+ P65: calls
    P65-->>- P2: return
    P2->>+ P66: calls
    P66-->>- P2: return
    P2->>+ P67: calls
    P67-->>- P2: return
    P2->>+ P68: calls
    P68-->>- P2: return
    P2->>+ P69: calls
    P69-->>- P2: return
    P2->>+ P70: calls
    P70-->>- P2: return
    P2->>+ P71: calls
    P71-->>- P2: return
    P2->>+ P72: calls
    P72-->>- P2: return
    P2->>+ P73: calls
    P73-->>- P2: return
    P2->>+ P74: calls
    P74-->>- P2: return
    P2->>+ P75: calls
    P75-->>- P2: return
    P2->>+ P76: calls
    P76-->>- P2: return
    P2->>+ P77: calls
    P77-->>- P2: return
    P2->>+ P78: calls
    P78-->>- P2: return
    P2->>+ P79: calls
    P79-->>- P2: return
    P2->>+ P80: calls
    P80-->>- P2: return
    P2->>+ P81: calls
    P81-->>- P2: return
    P2->>+ P82: calls
    P82-->>- P2: return
    P2->>+ P83: calls
    P83-->>- P2: return
    P2->>+ P84: calls
    P84-->>- P2: return
    P2->>+ P85: calls
    P85-->>- P2: return
    P2->>+ P86: calls
    P86-->>- P2: return
    P2->>+ P87: calls
    P87-->>- P2: return
    P2->>+ P88: calls
    P88-->>- P2: return
    P2->>+ P89: calls
    P89-->>- P2: return
    P2->>+ P90: calls
    P90-->>- P2: return
    P2->>+ P91: calls
    P91-->>- P2: return
    P2->>+ P92: calls
    P92-->>- P2: return
    P2->>+ P93: calls
    P93-->>- P2: return
    P2->>+ P94: calls
    P94-->>- P2: return
    P2->>+ P95: calls
    P95-->>- P2: return
    P2->>+ P96: calls
    P96-->>- P2: return
    P2->>+ P97: calls
    P97-->>- P2: return
    P2->>+ P98: calls
    P98-->>- P2: return
    P2->>+ P99: calls
    P99-->>- P2: return
    P2->>+ P100: calls
    P100-->>- P2: return
    P2->>+ P101: calls
    P101-->>- P2: return
    P2->>+ P102: calls
    P102-->>- P2: return
    P2->>+ P103: calls
    P103-->>- P2: return
    P2->>+ P104: calls
    P104-->>- P2: return
    P2->>+ P105: calls
    P105-->>- P2: return
    P2->>+ P106: calls
    P106-->>- P2: return
    P2->>+ P107: calls
    P107-->>- P2: return
    P2->>+ P108: calls
    P108-->>- P2: return
    P2->>+ P109: calls
    P109-->>- P2: return
    P2->>+ P110: calls
    P110-->>- P2: return
    P2->>+ P111: calls
    P111-->>- P2: return
    P2->>+ P112: calls
    P112-->>- P2: return
    P2->>+ P113: calls
    P113-->>- P2: return
    P2->>+ P114: calls
    P114-->>- P2: return
    P2->>+ P115: calls
    P115-->>- P2: return
    P2->>+ P116: calls
    P116-->>- P2: return
    P2->>+ P117: calls
    P117-->>- P2: return
    P2->>+ P118: calls
    P118-->>- P2: return
    P2->>+ P119: calls
    P119-->>- P2: return
    P2->>+ P120: calls
    P120-->>- P2: return
    P2->>+ P121: calls
    P121-->>- P2: return
    P2->>+ P122: calls
    P122-->>- P2: return
    P2->>+ P123: calls
    P123-->>- P2: return
    P2->>+ P124: calls
    P124-->>- P2: return
    P2->>+ P125: calls
    P125-->>- P2: return
    P2->>+ P126: calls
    P126-->>- P2: return
    P2->>+ P127: calls
    P127-->>- P2: return
    P2->>+ P128: calls
    P128-->>- P2: return
    P2->>+ P129: calls
    P129-->>- P2: return
    P2->>+ P130: calls
    P130-->>- P2: return
    P2->>+ P131: calls
    P131-->>- P2: return
    P2->>+ P132: calls
    P132-->>- P2: return
    P2->>+ P133: calls
    P133-->>- P2: return
    P2->>+ P134: calls
    P134-->>- P2: return
    P2->>+ P135: calls
    P135-->>- P2: return
    P2->>+ P136: calls
    P136-->>- P2: return
    P2->>+ P137: calls
    P137-->>- P2: return
    P2->>+ P138: calls
    P138-->>- P2: return
    P2->>+ P139: calls
    P139-->>- P2: return
    P2->>+ P140: calls
    P140-->>- P2: return
    P2->>+ P141: calls
    P141-->>- P2: return
    P2->>+ P142: calls
    P142-->>- P2: return
    P2->>+ P143: calls
    P143-->>- P2: return
    P2->>+ P144: calls
    P144-->>- P2: return
    P2->>+ P145: calls
    P145-->>- P2: return
    P2->>+ P146: calls
    P146-->>- P2: return
    P2->>+ P147: calls
    P147-->>- P2: return
    P2->>+ P148: calls
    P148-->>- P2: return
    P2->>+ P149: calls
    P149-->>- P2: return
    P2->>+ P150: calls
    P150-->>- P2: return
    P2->>+ P151: calls
    P151-->>- P2: return
    P2->>+ P152: calls
    P152-->>- P2: return
    P2->>+ P153: calls
    P153-->>- P2: return
    P2->>+ P154: calls
    P154-->>- P2: return
    P2->>+ P155: calls
    P155-->>- P2: return
    P2->>+ P156: calls
    P156-->>- P2: return
    P2->>+ P157: calls
    P157-->>- P2: return
    P2->>+ P158: calls
    P158-->>- P2: return
    P2->>+ P159: calls
    P159-->>- P2: return
    P2->>+ P160: calls
    P160-->>- P2: return
    P2->>+ P161: calls
    P161-->>- P2: return
    P2->>+ P162: calls
    P162-->>- P2: return
    P2->>+ P163: calls
    P163-->>- P2: return
    P2->>+ P164: calls
    P164-->>- P2: return
    P2->>+ P165: calls
    P165-->>- P2: return
    P2->>+ P166: calls
    P166-->>- P2: return
    P2->>+ P167: calls
    P167-->>- P2: return
    P2->>+ P168: calls
    P168-->>- P2: return
    P2->>+ P169: calls
    P169-->>- P2: return
    P2->>+ P170: calls
    P170-->>- P2: return
    P2->>+ P171: calls
    P171-->>- P2: return
    P2->>+ P172: calls
    P172-->>- P2: return
    P2->>+ P173: calls
    P173-->>- P2: return
    P2->>+ P174: calls
    P174-->>- P2: return
    P2->>+ P175: calls
    P175-->>- P2: return
    P2->>+ P176: calls
    P176-->>- P2: return
    P2->>+ P177: calls
    P177-->>- P2: return
    P2->>+ P178: calls
    P178-->>- P2: return
    P2->>+ P179: calls
    P179-->>- P2: return
    P2->>+ P180: calls
    P180-->>- P2: return
    P2->>+ P181: calls
    P181-->>- P2: return
    P2->>+ P182: calls
    P182-->>- P2: return
    P2->>+ P183: calls
    P183-->>- P2: return
    P2->>+ P184: calls
    P184-->>- P2: return
    P2->>+ P185: calls
    P185-->>- P2: return
    P2->>+ P186: calls
    P186-->>- P2: return
    P2->>+ P187: calls
    P187-->>- P2: return
    P2->>+ P188: calls
    P188-->>- P2: return
    P2->>+ P189: calls
    P189-->>- P2: return
    P2->>+ P190: calls
    P190-->>- P2: return
    P2->>+ P191: calls
    P191-->>- P2: return
    P2->>+ P192: calls
    P192-->>- P2: return
    P2->>+ P193: calls
    P193-->>- P2: return
    P2->>+ P194: calls
    P194-->>- P2: return
    P2->>+ P195: calls
    P195-->>- P2: return
    P2->>+ P196: calls
    P196-->>- P2: return
    P2->>+ P197: calls
    P197-->>- P2: return
    P2->>+ P198: calls
    P198-->>- P2: return
    P2->>+ P199: calls
    P199-->>- P2: return
    P2->>+ P200: calls
    P200-->>- P2: return
    P2->>+ P201: calls
    P201-->>- P2: return
    P2->>+ P202: calls
    P202-->>- P2: return
    P2->>+ P203: calls
    P203-->>- P2: return
    P2->>+ P204: calls
    P204-->>- P2: return
    P2->>+ P205: calls
    P205-->>- P2: return
    P2->>+ P206: calls
    P206-->>- P2: return
    P2->>+ P207: calls
    P207-->>- P2: return
    P2->>+ P208: calls
    P208-->>- P2: return
    P2->>+ P209: calls
    P209-->>- P2: return
    P2->>+ P210: calls
    P210-->>- P2: return
    P2->>+ P211: calls
    P211-->>- P2: return
    P2->>+ P212: calls
    P212-->>- P2: return
    P2->>+ P213: calls
    P213-->>- P2: return
    P2->>+ P214: calls
    P214-->>- P2: return
    P2->>+ P215: calls
    P215-->>- P2: return
    P2->>+ P216: calls
    P216-->>- P2: return
    P2->>+ P217: calls
    P217-->>- P2: return
    P2->>+ P218: calls
    P218-->>- P2: return
    P2->>+ P219: calls
    P219-->>- P2: return
    P2->>+ P220: calls
    P220-->>- P2: return
    P2->>+ P221: calls
    P221-->>- P2: return
    P2->>+ P222: calls
    P222-->>- P2: return
    P2->>+ P223: calls
    P223-->>- P2: return
    P2->>+ P224: calls
    P224-->>- P2: return
    P2->>+ P225: calls
    P225-->>- P2: return
    P2->>+ P226: calls
    P226-->>- P2: return
    P2->>+ P227: calls
    P227-->>- P2: return
    P2->>+ P228: calls
    P228-->>- P2: return
    P2->>+ P229: calls
    P229-->>- P2: return
    P2->>+ P230: calls
    P230-->>- P2: return
    P2->>+ P231: calls
    P231-->>- P2: return
    P2->>+ P232: calls
    P232-->>- P2: return
    P2->>+ P233: calls
    P233-->>- P2: return
    P2->>+ P234: calls
    P234-->>- P2: return
    P2->>+ P235: calls
    P235-->>- P2: return
    P2->>+ P236: calls
    P236-->>- P2: return
    P2->>+ P237: calls
    P237-->>- P2: return
    P2->>+ P238: calls
    P238-->>- P2: return
    P2->>+ P239: calls
    P239-->>- P2: return
    P2->>+ P240: calls
    P240-->>- P2: return
    P2->>+ P241: calls
    P241-->>- P2: return
    P2->>+ P242: calls
    P242-->>- P2: return
    P2->>+ P243: calls
    P243-->>- P2: return
    P2->>+ P244: calls
    P244-->>- P2: return
    P2->>+ P245: calls
    P245-->>- P2: return
    P2->>+ P246: calls
    P246-->>- P2: return
    P2->>+ P247: calls
    P247-->>- P2: return
    P2->>+ P248: calls
    P248-->>- P2: return
    P2->>+ P249: calls
    P249-->>- P2: return
    P2->>+ P250: calls
    P250-->>- P2: return
    P1->>+ P251: calls
    P251-->>- P1: return
    P1->>+ P252: calls
    P252-->>- P1: return
    P1->>+ P253: calls
    P253-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P254: calls
    P254-->>- P1: return
    P1->>+ P255: calls
    P255-->>- P1: return
    P1->>+ P256: calls
    P256-->>- P1: return
    P1->>+ P257: calls
    P257-->>- P1: return
    P1->>+ P258: calls
    P258-->>- P1: return
    P1->>+ P259: calls
    P259-->>- P1: return
    P1->>+ P260: calls
    P260-->>- P1: return
    P1->>+ P261: calls
    P261-->>- P1: return
    P1->>+ P262: calls
    P262-->>- P1: return
    P1->>+ P263: calls
    P263-->>- P1: return
    P1->>+ P264: calls
    P264-->>- P1: return
    P1->>+ P265: calls
    P265-->>- P1: return
    P1->>+ P266: calls
    P266-->>- P1: return
    P1->>+ P148: calls
    P148-->>- P1: return
    P1->>+ P267: calls
    P267-->>- P1: return
    P1->>+ P268: calls
    P268-->>- P1: return
    P1->>+ P269: calls
    P269-->>- P1: return
    P1->>+ P270: calls
    P270-->>- P1: return
    P1->>+ P271: calls
    P271-->>- P1: return
    P1->>+ P272: calls
    P272-->>- P1: return
    P1->>+ P273: calls
    P273-->>- P1: return
    P1->>+ P274: calls
    P274-->>- P1: return
    P1->>+ P275: calls
    P275-->>- P1: return
    P1->>+ P276: calls
    P276-->>- P1: return
    P1->>+ P277: calls
    P277-->>- P1: return
    P1->>+ P278: calls
    P278-->>- P1: return
    P1->>+ P279: calls
    P279-->>- P1: return
    P1->>+ P280: calls
    P280-->>- P1: return
    P1->>+ P281: calls
    P281-->>- P1: return
    P0->>+ P282: calls
    P282-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P283: calls
    P283-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P284: calls
    P284-->>- P0: return
    P0->>+ P285: calls
    P285-->>- P0: return
    P0->>+ P286: calls
    P286-->>- P0: return
    P0->>+ P287: calls
    P287-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P288: calls
    P288-->>- P0: return
    P0->>+ P289: calls
    P289-->>- P0: return
    P0->>+ P290: calls
    P290-->>- P0: return
    P0->>+ P291: calls
    P291-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P292: calls
    P292-->>- P0: return
    P0->>+ P293: calls
    P293-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P294: calls
    P294-->>- P0: return
    P0->>+ P295: calls
    P295-->>- P0: return
    P0->>+ P189: calls
    P189-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P193: calls
    P193-->>- P0: return
    P0->>+ P194: calls
    P194-->>- P0: return
    P0->>+ P296: calls
    P296-->>- P0: return
    P0->>+ P297: calls
    P297-->>- P0: return
    P0->>+ P298: calls
    P298-->>- P0: return
    P0->>+ P299: calls
    P299-->>- P0: return
    P0->>+ P300: calls
    P300-->>- P0: return
    P0->>+ P301: calls
    P301-->>- P0: return
    P0->>+ P302: calls
    P302-->>- P0: return
    P0->>+ P303: calls
    P303-->>- P0: return
    P0->>+ P304: calls
    P304-->>- P0: return
    P0->>+ P305: calls
    P305-->>- P0: return
    P0->>+ P306: calls
    P306-->>- P0: return
    P0->>+ P307: calls
    P307-->>- P0: return
```

## Connections by Relation

### calls
- [[build()]] `INFERRED`
- [[close()]] `INFERRED`
- [[prepare()]] `INFERRED`
- [[run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[cmd_patches()]] `INFERRED`
- [[train()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[measure()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[annotate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[pc_figures.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
