# path

> God node · 178 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as path
    participant P1 as guard_outputs()
    participant P2 as str
    participant P3 as read_table()
    participant P4 as convert()
    participant P5 as build()
    participant P6 as load_dino_costmap()
    participant P7 as prepare()
    participant P8 as read()
    participant P9 as main()
    participant P10 as run()
    participant P11 as analyze_capture()
    participant P12 as main()
    participant P13 as train()
    participant P14 as train()
    participant P15 as build_images_manifest()
    participant P16 as load_backbone()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as main()
    participant P21 as main()
    participant P22 as run()
    participant P23 as main()
    participant P24 as export_evaluation_artifacts()
    participant P25 as cmd_track()
    participant P26 as cmd_patches()
    participant P27 as main()
    participant P28 as train()
    participant P29 as main()
    participant P30 as .run_cli()
    participant P31 as validate_path_feasibility()
    participant P32 as main()
    participant P33 as main()
    participant P34 as cmd_sync()
    participant P35 as cmd_speed()
    participant P36 as main()
    participant P37 as validate_samples()
    participant P38 as cmd_run()
    participant P39 as main()
    participant P40 as make_fixture()
    participant P41 as inspect_bag()
    participant P42 as main()
    participant P43 as .sample()
    participant P44 as .run()
    participant P45 as main()
    participant P46 as main()
    participant P47 as ._poll_entry()
    participant P48 as main()
    participant P49 as stage1()
    participant P50 as main()
    participant P51 as main()
    participant P52 as load_nadir_camera_intrinsics()
    participant P53 as main()
    participant P54 as main()
    participant P55 as stage()
    participant P56 as main()
    participant P57 as main()
    participant P58 as single_frame_reference()
    participant P59 as drone_features()
    participant P60 as main()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as main()
    participant P65 as main()
    participant P66 as load_samples()
    participant P67 as make_kfold()
    participant P68 as make_explicit_folds()
    participant P69 as dino_extractor()
    participant P70 as main()
    participant P71 as main()
    participant P72 as cmd_reach_plans()
    participant P73 as main()
    participant P74 as .connect()
    participant P75 as main()
    participant P76 as deploy_figure()
    participant P77 as main()
    participant P78 as main()
    participant P79 as main()
    participant P80 as main()
    participant P81 as build_datasets_index()
    participant P82 as .add()
    participant P83 as main()
    participant P84 as make_table()
    participant P85 as main()
    participant P86 as geometry_scores()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as main()
    participant P94 as main()
    participant P95 as report()
    participant P96 as main()
    participant P97 as analyze()
    participant P98 as main()
    participant P99 as cmd_score()
    participant P100 as main()
    participant P101 as cmd_run()
    participant P102 as main()
    participant P103 as main()
    participant P104 as load_frames()
    participant P105 as step_labels()
    participant P106 as main()
    participant P107 as main()
    participant P108 as main()
    participant P109 as main()
    participant P110 as main()
    participant P111 as main()
    participant P112 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P113 as _run_cli()
    participant P114 as test_export_evaluation_artifacts_generates_all_files()
    participant P115 as main()
    participant P116 as main()
    participant P117 as main()
    participant P118 as main()
    participant P119 as build_map()
    participant P120 as main()
    participant P121 as export_control_log()
    participant P122 as main()
    participant P123 as .__init__()
    participant P124 as photo()
    participant P125 as sh()
    participant P126 as main()
    participant P127 as main()
    participant P128 as still_detections()
    participant P129 as test_views_field_and_dino_path_with_stub()
    participant P130 as main()
    participant P131 as validate_folds()
    participant P132 as ._check_velocity()
    participant P133 as import_skeletal_source()
    participant P134 as collect_report()
    participant P135 as md_cell()
    participant P136 as write_report()
    participant P137 as main()
    participant P138 as source_hashes()
    participant P139 as main()
    participant P140 as analyse()
    participant P141 as main()
    participant P142 as main()
    participant P143 as check_run()
    participant P144 as main()
    participant P145 as main()
    participant P146 as load_passes()
    participant P147 as oof()
    participant P148 as preds()
    participant P149 as main()
    participant P150 as iter_video()
    participant P151 as test_argv_preserves_spaces_without_shell_eval()
    participant P152 as test_scripted_import_does_not_certify_unknown_clock()
    participant P153 as test_e2e_cli_live_evaluation_execution()
    participant P154 as build_backbone_metadata()
    participant P155 as path_label_fractions()
    participant P156 as simulation_transit_planner()
    participant P157 as build_front_images()
    participant P158 as ._consume_response()
    participant P159 as finish()
    participant P160 as main()
    participant P161 as first_git_date()
    participant P162 as main()
    participant P163 as main()
    participant P164 as crash_report()
    participant P165 as load_scans()
    participant P166 as check()
    participant P167 as cmd_predict()
    participant P168 as wheel_energy_build_info()
    participant P169 as wheel_energy_line()
    participant P170 as measured_pitch()
    participant P171 as cmd_report()
    participant P172 as main()
    participant P173 as .lidar_ground_estimate()
    participant P174 as step_models()
    participant P175 as read_manifests()
    participant P176 as preds()
    participant P177 as load()
    participant P178 as cols()
    participant P179 as preds()
    participant P180 as shifts()
    participant P181 as init_drone()
    participant P182 as main()
    participant P183 as preds()
    participant P184 as source_provenance()
    participant P185 as test_blocked_preflight_cannot_start_recorder()
    participant P186 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P187 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P188 as make_fixture_capture()
    participant P189 as test_paper_table1_paired_comparison()
    participant P190 as test_explicit_overwrite_cli()
    participant P191 as test_pair_builder_duplicate_is_rejected()
    participant P192 as test_block_fold_builder_refuses_empty_test_group()
    participant P193 as test_e2e_cli_zero_variance_rejected()
    participant P194 as .test_zero_variance_input_exit_code_2()
    participant P195 as .test_non_finite_input_exit_code_1()
    participant P196 as .test_start_inside_obstacle_exit_code_3()
    participant P197 as .test_unreachable_goal_exit_code_3()
    participant P198 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P199 as test_visualize_start_equals_goal()
    participant P200 as test_visualize_invalid_costmap_raises()
    participant P201 as model_record()
    participant P202 as main()
    participant P203 as finish()
    participant P204 as set_table()
    participant P205 as main()
    participant P206 as main()
    participant P207 as state_worker()
    participant P208 as .do_GET()
    participant P209 as camera_info()
    participant P210 as cmd_refs()
    participant P211 as main()
    participant P212 as git_commit()
    participant P213 as step_dataset()
    participant P214 as read_table()
    participant P215 as main()
    participant P216 as main()
    participant P217 as recorder_command()
    participant P218 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P219 as test_end_to_end_resnet18_on_fixture()
    participant P220 as test_active_cli_refuses_existing_output_before_input_io()
    participant P221 as test_score_requires_capture_gates_and_observed_event()
    participant P222 as test_e2e_cli_quarantine_path_rejected()
    participant P223 as test_load_dino_costmap_from_live_tokens()
    participant P224 as test_load_dino_costmap_from_directory()
    participant P225 as test_load_dino_costmap_with_fixture_weights()
    participant P226 as test_fixture_without_allow_fixture_rejected()
    participant P227 as test_quarantine_data_strictly_rejected()
    participant P228 as main()
    participant P229 as find_drone_image_dir()
    participant P230 as generate_launch_description()
    participant P231 as page()
    participant P232 as run()
    participant P233 as fmt_num()
    participant P234 as session_gate_summary()
    participant P235 as main()
    participant P236 as get_pose_and_state()
    participant P237 as main()
    participant P238 as .do_GET()
    participant P239 as step_bootstrap()
    participant P240 as rows()
    participant P241 as .img()
    participant P242 as do_front()
    participant P243 as do_drone()
    participant P244 as test_recorder_gracefully_stops_only_its_child()
    participant P245 as test_front_cutter_rejects_zip_truncation_before_io()
    participant P246 as test_image_time_uses_spatial_center_and_preserves_legacy_labels()
    participant P247 as test_source_frames_never_cross_spatial_roles()
    participant P248 as test_fixture_refused_without_flag()
    participant P249 as tick()
    participant P250 as run_all_adversarial_tests()
    participant P251 as .takeoff_callback()
    participant P252 as main()
    participant P253 as .takeoff_cb()
    participant P254 as .land_cb()
    participant P255 as .land_callback()
    participant P256 as .__init__()
    participant P257 as main()
    participant P258 as main()
    participant P259 as main()
    participant P260 as main()
    participant P261 as main()
    participant P262 as main()
    participant P263 as main()
    participant P264 as main()
    participant P265 as main()
    participant P266 as main()
    participant P267 as main()
    participant P268 as main()
    participant P269 as main()
    participant P270 as main()
    participant P271 as main()
    participant P272 as main()
    participant P273 as main()
    participant P274 as main()
    participant P275 as main()
    participant P276 as main()
    participant P277 as main()
    participant P278 as main()
    participant P279 as main()
    participant P280 as main()
    participant P281 as main()
    participant P282 as main()
    participant P283 as main()
    participant P284 as main()
    participant P285 as main()
    participant P286 as main()
    participant P287 as main()
    participant P288 as main()
    participant P289 as main()
    participant P290 as main()
    participant P291 as main()
    participant P292 as main()
    participant P293 as main()
    participant P294 as main()
    participant P295 as main()
    participant P296 as main()
    participant P297 as main()
    participant P298 as main()
    participant P299 as main()
    participant P300 as main()
    participant P301 as main()
    participant P302 as main()
    participant P303 as main()
    participant P304 as main()
    participant P305 as main()
    participant P306 as main()
    participant P307 as main()
    participant P308 as main()
    participant P309 as main()
    participant P310 as main()
    participant P311 as main()
    participant P312 as test_output_overwrite_requires_explicit_flag()
    participant P313 as sha256()
    participant P314 as make_fixture()
    participant P315 as cmd_sweep()
    participant P316 as build_layers()
    participant P317 as evaluate()
    participant P318 as make_hercules_fixture()
    participant P319 as cmd_reproduce()
    participant P320 as audit_bag()
    participant P321 as evaluate()
    participant P322 as cmd_plans()
    participant P323 as main()
    participant P324 as write_json()
    participant P325 as drive_key()
    participant P326 as load_manifest()
    participant P327 as drive()
    participant P328 as write_csv()
    participant P329 as ._init_paper()
    participant P330 as digest()
    participant P331 as record_process()
    participant P332 as validate_gltf_files()
    participant P333 as sha256_file()
    participant P334 as photo()
    participant P335 as main()
    participant P336 as main()
    participant P337 as _read_space_table()
    participant P338 as write_pipeline_config()
    participant P339 as main()
    participant P340 as main()
    participant P341 as load_known_area()
    participant P342 as load_config()
    participant P343 as load_sessions()
    participant P344 as main()
    participant P345 as patch_m_per_px()
    participant P346 as cmd_table()
    participant P347 as post_drive_plans()
    participant P348 as new_dir()
    participant P349 as load_track()
    participant P350 as find_table()
    participant P351 as write_json()
    participant P352 as main()
    participant P353 as read_active_settings()
    participant P354 as main()
    participant P355 as staged_tables()
    participant P356 as main()
    participant P357 as print_report()
    participant P358 as load_frames()
    participant P359 as spawn_offsets()
    participant P360 as reference_en()
    participant P361 as final_pose_en()
    participant P362 as .__init__()
    participant P363 as fig_registration()
    participant P364 as fig_scatter()
    participant P365 as scan_downloads_for_pack()
    participant P366 as sha()
    participant P367 as read_meta_domain()
    participant P368 as cmd_srt()
    participant P369 as sha()
    participant P370 as .__init__()
    participant P371 as font()
    participant P372 as .setUp()
    participant P373 as main()
    participant P374 as prior_throttle()
    participant P375 as truth_medians()
    participant P376 as fig_labels()
    participant P377 as fig_forest()
    participant P378 as load_manifest()
    participant P379 as link_tree()
    participant P380 as .__init__()
    participant P381 as .__init__()
    participant P382 as write_provenance_files()
    participant P383 as .__init__()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P1: calls
    P1-->>- P2: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P5: calls
    P5-->>- P2: return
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
    P2->>+ P251: calls
    P251-->>- P2: return
    P2->>+ P252: calls
    P252-->>- P2: return
    P2->>+ P253: calls
    P253-->>- P2: return
    P2->>+ P254: calls
    P254-->>- P2: return
    P2->>+ P255: calls
    P255-->>- P2: return
    P2->>+ P256: calls
    P256-->>- P2: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P257: calls
    P257-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P28: calls
    P28-->>- P1: return
    P1->>+ P29: calls
    P29-->>- P1: return
    P1->>+ P32: calls
    P32-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
    P1->>+ P36: calls
    P36-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P258: calls
    P258-->>- P1: return
    P1->>+ P259: calls
    P259-->>- P1: return
    P1->>+ P260: calls
    P260-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P46: calls
    P46-->>- P1: return
    P1->>+ P48: calls
    P48-->>- P1: return
    P1->>+ P261: calls
    P261-->>- P1: return
    P1->>+ P262: calls
    P262-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P60: calls
    P60-->>- P1: return
    P1->>+ P62: calls
    P62-->>- P1: return
    P1->>+ P64: calls
    P64-->>- P1: return
    P1->>+ P65: calls
    P65-->>- P1: return
    P1->>+ P263: calls
    P263-->>- P1: return
    P1->>+ P264: calls
    P264-->>- P1: return
    P1->>+ P265: calls
    P265-->>- P1: return
    P1->>+ P266: calls
    P266-->>- P1: return
    P1->>+ P267: calls
    P267-->>- P1: return
    P1->>+ P78: calls
    P78-->>- P1: return
    P1->>+ P79: calls
    P79-->>- P1: return
    P1->>+ P268: calls
    P268-->>- P1: return
    P1->>+ P80: calls
    P80-->>- P1: return
    P1->>+ P269: calls
    P269-->>- P1: return
    P1->>+ P270: calls
    P270-->>- P1: return
    P1->>+ P83: calls
    P83-->>- P1: return
    P1->>+ P85: calls
    P85-->>- P1: return
    P1->>+ P87: calls
    P87-->>- P1: return
    P1->>+ P271: calls
    P271-->>- P1: return
    P1->>+ P88: calls
    P88-->>- P1: return
    P1->>+ P272: calls
    P272-->>- P1: return
    P1->>+ P89: calls
    P89-->>- P1: return
    P1->>+ P90: calls
    P90-->>- P1: return
    P1->>+ P91: calls
    P91-->>- P1: return
    P1->>+ P273: calls
    P273-->>- P1: return
    P1->>+ P93: calls
    P93-->>- P1: return
    P1->>+ P95: calls
    P95-->>- P1: return
    P1->>+ P96: calls
    P96-->>- P1: return
    P1->>+ P274: calls
    P274-->>- P1: return
    P1->>+ P98: calls
    P98-->>- P1: return
    P1->>+ P275: calls
    P275-->>- P1: return
    P1->>+ P276: calls
    P276-->>- P1: return
    P1->>+ P100: calls
    P100-->>- P1: return
    P1->>+ P277: calls
    P277-->>- P1: return
    P1->>+ P102: calls
    P102-->>- P1: return
    P1->>+ P103: calls
    P103-->>- P1: return
    P1->>+ P107: calls
    P107-->>- P1: return
    P1->>+ P278: calls
    P278-->>- P1: return
    P1->>+ P279: calls
    P279-->>- P1: return
    P1->>+ P280: calls
    P280-->>- P1: return
    P1->>+ P281: calls
    P281-->>- P1: return
    P1->>+ P110: calls
    P110-->>- P1: return
    P1->>+ P111: calls
    P111-->>- P1: return
    P1->>+ P116: calls
    P116-->>- P1: return
    P1->>+ P117: calls
    P117-->>- P1: return
    P1->>+ P118: calls
    P118-->>- P1: return
    P1->>+ P282: calls
    P282-->>- P1: return
    P1->>+ P283: calls
    P283-->>- P1: return
    P1->>+ P284: calls
    P284-->>- P1: return
    P1->>+ P285: calls
    P285-->>- P1: return
    P1->>+ P120: calls
    P120-->>- P1: return
    P1->>+ P122: calls
    P122-->>- P1: return
    P1->>+ P286: calls
    P286-->>- P1: return
    P1->>+ P287: calls
    P287-->>- P1: return
    P1->>+ P288: calls
    P288-->>- P1: return
    P1->>+ P289: calls
    P289-->>- P1: return
    P1->>+ P290: calls
    P290-->>- P1: return
    P1->>+ P126: calls
    P126-->>- P1: return
    P1->>+ P137: calls
    P137-->>- P1: return
    P1->>+ P139: calls
    P139-->>- P1: return
    P1->>+ P142: calls
    P142-->>- P1: return
    P1->>+ P144: calls
    P144-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P291: calls
    P291-->>- P1: return
    P1->>+ P292: calls
    P292-->>- P1: return
    P1->>+ P293: calls
    P293-->>- P1: return
    P1->>+ P294: calls
    P294-->>- P1: return
    P1->>+ P295: calls
    P295-->>- P1: return
    P1->>+ P296: calls
    P296-->>- P1: return
    P1->>+ P297: calls
    P297-->>- P1: return
    P1->>+ P298: calls
    P298-->>- P1: return
    P1->>+ P163: calls
    P163-->>- P1: return
    P1->>+ P299: calls
    P299-->>- P1: return
    P1->>+ P300: calls
    P300-->>- P1: return
    P1->>+ P301: calls
    P301-->>- P1: return
    P1->>+ P302: calls
    P302-->>- P1: return
    P1->>+ P303: calls
    P303-->>- P1: return
    P1->>+ P304: calls
    P304-->>- P1: return
    P1->>+ P182: calls
    P182-->>- P1: return
    P1->>+ P305: calls
    P305-->>- P1: return
    P1->>+ P306: calls
    P306-->>- P1: return
    P1->>+ P307: calls
    P307-->>- P1: return
    P1->>+ P308: calls
    P308-->>- P1: return
    P1->>+ P309: calls
    P309-->>- P1: return
    P1->>+ P310: calls
    P310-->>- P1: return
    P1->>+ P311: calls
    P311-->>- P1: return
    P1->>+ P312: calls
    P312-->>- P1: return
    P0->>+ P313: calls
    P313-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P314: calls
    P314-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P315: calls
    P315-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P316: calls
    P316-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P317: calls
    P317-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P34: calls
    P34-->>- P0: return
    P0->>+ P35: calls
    P35-->>- P0: return
    P0->>+ P36: calls
    P36-->>- P0: return
    P0->>+ P318: calls
    P318-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P41: calls
    P41-->>- P0: return
    P0->>+ P319: calls
    P319-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P320: calls
    P320-->>- P0: return
    P0->>+ P321: calls
    P321-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P322: calls
    P322-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P323: calls
    P323-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P324: calls
    P324-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P325: calls
    P325-->>- P0: return
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P267: calls
    P267-->>- P0: return
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P268: calls
    P268-->>- P0: return
    P0->>+ P326: calls
    P326-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P327: calls
    P327-->>- P0: return
    P0->>+ P270: calls
    P270-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P85: calls
    P85-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P94: calls
    P94-->>- P0: return
    P0->>+ P328: calls
    P328-->>- P0: return
    P0->>+ P98: calls
    P98-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P329: calls
    P329-->>- P0: return
    P0->>+ P105: calls
    P105-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P109: calls
    P109-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P330: calls
    P330-->>- P0: return
    P0->>+ P331: calls
    P331-->>- P0: return
    P0->>+ P332: calls
    P332-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P282: calls
    P282-->>- P0: return
    P0->>+ P333: calls
    P333-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P284: calls
    P284-->>- P0: return
    P0->>+ P334: calls
    P334-->>- P0: return
    P0->>+ P335: calls
    P335-->>- P0: return
    P0->>+ P120: calls
    P120-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P287: calls
    P287-->>- P0: return
    P0->>+ P336: calls
    P336-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P337: calls
    P337-->>- P0: return
    P0->>+ P338: calls
    P338-->>- P0: return
    P0->>+ P339: calls
    P339-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P340: calls
    P340-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P341: calls
    P341-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P292: calls
    P292-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P148: calls
    P148-->>- P0: return
    P0->>+ P296: calls
    P296-->>- P0: return
    P0->>+ P149: calls
    P149-->>- P0: return
    P0->>+ P342: calls
    P342-->>- P0: return
    P0->>+ P152: calls
    P152-->>- P0: return
    P0->>+ P156: calls
    P156-->>- P0: return
    P0->>+ P157: calls
    P157-->>- P0: return
    P0->>+ P160: calls
    P160-->>- P0: return
    P0->>+ P343: calls
    P343-->>- P0: return
    P0->>+ P164: calls
    P164-->>- P0: return
    P0->>+ P344: calls
    P344-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P166: calls
    P166-->>- P0: return
    P0->>+ P170: calls
    P170-->>- P0: return
    P0->>+ P345: calls
    P345-->>- P0: return
    P0->>+ P346: calls
    P346-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P347: calls
    P347-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P175: calls
    P175-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P348: calls
    P348-->>- P0: return
    P0->>+ P349: calls
    P349-->>- P0: return
    P0->>+ P350: calls
    P350-->>- P0: return
    P0->>+ P351: calls
    P351-->>- P0: return
    P0->>+ P352: calls
    P352-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P186: calls
    P186-->>- P0: return
    P0->>+ P353: calls
    P353-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
    P0->>+ P202: calls
    P202-->>- P0: return
    P0->>+ P354: calls
    P354-->>- P0: return
    P0->>+ P355: calls
    P355-->>- P0: return
    P0->>+ P356: calls
    P356-->>- P0: return
    P0->>+ P357: calls
    P357-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P358: calls
    P358-->>- P0: return
    P0->>+ P206: calls
    P206-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P359: calls
    P359-->>- P0: return
    P0->>+ P360: calls
    P360-->>- P0: return
    P0->>+ P361: calls
    P361-->>- P0: return
    P0->>+ P362: calls
    P362-->>- P0: return
    P0->>+ P363: calls
    P363-->>- P0: return
    P0->>+ P364: calls
    P364-->>- P0: return
    P0->>+ P365: calls
    P365-->>- P0: return
    P0->>+ P366: calls
    P366-->>- P0: return
    P0->>+ P367: calls
    P367-->>- P0: return
    P0->>+ P368: calls
    P368-->>- P0: return
    P0->>+ P369: calls
    P369-->>- P0: return
    P0->>+ P370: calls
    P370-->>- P0: return
    P0->>+ P218: calls
    P218-->>- P0: return
    P0->>+ P371: calls
    P371-->>- P0: return
    P0->>+ P220: calls
    P220-->>- P0: return
    P0->>+ P229: calls
    P229-->>- P0: return
    P0->>+ P230: calls
    P230-->>- P0: return
    P0->>+ P372: calls
    P372-->>- P0: return
    P0->>+ P373: calls
    P373-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P374: calls
    P374-->>- P0: return
    P0->>+ P375: calls
    P375-->>- P0: return
    P0->>+ P376: calls
    P376-->>- P0: return
    P0->>+ P377: calls
    P377-->>- P0: return
    P0->>+ P378: calls
    P378-->>- P0: return
    P0->>+ P379: calls
    P379-->>- P0: return
    P0->>+ P380: calls
    P380-->>- P0: return
    P0->>+ P381: calls
    P381-->>- P0: return
    P0->>+ P382: calls
    P382-->>- P0: return
    P0->>+ P383: calls
    P383-->>- P0: return
```

## Connections by Relation

### calls
- [[guard_outputs()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[convert()]] `INFERRED`
- [[build()]] `INFERRED`
- [[load_dino_costmap()]] `INFERRED`
- [[read()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[main()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[build_images_manifest()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[cmd_sweep()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`

### contains
- [[build_detailed_report_2026-10-06.js]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
