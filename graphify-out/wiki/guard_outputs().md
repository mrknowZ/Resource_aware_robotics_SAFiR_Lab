# guard_outputs()

> God node · 110 connections · [/home/holetown/resource_aware_exploration/scripts/field/output_safety.py](file:///home/holetown/resource_aware_exploration/scripts/field/output_safety.py#L10)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as guard_outputs()
    participant P1 as str
    participant P2 as convert()
    participant P3 as OPEN
    participant P4 as path
    participant P5 as prepare()
    participant P6 as write()
    participant P7 as build_images_manifest()
    participant P8 as main()
    participant P9 as grab()
    participant P10 as load_nadir_camera_intrinsics()
    participant P11 as main()
    participant P12 as main()
    participant P13 as aligned_patch()
    participant P14 as main()
    participant P15 as main()
    participant P16 as .add()
    participant P17 as main()
    participant P18 as main()
    participant P19 as .publish_image()
    participant P20 as load_frames()
    participant P21 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P22 as photo()
    participant P23 as crop_features()
    participant P24 as .__getitem__()
    participant P25 as read_pose_world_frame()
    participant P26 as read_imu_txt()
    participant P27 as convert_pose_table()
    participant P28 as .__getitem__()
    participant P29 as write_csv()
    participant P30 as main()
    participant P31 as detect_bumper()
    participant P32 as .sheet()
    participant P33 as survey_rgb()
    participant P34 as ._paper_batch()
    participant P35 as test_hercules_import_feeds_pipeline_build()
    participant P36 as convert_imu_table()
    participant P37 as find_drone_image_dir()
    participant P38 as crop_to()
    participant P39 as crop_to()
    participant P40 as load_rgb()
    participant P41 as grab()
    participant P42 as .__init__()
    participant P43 as test_fixture_domain_rejected_for_real_config()
    participant P44 as write_provenance_files()
    participant P45 as patch_features()
    participant P46 as dark_blob_fraction()
    participant P47 as test_missing_husky_imu_raises()
    participant P48 as test_missing_drone_images_raises()
    participant P49 as test_gravity_sign_warning_flagged()
    participant P50 as main()
    participant P51 as read_table()
    participant P52 as build()
    participant P53 as load_dino_costmap()
    participant P54 as main()
    participant P55 as run()
    participant P56 as analyze_capture()
    participant P57 as main()
    participant P58 as train()
    participant P59 as train()
    participant P60 as load_backbone()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as main()
    participant P65 as main()
    participant P66 as main()
    participant P67 as run()
    participant P68 as train()
    participant P69 as main()
    participant P70 as export_evaluation_artifacts()
    participant P71 as .run_cli()
    participant P72 as validate_path_feasibility()
    participant P73 as main()
    participant P74 as main()
    participant P75 as validate_samples()
    participant P76 as main()
    participant P77 as cmd_run()
    participant P78 as main()
    participant P79 as inspect_bag()
    participant P80 as main()
    participant P81 as main()
    participant P82 as ._poll_entry()
    participant P83 as main()
    participant P84 as main()
    participant P85 as main()
    participant P86 as main()
    participant P87 as main()
    participant P88 as stage()
    participant P89 as main()
    participant P90 as single_frame_reference()
    participant P91 as stage1()
    participant P92 as main()
    participant P93 as main()
    participant P94 as main()
    participant P95 as main()
    participant P96 as main()
    participant P97 as main()
    participant P98 as load_samples()
    participant P99 as make_kfold()
    participant P100 as make_explicit_folds()
    participant P101 as dino_extractor()
    participant P102 as main()
    participant P103 as main()
    participant P104 as drive_leg()
    participant P105 as cmd_reach_plans()
    participant P106 as main()
    participant P107 as deploy_figure()
    participant P108 as main()
    participant P109 as main()
    participant P110 as drone_features()
    participant P111 as main()
    participant P112 as main()
    participant P113 as main()
    participant P114 as build_datasets_index()
    participant P115 as main()
    participant P116 as measure_leg()
    participant P117 as make_table()
    participant P118 as main()
    participant P119 as geometry_scores()
    participant P120 as main()
    participant P121 as main()
    participant P122 as main()
    participant P123 as main()
    participant P124 as main()
    participant P125 as main()
    participant P126 as report()
    participant P127 as main()
    participant P128 as test_export_evaluation_artifacts_generates_all_files()
    participant P129 as analyze()
    participant P130 as main()
    participant P131 as cmd_score()
    participant P132 as cmd_run()
    participant P133 as main()
    participant P134 as main()
    participant P135 as step_labels()
    participant P136 as main()
    participant P137 as main()
    participant P138 as main()
    participant P139 as main()
    participant P140 as main()
    participant P141 as _run_cli()
    participant P142 as main()
    participant P143 as main()
    participant P144 as main()
    participant P145 as build_map()
    participant P146 as write_record()
    participant P147 as export_control_log()
    participant P148 as main()
    participant P149 as check_run()
    participant P150 as .__init__()
    participant P151 as sh()
    participant P152 as main()
    participant P153 as main()
    participant P154 as main()
    participant P155 as test_views_field_and_dino_path_with_stub()
    participant P156 as main()
    participant P157 as test_e2e_cli_live_evaluation_execution()
    participant P158 as validate_folds()
    participant P159 as ._check_velocity()
    participant P160 as import_skeletal_source()
    participant P161 as collect_report()
    participant P162 as md_cell()
    participant P163 as write_report()
    participant P164 as main()
    participant P165 as crash_report()
    participant P166 as source_hashes()
    participant P167 as main()
    participant P168 as place_husky()
    participant P169 as cmd_report()
    participant P170 as analyse()
    participant P171 as main()
    participant P172 as main()
    participant P173 as main()
    participant P174 as main()
    participant P175 as cols()
    participant P176 as load_passes()
    participant P177 as oof()
    participant P178 as preds()
    participant P179 as test_argv_preserves_spaces_without_shell_eval()
    participant P180 as test_blocked_preflight_cannot_start_recorder()
    participant P181 as test_scripted_import_does_not_certify_unknown_clock()
    participant P182 as test_visualize_start_equals_goal()
    participant P183 as build_backbone_metadata()
    participant P184 as path_label_fractions()
    participant P185 as simulation_transit_planner()
    participant P186 as build_front_images()
    participant P187 as ._consume_response()
    participant P188 as finish()
    participant P189 as main()
    participant P190 as first_git_date()
    participant P191 as make_mp4()
    participant P192 as main()
    participant P193 as load_scans()
    participant P194 as cmd_predict()
    participant P195 as wheel_energy_build_info()
    participant P196 as wheel_energy_line()
    participant P197 as measured_pitch()
    participant P198 as main()
    participant P199 as main()
    participant P200 as load_segments()
    participant P201 as read()
    participant P202 as step_models()
    participant P203 as read_manifests()
    participant P204 as preds()
    participant P205 as load()
    participant P206 as preds()
    participant P207 as shifts()
    participant P208 as init_drone()
    participant P209 as main()
    participant P210 as preds()
    participant P211 as source_provenance()
    participant P212 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P213 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P214 as make_fixture_capture()
    participant P215 as test_paper_table1_paired_comparison()
    participant P216 as test_explicit_overwrite_cli()
    participant P217 as test_pair_builder_duplicate_is_rejected()
    participant P218 as test_block_fold_builder_refuses_empty_test_group()
    participant P219 as test_e2e_cli_zero_variance_rejected()
    participant P220 as .test_zero_variance_input_exit_code_2()
    participant P221 as .test_non_finite_input_exit_code_1()
    participant P222 as .test_start_inside_obstacle_exit_code_3()
    participant P223 as .test_unreachable_goal_exit_code_3()
    participant P224 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P225 as test_visualize_invalid_costmap_raises()
    participant P226 as model_record()
    participant P227 as finish()
    participant P228 as set_table()
    participant P229 as picture()
    participant P230 as bullets()
    participant P231 as picture()
    participant P232 as main()
    participant P233 as check()
    participant P234 as husky_pose()
    participant P235 as drone_video()
    participant P236 as camera_info()
    participant P237 as cmd_refs()
    participant P238 as git_commit()
    participant P239 as step_dataset()
    participant P240 as main()
    participant P241 as main()
    participant P242 as recorder_command()
    participant P243 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P244 as render()
    participant P245 as test_end_to_end_resnet18_on_fixture()
    participant P246 as test_active_cli_refuses_existing_output_before_input_io()
    participant P247 as test_score_requires_capture_gates_and_observed_event()
    participant P248 as test_e2e_cli_quarantine_path_rejected()
    participant P249 as test_load_dino_costmap_from_live_tokens()
    participant P250 as test_load_dino_costmap_from_directory()
    participant P251 as test_load_dino_costmap_with_fixture_weights()
    participant P252 as test_fixture_without_allow_fixture_rejected()
    participant P253 as test_quarantine_data_strictly_rejected()
    participant P254 as main()
    participant P255 as generate_launch_description()
    participant P256 as page()
    participant P257 as bullets()
    participant P258 as table()
    participant P259 as divider()
    participant P260 as table()
    participant P261 as divider()
    participant P262 as pic()
    participant P263 as page()
    participant P264 as run()
    participant P265 as fmt_num()
    participant P266 as session_gate_summary()
    participant P267 as main()
    participant P268 as main()
    participant P269 as step_bootstrap()
    participant P270 as rows()
    participant P271 as .img()
    participant P272 as do_front()
    participant P273 as do_drone()
    participant P274 as test_recorder_gracefully_stops_only_its_child()
    participant P275 as test_front_cutter_rejects_zip_truncation_before_io()
    participant P276 as test_image_time_uses_spatial_center_and_preserves_legacy_labels()
    participant P277 as test_source_frames_never_cross_spatial_roles()
    participant P278 as test_fixture_refused_without_flag()
    participant P279 as test_refuses_existing_file()
    participant P280 as tick()
    participant P281 as run_all_adversarial_tests()
    participant P282 as .takeoff_callback()
    participant P283 as .__init__()
    participant P284 as main()
    participant P285 as .takeoff_cb()
    participant P286 as .land_cb()
    participant P287 as .land_callback()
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
    participant P312 as main()
    participant P313 as main()
    participant P314 as main()
    participant P315 as main()
    participant P316 as main()
    participant P317 as main()
    participant P318 as main()
    participant P319 as main()
    participant P320 as main()
    participant P321 as main()
    participant P322 as main()
    participant P323 as main()
    participant P324 as main()
    participant P325 as main()
    participant P326 as main()
    participant P327 as main()
    participant P328 as main()
    participant P329 as main()
    participant P330 as main()
    participant P331 as main()
    participant P332 as main()
    participant P333 as main()
    participant P334 as main()
    participant P335 as main()
    participant P336 as main()
    participant P337 as main()
    participant P338 as main()
    participant P339 as test_output_overwrite_requires_explicit_flag()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P53: calls
    P53-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P58: calls
    P58-->>- P1: return
    P1->>+ P59: calls
    P59-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P60: calls
    P60-->>- P1: return
    P1->>+ P61: calls
    P61-->>- P1: return
    P1->>+ P62: calls
    P62-->>- P1: return
    P1->>+ P63: calls
    P63-->>- P1: return
    P1->>+ P64: calls
    P64-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P65: calls
    P65-->>- P1: return
    P1->>+ P66: calls
    P66-->>- P1: return
    P1->>+ P67: calls
    P67-->>- P1: return
    P1->>+ P68: calls
    P68-->>- P1: return
    P1->>+ P69: calls
    P69-->>- P1: return
    P1->>+ P70: calls
    P70-->>- P1: return
    P1->>+ P71: calls
    P71-->>- P1: return
    P1->>+ P72: calls
    P72-->>- P1: return
    P1->>+ P73: calls
    P73-->>- P1: return
    P1->>+ P74: calls
    P74-->>- P1: return
    P1->>+ P75: calls
    P75-->>- P1: return
    P1->>+ P76: calls
    P76-->>- P1: return
    P1->>+ P77: calls
    P77-->>- P1: return
    P1->>+ P78: calls
    P78-->>- P1: return
    P1->>+ P79: calls
    P79-->>- P1: return
    P1->>+ P80: calls
    P80-->>- P1: return
    P1->>+ P81: calls
    P81-->>- P1: return
    P1->>+ P82: calls
    P82-->>- P1: return
    P1->>+ P83: calls
    P83-->>- P1: return
    P1->>+ P84: calls
    P84-->>- P1: return
    P1->>+ P85: calls
    P85-->>- P1: return
    P1->>+ P86: calls
    P86-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P87: calls
    P87-->>- P1: return
    P1->>+ P88: calls
    P88-->>- P1: return
    P1->>+ P89: calls
    P89-->>- P1: return
    P1->>+ P90: calls
    P90-->>- P1: return
    P1->>+ P91: calls
    P91-->>- P1: return
    P1->>+ P92: calls
    P92-->>- P1: return
    P1->>+ P93: calls
    P93-->>- P1: return
    P1->>+ P94: calls
    P94-->>- P1: return
    P1->>+ P95: calls
    P95-->>- P1: return
    P1->>+ P96: calls
    P96-->>- P1: return
    P1->>+ P97: calls
    P97-->>- P1: return
    P1->>+ P98: calls
    P98-->>- P1: return
    P1->>+ P99: calls
    P99-->>- P1: return
    P1->>+ P100: calls
    P100-->>- P1: return
    P1->>+ P101: calls
    P101-->>- P1: return
    P1->>+ P102: calls
    P102-->>- P1: return
    P1->>+ P103: calls
    P103-->>- P1: return
    P1->>+ P104: calls
    P104-->>- P1: return
    P1->>+ P105: calls
    P105-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P106: calls
    P106-->>- P1: return
    P1->>+ P107: calls
    P107-->>- P1: return
    P1->>+ P108: calls
    P108-->>- P1: return
    P1->>+ P109: calls
    P109-->>- P1: return
    P1->>+ P110: calls
    P110-->>- P1: return
    P1->>+ P111: calls
    P111-->>- P1: return
    P1->>+ P112: calls
    P112-->>- P1: return
    P1->>+ P113: calls
    P113-->>- P1: return
    P1->>+ P114: calls
    P114-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P115: calls
    P115-->>- P1: return
    P1->>+ P116: calls
    P116-->>- P1: return
    P1->>+ P117: calls
    P117-->>- P1: return
    P1->>+ P118: calls
    P118-->>- P1: return
    P1->>+ P119: calls
    P119-->>- P1: return
    P1->>+ P120: calls
    P120-->>- P1: return
    P1->>+ P121: calls
    P121-->>- P1: return
    P1->>+ P122: calls
    P122-->>- P1: return
    P1->>+ P123: calls
    P123-->>- P1: return
    P1->>+ P124: calls
    P124-->>- P1: return
    P1->>+ P125: calls
    P125-->>- P1: return
    P1->>+ P126: calls
    P126-->>- P1: return
    P1->>+ P127: calls
    P127-->>- P1: return
    P1->>+ P128: calls
    P128-->>- P1: return
    P1->>+ P129: calls
    P129-->>- P1: return
    P1->>+ P130: calls
    P130-->>- P1: return
    P1->>+ P131: calls
    P131-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P132: calls
    P132-->>- P1: return
    P1->>+ P133: calls
    P133-->>- P1: return
    P1->>+ P134: calls
    P134-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P135: calls
    P135-->>- P1: return
    P1->>+ P136: calls
    P136-->>- P1: return
    P1->>+ P137: calls
    P137-->>- P1: return
    P1->>+ P138: calls
    P138-->>- P1: return
    P1->>+ P139: calls
    P139-->>- P1: return
    P1->>+ P140: calls
    P140-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P141: calls
    P141-->>- P1: return
    P1->>+ P142: calls
    P142-->>- P1: return
    P1->>+ P143: calls
    P143-->>- P1: return
    P1->>+ P144: calls
    P144-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P146: calls
    P146-->>- P1: return
    P1->>+ P147: calls
    P147-->>- P1: return
    P1->>+ P148: calls
    P148-->>- P1: return
    P1->>+ P149: calls
    P149-->>- P1: return
    P1->>+ P150: calls
    P150-->>- P1: return
    P1->>+ P22: calls
    P22-->>- P1: return
    P1->>+ P151: calls
    P151-->>- P1: return
    P1->>+ P152: calls
    P152-->>- P1: return
    P1->>+ P153: calls
    P153-->>- P1: return
    P1->>+ P154: calls
    P154-->>- P1: return
    P1->>+ P155: calls
    P155-->>- P1: return
    P1->>+ P156: calls
    P156-->>- P1: return
    P1->>+ P157: calls
    P157-->>- P1: return
    P1->>+ P158: calls
    P158-->>- P1: return
    P1->>+ P159: calls
    P159-->>- P1: return
    P1->>+ P160: calls
    P160-->>- P1: return
    P1->>+ P161: calls
    P161-->>- P1: return
    P1->>+ P162: calls
    P162-->>- P1: return
    P1->>+ P163: calls
    P163-->>- P1: return
    P1->>+ P164: calls
    P164-->>- P1: return
    P1->>+ P165: calls
    P165-->>- P1: return
    P1->>+ P166: calls
    P166-->>- P1: return
    P1->>+ P167: calls
    P167-->>- P1: return
    P1->>+ P168: calls
    P168-->>- P1: return
    P1->>+ P169: calls
    P169-->>- P1: return
    P1->>+ P170: calls
    P170-->>- P1: return
    P1->>+ P171: calls
    P171-->>- P1: return
    P1->>+ P172: calls
    P172-->>- P1: return
    P1->>+ P173: calls
    P173-->>- P1: return
    P1->>+ P174: calls
    P174-->>- P1: return
    P1->>+ P175: calls
    P175-->>- P1: return
    P1->>+ P176: calls
    P176-->>- P1: return
    P1->>+ P177: calls
    P177-->>- P1: return
    P1->>+ P178: calls
    P178-->>- P1: return
    P1->>+ P179: calls
    P179-->>- P1: return
    P1->>+ P180: calls
    P180-->>- P1: return
    P1->>+ P181: calls
    P181-->>- P1: return
    P1->>+ P182: calls
    P182-->>- P1: return
    P1->>+ P183: calls
    P183-->>- P1: return
    P1->>+ P184: calls
    P184-->>- P1: return
    P1->>+ P185: calls
    P185-->>- P1: return
    P1->>+ P186: calls
    P186-->>- P1: return
    P1->>+ P187: calls
    P187-->>- P1: return
    P1->>+ P188: calls
    P188-->>- P1: return
    P1->>+ P189: calls
    P189-->>- P1: return
    P1->>+ P190: calls
    P190-->>- P1: return
    P1->>+ P191: calls
    P191-->>- P1: return
    P1->>+ P192: calls
    P192-->>- P1: return
    P1->>+ P193: calls
    P193-->>- P1: return
    P1->>+ P194: calls
    P194-->>- P1: return
    P1->>+ P195: calls
    P195-->>- P1: return
    P1->>+ P196: calls
    P196-->>- P1: return
    P1->>+ P197: calls
    P197-->>- P1: return
    P1->>+ P198: calls
    P198-->>- P1: return
    P1->>+ P199: calls
    P199-->>- P1: return
    P1->>+ P200: calls
    P200-->>- P1: return
    P1->>+ P201: calls
    P201-->>- P1: return
    P1->>+ P202: calls
    P202-->>- P1: return
    P1->>+ P203: calls
    P203-->>- P1: return
    P1->>+ P204: calls
    P204-->>- P1: return
    P1->>+ P205: calls
    P205-->>- P1: return
    P1->>+ P206: calls
    P206-->>- P1: return
    P1->>+ P207: calls
    P207-->>- P1: return
    P1->>+ P208: calls
    P208-->>- P1: return
    P1->>+ P209: calls
    P209-->>- P1: return
    P1->>+ P210: calls
    P210-->>- P1: return
    P1->>+ P211: calls
    P211-->>- P1: return
    P1->>+ P212: calls
    P212-->>- P1: return
    P1->>+ P213: calls
    P213-->>- P1: return
    P1->>+ P214: calls
    P214-->>- P1: return
    P1->>+ P215: calls
    P215-->>- P1: return
    P1->>+ P216: calls
    P216-->>- P1: return
    P1->>+ P217: calls
    P217-->>- P1: return
    P1->>+ P218: calls
    P218-->>- P1: return
    P1->>+ P219: calls
    P219-->>- P1: return
    P1->>+ P220: calls
    P220-->>- P1: return
    P1->>+ P221: calls
    P221-->>- P1: return
    P1->>+ P222: calls
    P222-->>- P1: return
    P1->>+ P223: calls
    P223-->>- P1: return
    P1->>+ P224: calls
    P224-->>- P1: return
    P1->>+ P225: calls
    P225-->>- P1: return
    P1->>+ P226: calls
    P226-->>- P1: return
    P1->>+ P30: calls
    P30-->>- P1: return
    P1->>+ P227: calls
    P227-->>- P1: return
    P1->>+ P228: calls
    P228-->>- P1: return
    P1->>+ P229: calls
    P229-->>- P1: return
    P1->>+ P230: calls
    P230-->>- P1: return
    P1->>+ P231: calls
    P231-->>- P1: return
    P1->>+ P232: calls
    P232-->>- P1: return
    P1->>+ P233: calls
    P233-->>- P1: return
    P1->>+ P234: calls
    P234-->>- P1: return
    P1->>+ P235: calls
    P235-->>- P1: return
    P1->>+ P236: calls
    P236-->>- P1: return
    P1->>+ P237: calls
    P237-->>- P1: return
    P1->>+ P238: calls
    P238-->>- P1: return
    P1->>+ P239: calls
    P239-->>- P1: return
    P1->>+ P240: calls
    P240-->>- P1: return
    P1->>+ P241: calls
    P241-->>- P1: return
    P1->>+ P242: calls
    P242-->>- P1: return
    P1->>+ P243: calls
    P243-->>- P1: return
    P1->>+ P244: calls
    P244-->>- P1: return
    P1->>+ P245: calls
    P245-->>- P1: return
    P1->>+ P246: calls
    P246-->>- P1: return
    P1->>+ P247: calls
    P247-->>- P1: return
    P1->>+ P248: calls
    P248-->>- P1: return
    P1->>+ P249: calls
    P249-->>- P1: return
    P1->>+ P250: calls
    P250-->>- P1: return
    P1->>+ P251: calls
    P251-->>- P1: return
    P1->>+ P252: calls
    P252-->>- P1: return
    P1->>+ P253: calls
    P253-->>- P1: return
    P1->>+ P254: calls
    P254-->>- P1: return
    P1->>+ P37: calls
    P37-->>- P1: return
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
    P1->>+ P282: calls
    P282-->>- P1: return
    P1->>+ P283: calls
    P283-->>- P1: return
    P1->>+ P284: calls
    P284-->>- P1: return
    P1->>+ P285: calls
    P285-->>- P1: return
    P1->>+ P286: calls
    P286-->>- P1: return
    P1->>+ P287: calls
    P287-->>- P1: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P288: calls
    P288-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P69: calls
    P69-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P289: calls
    P289-->>- P0: return
    P0->>+ P290: calls
    P290-->>- P0: return
    P0->>+ P291: calls
    P291-->>- P0: return
    P0->>+ P292: calls
    P292-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P293: calls
    P293-->>- P0: return
    P0->>+ P85: calls
    P85-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P294: calls
    P294-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P94: calls
    P94-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P97: calls
    P97-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P295: calls
    P295-->>- P0: return
    P0->>+ P296: calls
    P296-->>- P0: return
    P0->>+ P297: calls
    P297-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P298: calls
    P298-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P299: calls
    P299-->>- P0: return
    P0->>+ P300: calls
    P300-->>- P0: return
    P0->>+ P301: calls
    P301-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P302: calls
    P302-->>- P0: return
    P0->>+ P121: calls
    P121-->>- P0: return
    P0->>+ P122: calls
    P122-->>- P0: return
    P0->>+ P123: calls
    P123-->>- P0: return
    P0->>+ P303: calls
    P303-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P304: calls
    P304-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P305: calls
    P305-->>- P0: return
    P0->>+ P306: calls
    P306-->>- P0: return
    P0->>+ P307: calls
    P307-->>- P0: return
    P0->>+ P308: calls
    P308-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P309: calls
    P309-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P310: calls
    P310-->>- P0: return
    P0->>+ P311: calls
    P311-->>- P0: return
    P0->>+ P312: calls
    P312-->>- P0: return
    P0->>+ P313: calls
    P313-->>- P0: return
    P0->>+ P148: calls
    P148-->>- P0: return
    P0->>+ P314: calls
    P314-->>- P0: return
    P0->>+ P315: calls
    P315-->>- P0: return
    P0->>+ P316: calls
    P316-->>- P0: return
    P0->>+ P317: calls
    P317-->>- P0: return
    P0->>+ P153: calls
    P153-->>- P0: return
    P0->>+ P164: calls
    P164-->>- P0: return
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P173: calls
    P173-->>- P0: return
    P0->>+ P174: calls
    P174-->>- P0: return
    P0->>+ P318: calls
    P318-->>- P0: return
    P0->>+ P319: calls
    P319-->>- P0: return
    P0->>+ P320: calls
    P320-->>- P0: return
    P0->>+ P321: calls
    P321-->>- P0: return
    P0->>+ P322: calls
    P322-->>- P0: return
    P0->>+ P323: calls
    P323-->>- P0: return
    P0->>+ P324: calls
    P324-->>- P0: return
    P0->>+ P325: calls
    P325-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P326: calls
    P326-->>- P0: return
    P0->>+ P327: calls
    P327-->>- P0: return
    P0->>+ P328: calls
    P328-->>- P0: return
    P0->>+ P329: calls
    P329-->>- P0: return
    P0->>+ P330: calls
    P330-->>- P0: return
    P0->>+ P331: calls
    P331-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P332: calls
    P332-->>- P0: return
    P0->>+ P333: calls
    P333-->>- P0: return
    P0->>+ P334: calls
    P334-->>- P0: return
    P0->>+ P335: calls
    P335-->>- P0: return
    P0->>+ P336: calls
    P336-->>- P0: return
    P0->>+ P337: calls
    P337-->>- P0: return
    P0->>+ P338: calls
    P338-->>- P0: return
    P0->>+ P339: calls
    P339-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[path]] `INFERRED`
- [[prepare()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[output_safety.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
