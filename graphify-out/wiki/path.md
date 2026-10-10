# path

> God node · 147 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as path
    participant P1 as convert()
    participant P2 as str
    participant P3 as build()
    participant P4 as load_dino_costmap()
    participant P5 as main()
    participant P6 as run()
    participant P7 as analyze_capture()
    participant P8 as read_table()
    participant P9 as build_images_manifest()
    participant P10 as main()
    participant P11 as train()
    participant P12 as train()
    participant P13 as main()
    participant P14 as main()
    participant P15 as main()
    participant P16 as main()
    participant P17 as export_evaluation_artifacts()
    participant P18 as load_backbone()
    participant P19 as cmd_track()
    participant P20 as cmd_patches()
    participant P21 as .run_cli()
    participant P22 as cmd_sync()
    participant P23 as cmd_speed()
    participant P24 as cmd_run()
    participant P25 as make_fixture()
    participant P26 as main()
    participant P27 as main()
    participant P28 as .sample()
    participant P29 as .run()
    participant P30 as ._poll_entry()
    participant P31 as main()
    participant P32 as main()
    participant P33 as inspect_bag()
    participant P34 as load_nadir_camera_intrinsics()
    participant P35 as main()
    participant P36 as stage()
    participant P37 as main()
    participant P38 as main()
    participant P39 as cmd_reach_plans()
    participant P40 as main()
    participant P41 as .connect()
    participant P42 as main()
    participant P43 as main()
    participant P44 as load_samples()
    participant P45 as .add()
    participant P46 as dino_extractor()
    participant P47 as make_table()
    participant P48 as main()
    participant P49 as geometry_scores()
    participant P50 as main()
    participant P51 as main()
    participant P52 as main()
    participant P53 as main()
    participant P54 as analyze()
    participant P55 as make_kfold()
    participant P56 as cmd_score()
    participant P57 as cmd_run()
    participant P58 as main()
    participant P59 as load_frames()
    participant P60 as step_labels()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P65 as _run_cli()
    participant P66 as main()
    participant P67 as make_explicit_folds()
    participant P68 as build_map()
    participant P69 as main()
    participant P70 as main()
    participant P71 as export_control_log()
    participant P72 as .__init__()
    participant P73 as sh()
    participant P74 as main()
    participant P75 as still_detections()
    participant P76 as test_views_field_and_dino_path_with_stub()
    participant P77 as main()
    participant P78 as test_export_evaluation_artifacts_generates_all_files()
    participant P79 as ._check_velocity()
    participant P80 as import_skeletal_source()
    participant P81 as collect_report()
    participant P82 as main()
    participant P83 as write_report()
    participant P84 as source_hashes()
    participant P85 as main()
    participant P86 as analyse()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as check_run()
    participant P91 as load_passes()
    participant P92 as main()
    participant P93 as main()
    participant P94 as iter_video()
    participant P95 as test_argv_preserves_spaces_without_shell_eval()
    participant P96 as test_scripted_import_does_not_certify_unknown_clock()
    participant P97 as test_e2e_cli_live_evaluation_execution()
    participant P98 as build_backbone_metadata()
    participant P99 as path_label_fractions()
    participant P100 as build_front_images()
    participant P101 as ._consume_response()
    participant P102 as finish()
    participant P103 as main()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as md_cell()
    participant P108 as first_git_date()
    participant P109 as main()
    participant P110 as crash_report()
    participant P111 as load_scans()
    participant P112 as check()
    participant P113 as cmd_predict()
    participant P114 as wheel_energy_build_info()
    participant P115 as wheel_energy_line()
    participant P116 as measured_pitch()
    participant P117 as cmd_report()
    participant P118 as main()
    participant P119 as main()
    participant P120 as main()
    participant P121 as .lidar_ground_estimate()
    participant P122 as step_models()
    participant P123 as read_manifests()
    participant P124 as load()
    participant P125 as preds()
    participant P126 as main()
    participant P127 as source_provenance()
    participant P128 as test_blocked_preflight_cannot_start_recorder()
    participant P129 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P130 as make_fixture_capture()
    participant P131 as test_paper_table1_paired_comparison()
    participant P132 as test_e2e_cli_zero_variance_rejected()
    participant P133 as .test_zero_variance_input_exit_code_2()
    participant P134 as .test_non_finite_input_exit_code_1()
    participant P135 as .test_start_inside_obstacle_exit_code_3()
    participant P136 as .test_unreachable_goal_exit_code_3()
    participant P137 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P138 as test_visualize_start_equals_goal()
    participant P139 as test_visualize_invalid_costmap_raises()
    participant P140 as main()
    participant P141 as finish()
    participant P142 as main()
    participant P143 as main()
    participant P144 as main()
    participant P145 as main()
    participant P146 as state_worker()
    participant P147 as .do_GET()
    participant P148 as camera_info()
    participant P149 as cmd_refs()
    participant P150 as main()
    participant P151 as main()
    participant P152 as git_commit()
    participant P153 as step_dataset()
    participant P154 as main()
    participant P155 as read_table()
    participant P156 as recorder_command()
    participant P157 as test_end_to_end_resnet18_on_fixture()
    participant P158 as test_score_requires_capture_gates_and_observed_event()
    participant P159 as test_e2e_cli_quarantine_path_rejected()
    participant P160 as test_load_dino_costmap_from_live_tokens()
    participant P161 as test_load_dino_costmap_from_directory()
    participant P162 as test_load_dino_costmap_with_fixture_weights()
    participant P163 as test_fixture_without_allow_fixture_rejected()
    participant P164 as test_quarantine_data_strictly_rejected()
    participant P165 as main()
    participant P166 as find_drone_image_dir()
    participant P167 as generate_launch_description()
    participant P168 as run()
    participant P169 as fmt_num()
    participant P170 as session_gate_summary()
    participant P171 as main()
    participant P172 as main()
    participant P173 as get_pose_and_state()
    participant P174 as main()
    participant P175 as .do_GET()
    participant P176 as step_bootstrap()
    participant P177 as test_recorder_gracefully_stops_only_its_child()
    participant P178 as test_fixture_refused_without_flag()
    participant P179 as tick()
    participant P180 as run_all_adversarial_tests()
    participant P181 as .takeoff_callback()
    participant P182 as main()
    participant P183 as .takeoff_cb()
    participant P184 as .land_cb()
    participant P185 as .land_callback()
    participant P186 as .__init__()
    participant P187 as OPEN
    participant P188 as write()
    participant P189 as aligned_patch()
    participant P190 as grab()
    participant P191 as write_csv()
    participant P192 as main()
    participant P193 as main()
    participant P194 as .__getitem__()
    participant P195 as read_pose_world_frame()
    participant P196 as read_imu_txt()
    participant P197 as convert_pose_table()
    participant P198 as main()
    participant P199 as main()
    participant P200 as .__getitem__()
    participant P201 as detect_bumper()
    participant P202 as ._paper_batch()
    participant P203 as test_hercules_import_feeds_pipeline_build()
    participant P204 as convert_imu_table()
    participant P205 as load_rgb()
    participant P206 as get_image()
    participant P207 as test_fixture_domain_rejected_for_real_config()
    participant P208 as write_provenance_files()
    participant P209 as patch_features()
    participant P210 as dark_blob_fraction()
    participant P211 as test_missing_husky_imu_raises()
    participant P212 as test_missing_drone_images_raises()
    participant P213 as test_gravity_sign_warning_flagged()
    participant P214 as sha256()
    participant P215 as make_fixture()
    participant P216 as cmd_sweep()
    participant P217 as build_layers()
    participant P218 as evaluate()
    participant P219 as make_hercules_fixture()
    participant P220 as cmd_reproduce()
    participant P221 as audit_bag()
    participant P222 as evaluate()
    participant P223 as cmd_plans()
    participant P224 as drive_key()
    participant P225 as write_json()
    participant P226 as load_manifest()
    participant P227 as drive()
    participant P228 as ._init_paper()
    participant P229 as main()
    participant P230 as main()
    participant P231 as main()
    participant P232 as record_process()
    participant P233 as validate_gltf_files()
    participant P234 as sha256_file()
    participant P235 as photo()
    participant P236 as digest()
    participant P237 as main()
    participant P238 as _read_space_table()
    participant P239 as write_pipeline_config()
    participant P240 as main()
    participant P241 as main()
    participant P242 as main()
    participant P243 as load_known_area()
    participant P244 as load_sessions()
    participant P245 as main()
    participant P246 as main()
    participant P247 as main()
    participant P248 as patch_m_per_px()
    participant P249 as cmd_table()
    participant P250 as post_drive_plans()
    participant P251 as main()
    participant P252 as new_dir()
    participant P253 as load_track()
    participant P254 as find_table()
    participant P255 as load_config()
    participant P256 as read_active_settings()
    participant P257 as staged_tables()
    participant P258 as main()
    participant P259 as print_report()
    participant P260 as load_frames()
    participant P261 as spawn_offsets()
    participant P262 as reference_en()
    participant P263 as final_pose_en()
    participant P264 as .__init__()
    participant P265 as fig_registration()
    participant P266 as fig_scatter()
    participant P267 as scan_downloads_for_pack()
    participant P268 as sha()
    participant P269 as read_meta_domain()
    participant P270 as cmd_srt()
    participant P271 as main()
    participant P272 as sha()
    participant P273 as .setUp()
    participant P274 as main()
    participant P275 as main()
    participant P276 as prior_throttle()
    participant P277 as truth_medians()
    participant P278 as fig_labels()
    participant P279 as fig_forest()
    participant P280 as load_manifest()
    participant P281 as link_tree()
    participant P282 as .__init__()
    participant P283 as font()
    participant P284 as .__init__()
    participant P285 as .__init__()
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
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P187: calls
    P187-->>- P1: return
    P1->>+ P188: calls
    P188-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P189: calls
    P189-->>- P1: return
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P190: calls
    P190-->>- P1: return
    P1->>+ P40: calls
    P40-->>- P1: return
    P1->>+ P191: calls
    P191-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P59: calls
    P59-->>- P1: return
    P1->>+ P192: calls
    P192-->>- P1: return
    P1->>+ P193: calls
    P193-->>- P1: return
    P1->>+ P64: calls
    P64-->>- P1: return
    P1->>+ P194: calls
    P194-->>- P1: return
    P1->>+ P195: calls
    P195-->>- P1: return
    P1->>+ P196: calls
    P196-->>- P1: return
    P1->>+ P197: calls
    P197-->>- P1: return
    P1->>+ P85: calls
    P85-->>- P1: return
    P1->>+ P198: calls
    P198-->>- P1: return
    P1->>+ P199: calls
    P199-->>- P1: return
    P1->>+ P200: calls
    P200-->>- P1: return
    P1->>+ P140: calls
    P140-->>- P1: return
    P1->>+ P201: calls
    P201-->>- P1: return
    P1->>+ P202: calls
    P202-->>- P1: return
    P1->>+ P203: calls
    P203-->>- P1: return
    P1->>+ P204: calls
    P204-->>- P1: return
    P1->>+ P166: calls
    P166-->>- P1: return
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
    P0->>+ P214: calls
    P214-->>- P0: return
    P0->>+ P3: calls
    P3-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P215: calls
    P215-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P216: calls
    P216-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P217: calls
    P217-->>- P0: return
    P0->>+ P218: calls
    P218-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P219: calls
    P219-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P220: calls
    P220-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P221: calls
    P221-->>- P0: return
    P0->>+ P222: calls
    P222-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P34: calls
    P34-->>- P0: return
    P0->>+ P223: calls
    P223-->>- P0: return
    P0->>+ P35: calls
    P35-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P224: calls
    P224-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P42: calls
    P42-->>- P0: return
    P0->>+ P225: calls
    P225-->>- P0: return
    P0->>+ P226: calls
    P226-->>- P0: return
    P0->>+ P44: calls
    P44-->>- P0: return
    P0->>+ P45: calls
    P45-->>- P0: return
    P0->>+ P227: calls
    P227-->>- P0: return
    P0->>+ P47: calls
    P47-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P51: calls
    P51-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P56: calls
    P56-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P59: calls
    P59-->>- P0: return
    P0->>+ P228: calls
    P228-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P229: calls
    P229-->>- P0: return
    P0->>+ P230: calls
    P230-->>- P0: return
    P0->>+ P231: calls
    P231-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P232: calls
    P232-->>- P0: return
    P0->>+ P233: calls
    P233-->>- P0: return
    P0->>+ P234: calls
    P234-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P236: calls
    P236-->>- P0: return
    P0->>+ P237: calls
    P237-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
    P0->>+ P238: calls
    P238-->>- P0: return
    P0->>+ P239: calls
    P239-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P240: calls
    P240-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P241: calls
    P241-->>- P0: return
    P0->>+ P242: calls
    P242-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P243: calls
    P243-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P106: calls
    P106-->>- P0: return
    P0->>+ P244: calls
    P244-->>- P0: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P247: calls
    P247-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P248: calls
    P248-->>- P0: return
    P0->>+ P249: calls
    P249-->>- P0: return
    P0->>+ P117: calls
    P117-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P250: calls
    P250-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P123: calls
    P123-->>- P0: return
    P0->>+ P251: calls
    P251-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P252: calls
    P252-->>- P0: return
    P0->>+ P253: calls
    P253-->>- P0: return
    P0->>+ P254: calls
    P254-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P255: calls
    P255-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P256: calls
    P256-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P257: calls
    P257-->>- P0: return
    P0->>+ P258: calls
    P258-->>- P0: return
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P145: calls
    P145-->>- P0: return
    P0->>+ P148: calls
    P148-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P262: calls
    P262-->>- P0: return
    P0->>+ P263: calls
    P263-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P267: calls
    P267-->>- P0: return
    P0->>+ P154: calls
    P154-->>- P0: return
    P0->>+ P268: calls
    P268-->>- P0: return
    P0->>+ P269: calls
    P269-->>- P0: return
    P0->>+ P270: calls
    P270-->>- P0: return
    P0->>+ P271: calls
    P271-->>- P0: return
    P0->>+ P272: calls
    P272-->>- P0: return
    P0->>+ P166: calls
    P166-->>- P0: return
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P273: calls
    P273-->>- P0: return
    P0->>+ P274: calls
    P274-->>- P0: return
    P0->>+ P275: calls
    P275-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P276: calls
    P276-->>- P0: return
    P0->>+ P277: calls
    P277-->>- P0: return
    P0->>+ P278: calls
    P278-->>- P0: return
    P0->>+ P279: calls
    P279-->>- P0: return
    P0->>+ P280: calls
    P280-->>- P0: return
    P0->>+ P281: calls
    P281-->>- P0: return
    P0->>+ P282: calls
    P282-->>- P0: return
    P0->>+ P283: calls
    P283-->>- P0: return
    P0->>+ P284: calls
    P284-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P285: calls
    P285-->>- P0: return
```

## Connections by Relation

### calls
- [[convert()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[build()]] `INFERRED`
- [[load_dino_costmap()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[build_images_manifest()]] `INFERRED`
- [[main()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[cmd_sweep()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[build_layers()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[cmd_sync()]] `INFERRED`
- [[cmd_speed()]] `INFERRED`

### contains
- [[build_detailed_report_2026-10-06.js]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
