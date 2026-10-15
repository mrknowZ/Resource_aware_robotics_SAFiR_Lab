# load()

> God node · 104 connections · [/home/holetown/resource_aware_exploration/ml/exploration/world.py](file:///home/holetown/resource_aware_exploration/ml/exploration/world.py#L37)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load()
    participant P1 as load_dino_costmap()
    participant P2 as str
    participant P3 as guard_outputs()
    participant P4 as convert()
    participant P5 as read_table()
    participant P6 as build()
    participant P7 as prepare()
    participant P8 as main()
    participant P9 as read()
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
    participant P24 as main()
    participant P25 as train()
    participant P26 as main()
    participant P27 as export_evaluation_artifacts()
    participant P28 as .run_cli()
    participant P29 as validate_path_feasibility()
    participant P30 as main()
    participant P31 as main()
    participant P32 as validate_samples()
    participant P33 as main()
    participant P34 as cmd_run()
    participant P35 as main()
    participant P36 as main()
    participant P37 as inspect_bag()
    participant P38 as ._poll_entry()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as main()
    participant P43 as load_nadir_camera_intrinsics()
    participant P44 as main()
    participant P45 as stage()
    participant P46 as main()
    participant P47 as main()
    participant P48 as single_frame_reference()
    participant P49 as stage1()
    participant P50 as main()
    participant P51 as main()
    participant P52 as main()
    participant P53 as main()
    participant P54 as main()
    participant P55 as main()
    participant P56 as load_samples()
    participant P57 as make_kfold()
    participant P58 as make_explicit_folds()
    participant P59 as dino_extractor()
    participant P60 as main()
    participant P61 as cmd_reach_plans()
    participant P62 as main()
    participant P63 as main()
    participant P64 as deploy_figure()
    participant P65 as main()
    participant P66 as drone_features()
    participant P67 as main()
    participant P68 as main()
    participant P69 as main()
    participant P70 as build_datasets_index()
    participant P71 as .add()
    participant P72 as main()
    participant P73 as main()
    participant P74 as drive_leg()
    participant P75 as make_table()
    participant P76 as main()
    participant P77 as geometry_scores()
    participant P78 as main()
    participant P79 as main()
    participant P80 as main()
    participant P81 as main()
    participant P82 as main()
    participant P83 as main()
    participant P84 as main()
    participant P85 as report()
    participant P86 as main()
    participant P87 as analyze()
    participant P88 as main()
    participant P89 as cmd_score()
    participant P90 as main()
    participant P91 as cmd_run()
    participant P92 as main()
    participant P93 as main()
    participant P94 as load_frames()
    participant P95 as step_labels()
    participant P96 as main()
    participant P97 as main()
    participant P98 as main()
    participant P99 as main()
    participant P100 as main()
    participant P101 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P102 as _run_cli()
    participant P103 as test_export_evaluation_artifacts_generates_all_files()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as build_map()
    participant P108 as export_control_log()
    participant P109 as main()
    participant P110 as .__init__()
    participant P111 as photo()
    participant P112 as sh()
    participant P113 as main()
    participant P114 as main()
    participant P115 as main()
    participant P116 as test_views_field_and_dino_path_with_stub()
    participant P117 as main()
    participant P118 as validate_folds()
    participant P119 as ._check_velocity()
    participant P120 as import_skeletal_source()
    participant P121 as collect_report()
    participant P122 as md_cell()
    participant P123 as write_report()
    participant P124 as main()
    participant P125 as source_hashes()
    participant P126 as main()
    participant P127 as analyse()
    participant P128 as main()
    participant P129 as main()
    participant P130 as check_run()
    participant P131 as main()
    participant P132 as main()
    participant P133 as load_passes()
    participant P134 as oof()
    participant P135 as preds()
    participant P136 as test_argv_preserves_spaces_without_shell_eval()
    participant P137 as test_scripted_import_does_not_certify_unknown_clock()
    participant P138 as test_e2e_cli_live_evaluation_execution()
    participant P139 as build_backbone_metadata()
    participant P140 as path_label_fractions()
    participant P141 as simulation_transit_planner()
    participant P142 as build_front_images()
    participant P143 as ._consume_response()
    participant P144 as finish()
    participant P145 as main()
    participant P146 as first_git_date()
    participant P147 as main()
    participant P148 as crash_report()
    participant P149 as load_scans()
    participant P150 as cmd_predict()
    participant P151 as wheel_energy_build_info()
    participant P152 as wheel_energy_line()
    participant P153 as measured_pitch()
    participant P154 as cmd_report()
    participant P155 as main()
    participant P156 as step_models()
    participant P157 as read_manifests()
    participant P158 as preds()
    participant P159 as load()
    participant P160 as cols()
    participant P161 as preds()
    participant P162 as shifts()
    participant P163 as init_drone()
    participant P164 as main()
    participant P165 as preds()
    participant P166 as source_provenance()
    participant P167 as test_blocked_preflight_cannot_start_recorder()
    participant P168 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P169 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P170 as make_fixture_capture()
    participant P171 as test_paper_table1_paired_comparison()
    participant P172 as test_explicit_overwrite_cli()
    participant P173 as test_pair_builder_duplicate_is_rejected()
    participant P174 as test_block_fold_builder_refuses_empty_test_group()
    participant P175 as test_e2e_cli_zero_variance_rejected()
    participant P176 as .test_zero_variance_input_exit_code_2()
    participant P177 as .test_non_finite_input_exit_code_1()
    participant P178 as .test_start_inside_obstacle_exit_code_3()
    participant P179 as .test_unreachable_goal_exit_code_3()
    participant P180 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P181 as test_visualize_start_equals_goal()
    participant P182 as test_visualize_invalid_costmap_raises()
    participant P183 as model_record()
    participant P184 as main()
    participant P185 as finish()
    participant P186 as set_table()
    participant P187 as main()
    participant P188 as check()
    participant P189 as husky_pose()
    participant P190 as camera_info()
    participant P191 as cmd_refs()
    participant P192 as main()
    participant P193 as git_commit()
    participant P194 as step_dataset()
    participant P195 as main()
    participant P196 as main()
    participant P197 as recorder_command()
    participant P198 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P199 as test_end_to_end_resnet18_on_fixture()
    participant P200 as test_active_cli_refuses_existing_output_before_input_io()
    participant P201 as test_score_requires_capture_gates_and_observed_event()
    participant P202 as test_e2e_cli_quarantine_path_rejected()
    participant P203 as test_load_dino_costmap_from_live_tokens()
    participant P204 as test_load_dino_costmap_from_directory()
    participant P205 as test_load_dino_costmap_with_fixture_weights()
    participant P206 as test_fixture_without_allow_fixture_rejected()
    participant P207 as test_quarantine_data_strictly_rejected()
    participant P208 as main()
    participant P209 as find_drone_image_dir()
    participant P210 as generate_launch_description()
    participant P211 as page()
    participant P212 as run()
    participant P213 as fmt_num()
    participant P214 as session_gate_summary()
    participant P215 as main()
    participant P216 as main()
    participant P217 as step_bootstrap()
    participant P218 as rows()
    participant P219 as .img()
    participant P220 as do_front()
    participant P221 as do_drone()
    participant P222 as test_recorder_gracefully_stops_only_its_child()
    participant P223 as test_front_cutter_rejects_zip_truncation_before_io()
    participant P224 as test_image_time_uses_spatial_center_and_preserves_legacy_labels()
    participant P225 as test_source_frames_never_cross_spatial_roles()
    participant P226 as test_fixture_refused_without_flag()
    participant P227 as test_refuses_existing_file()
    participant P228 as tick()
    participant P229 as run_all_adversarial_tests()
    participant P230 as .takeoff_callback()
    participant P231 as main()
    participant P232 as .takeoff_cb()
    participant P233 as .land_cb()
    participant P234 as .land_callback()
    participant P235 as .__init__()
    participant P236 as path
    participant P237 as ValueError
    participant P238 as .update()
    participant P239 as head()
    participant P240 as .test_non_square_token_counts_raise_runtime_error()
    participant P241 as .test_fixture_without_allow_fixture_prohibited()
    participant P242 as test_zero_variance_costmap_rejection()
    participant P243 as test_invalid_shape_tokens_rejected()
    participant P244 as test_nan_tokens_rejected()
    participant P245 as _build_mlp_head()
    participant P246 as .test_strictly_flat_arrays_rejected()
    participant P247 as .test_std_below_min_acceptable_variance_rejected()
    participant P248 as .test_std_exactly_at_threshold_rejected()
    participant P249 as .test_single_pixel_perturbation_rejected()
    participant P250 as .test_out_of_bounds_clipping_to_constant_rejected()
    participant P251 as .test_valid_variance_accepted()
    participant P252 as .test_unsupported_tensor_dimensions()
    participant P253 as .test_nan_and_inf_detection()
    participant P254 as .test_out_of_range_costs_clipping()
    participant P255 as .test_quarantine_path_strictly_prohibited()
    participant P256 as main()
    participant P257 as load_calib()
    participant P258 as build_layers()
    participant P259 as evaluate()
    participant P260 as main()
    participant P261 as cmd_reproduce()
    participant P262 as main()
    participant P263 as main()
    participant P264 as evaluate()
    participant P265 as main()
    participant P266 as main()
    participant P267 as main()
    participant P268 as main()
    participant P269 as main()
    participant P270 as main()
    participant P271 as main()
    participant P272 as main()
    participant P273 as extract()
    participant P274 as dinov2()
    participant P275 as main()
    participant P276 as main()
    participant P277 as main()
    participant P278 as .test_artifact_export_with_varied_parameters()
    participant P279 as main()
    participant P280 as main()
    participant P281 as main()
    participant P282 as main()
    participant P283 as main()
    participant P284 as init_front()
    participant P285 as main()
    participant P286 as main()
    participant P287 as model()
    participant P288 as whole_frame()
    participant P289 as raw_image()
    participant P290 as .structure()
    participant P291 as main()
    participant P292 as main()
    participant P293 as lidar_scan_outcomes()
    participant P294 as poses()
    participant P295 as main()
    participant P296 as .test_existing_results_json_schema()
    participant P297 as load_frames()
    participant P298 as .__init__()
    participant P299 as pooled_windows()
    participant P300 as route()
    participant P301 as .__init__()
    participant P302 as .scan()
    participant P303 as .__init__()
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
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P236: calls
    P236-->>- P1: return
    P1->>+ P237: calls
    P237-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P238: calls
    P238-->>- P1: return
    P1->>+ P117: calls
    P117-->>- P1: return
    P1->>+ P239: calls
    P239-->>- P1: return
    P1->>+ P240: calls
    P240-->>- P1: return
    P1->>+ P241: calls
    P241-->>- P1: return
    P1->>+ P203: calls
    P203-->>- P1: return
    P1->>+ P204: calls
    P204-->>- P1: return
    P1->>+ P205: calls
    P205-->>- P1: return
    P1->>+ P242: calls
    P242-->>- P1: return
    P1->>+ P206: calls
    P206-->>- P1: return
    P1->>+ P207: calls
    P207-->>- P1: return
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
    P1->>+ P255: calls
    P255-->>- P1: return
    P0->>+ P256: calls
    P256-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P257: calls
    P257-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P258: calls
    P258-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P35: calls
    P35-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P262: calls
    P262-->>- P0: return
    P0->>+ P36: calls
    P36-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P263: calls
    P263-->>- P0: return
    P0->>+ P41: calls
    P41-->>- P0: return
    P0->>+ P42: calls
    P42-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P46: calls
    P46-->>- P0: return
    P0->>+ P48: calls
    P48-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P51: calls
    P51-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P267: calls
    P267-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P268: calls
    P268-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P269: calls
    P269-->>- P0: return
    P0->>+ P67: calls
    P67-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P270: calls
    P270-->>- P0: return
    P0->>+ P271: calls
    P271-->>- P0: return
    P0->>+ P272: calls
    P272-->>- P0: return
    P0->>+ P273: calls
    P273-->>- P0: return
    P0->>+ P274: calls
    P274-->>- P0: return
    P0->>+ P275: calls
    P275-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P276: calls
    P276-->>- P0: return
    P0->>+ P80: calls
    P80-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P277: calls
    P277-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P278: calls
    P278-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P279: calls
    P279-->>- P0: return
    P0->>+ P97: calls
    P97-->>- P0: return
    P0->>+ P280: calls
    P280-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P105: calls
    P105-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P281: calls
    P281-->>- P0: return
    P0->>+ P282: calls
    P282-->>- P0: return
    P0->>+ P283: calls
    P283-->>- P0: return
    P0->>+ P284: calls
    P284-->>- P0: return
    P0->>+ P285: calls
    P285-->>- P0: return
    P0->>+ P286: calls
    P286-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P287: calls
    P287-->>- P0: return
    P0->>+ P288: calls
    P288-->>- P0: return
    P0->>+ P289: calls
    P289-->>- P0: return
    P0->>+ P290: calls
    P290-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P291: calls
    P291-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P292: calls
    P292-->>- P0: return
    P0->>+ P135: calls
    P135-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P149: calls
    P149-->>- P0: return
    P0->>+ P293: calls
    P293-->>- P0: return
    P0->>+ P158: calls
    P158-->>- P0: return
    P0->>+ P161: calls
    P161-->>- P0: return
    P0->>+ P294: calls
    P294-->>- P0: return
    P0->>+ P163: calls
    P163-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P295: calls
    P295-->>- P0: return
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
    P0->>+ P195: calls
    P195-->>- P0: return
    P0->>+ P301: calls
    P301-->>- P0: return
    P0->>+ P302: calls
    P302-->>- P0: return
    P0->>+ P303: calls
    P303-->>- P0: return
```

## Connections by Relation

### calls
- [[load_dino_costmap()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_calib()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[build_layers()]] `INFERRED`
- [[main()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[cmd_reproduce()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[world.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
