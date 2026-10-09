# path

> God node · 137 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L3)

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
    participant P8 as build_images_manifest()
    participant P9 as main()
    participant P10 as read_table()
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
    participant P32 as inspect_bag()
    participant P33 as load_nadir_camera_intrinsics()
    participant P34 as main()
    participant P35 as stage()
    participant P36 as main()
    participant P37 as main()
    participant P38 as cmd_reach_plans()
    participant P39 as main()
    participant P40 as .connect()
    participant P41 as main()
    participant P42 as main()
    participant P43 as load_samples()
    participant P44 as .add()
    participant P45 as dino_extractor()
    participant P46 as make_table()
    participant P47 as main()
    participant P48 as geometry_scores()
    participant P49 as main()
    participant P50 as main()
    participant P51 as analyze()
    participant P52 as make_kfold()
    participant P53 as cmd_score()
    participant P54 as cmd_run()
    participant P55 as main()
    participant P56 as load_frames()
    participant P57 as step_labels()
    participant P58 as main()
    participant P59 as main()
    participant P60 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P61 as _run_cli()
    participant P62 as main()
    participant P63 as make_explicit_folds()
    participant P64 as build_map()
    participant P65 as main()
    participant P66 as main()
    participant P67 as export_control_log()
    participant P68 as .__init__()
    participant P69 as sh()
    participant P70 as main()
    participant P71 as still_detections()
    participant P72 as test_views_field_and_dino_path_with_stub()
    participant P73 as main()
    participant P74 as test_export_evaluation_artifacts_generates_all_files()
    participant P75 as ._check_velocity()
    participant P76 as import_skeletal_source()
    participant P77 as collect_report()
    participant P78 as write_report()
    participant P79 as source_hashes()
    participant P80 as main()
    participant P81 as analyse()
    participant P82 as main()
    participant P83 as main()
    participant P84 as main()
    participant P85 as check_run()
    participant P86 as load_passes()
    participant P87 as main()
    participant P88 as main()
    participant P89 as iter_video()
    participant P90 as test_argv_preserves_spaces_without_shell_eval()
    participant P91 as test_scripted_import_does_not_certify_unknown_clock()
    participant P92 as test_e2e_cli_live_evaluation_execution()
    participant P93 as build_backbone_metadata()
    participant P94 as path_label_fractions()
    participant P95 as build_front_images()
    participant P96 as ._consume_response()
    participant P97 as finish()
    participant P98 as main()
    participant P99 as main()
    participant P100 as main()
    participant P101 as main()
    participant P102 as md_cell()
    participant P103 as first_git_date()
    participant P104 as main()
    participant P105 as main()
    participant P106 as crash_report()
    participant P107 as load_scans()
    participant P108 as check()
    participant P109 as cmd_predict()
    participant P110 as wheel_energy_build_info()
    participant P111 as wheel_energy_line()
    participant P112 as measured_pitch()
    participant P113 as cmd_report()
    participant P114 as main()
    participant P115 as main()
    participant P116 as main()
    participant P117 as .lidar_ground_estimate()
    participant P118 as step_models()
    participant P119 as read_manifests()
    participant P120 as source_provenance()
    participant P121 as test_blocked_preflight_cannot_start_recorder()
    participant P122 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P123 as make_fixture_capture()
    participant P124 as test_paper_table1_paired_comparison()
    participant P125 as test_e2e_cli_zero_variance_rejected()
    participant P126 as .test_zero_variance_input_exit_code_2()
    participant P127 as .test_non_finite_input_exit_code_1()
    participant P128 as .test_start_inside_obstacle_exit_code_3()
    participant P129 as .test_unreachable_goal_exit_code_3()
    participant P130 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P131 as test_visualize_start_equals_goal()
    participant P132 as test_visualize_invalid_costmap_raises()
    participant P133 as main()
    participant P134 as finish()
    participant P135 as main()
    participant P136 as main()
    participant P137 as main()
    participant P138 as main()
    participant P139 as state_worker()
    participant P140 as .do_GET()
    participant P141 as camera_info()
    participant P142 as cmd_refs()
    participant P143 as main()
    participant P144 as main()
    participant P145 as git_commit()
    participant P146 as step_dataset()
    participant P147 as main()
    participant P148 as read_table()
    participant P149 as recorder_command()
    participant P150 as test_end_to_end_resnet18_on_fixture()
    participant P151 as test_score_requires_capture_gates_and_observed_event()
    participant P152 as test_e2e_cli_quarantine_path_rejected()
    participant P153 as test_load_dino_costmap_from_live_tokens()
    participant P154 as test_load_dino_costmap_from_directory()
    participant P155 as test_load_dino_costmap_with_fixture_weights()
    participant P156 as test_fixture_without_allow_fixture_rejected()
    participant P157 as test_quarantine_data_strictly_rejected()
    participant P158 as main()
    participant P159 as find_drone_image_dir()
    participant P160 as generate_launch_description()
    participant P161 as run()
    participant P162 as fmt_num()
    participant P163 as session_gate_summary()
    participant P164 as main()
    participant P165 as main()
    participant P166 as get_pose_and_state()
    participant P167 as main()
    participant P168 as .do_GET()
    participant P169 as step_bootstrap()
    participant P170 as test_recorder_gracefully_stops_only_its_child()
    participant P171 as test_fixture_refused_without_flag()
    participant P172 as tick()
    participant P173 as run_all_adversarial_tests()
    participant P174 as .takeoff_callback()
    participant P175 as main()
    participant P176 as .takeoff_cb()
    participant P177 as .land_cb()
    participant P178 as .land_callback()
    participant P179 as .__init__()
    participant P180 as OPEN
    participant P181 as write()
    participant P182 as aligned_patch()
    participant P183 as write_csv()
    participant P184 as grab()
    participant P185 as main()
    participant P186 as main()
    participant P187 as .__getitem__()
    participant P188 as read_pose_world_frame()
    participant P189 as read_imu_txt()
    participant P190 as convert_pose_table()
    participant P191 as main()
    participant P192 as main()
    participant P193 as .__getitem__()
    participant P194 as detect_bumper()
    participant P195 as ._paper_batch()
    participant P196 as test_hercules_import_feeds_pipeline_build()
    participant P197 as convert_imu_table()
    participant P198 as load_rgb()
    participant P199 as get_image()
    participant P200 as test_fixture_domain_rejected_for_real_config()
    participant P201 as write_provenance_files()
    participant P202 as patch_features()
    participant P203 as dark_blob_fraction()
    participant P204 as test_missing_husky_imu_raises()
    participant P205 as test_missing_drone_images_raises()
    participant P206 as test_gravity_sign_warning_flagged()
    participant P207 as sha256()
    participant P208 as make_fixture()
    participant P209 as cmd_sweep()
    participant P210 as build_layers()
    participant P211 as evaluate()
    participant P212 as make_hercules_fixture()
    participant P213 as cmd_reproduce()
    participant P214 as audit_bag()
    participant P215 as evaluate()
    participant P216 as cmd_plans()
    participant P217 as drive_key()
    participant P218 as write_json()
    participant P219 as load_manifest()
    participant P220 as drive()
    participant P221 as ._init_paper()
    participant P222 as main()
    participant P223 as record_process()
    participant P224 as validate_gltf_files()
    participant P225 as sha256_file()
    participant P226 as photo()
    participant P227 as digest()
    participant P228 as main()
    participant P229 as _read_space_table()
    participant P230 as write_pipeline_config()
    participant P231 as main()
    participant P232 as main()
    participant P233 as main()
    participant P234 as load_known_area()
    participant P235 as load_sessions()
    participant P236 as main()
    participant P237 as main()
    participant P238 as main()
    participant P239 as patch_m_per_px()
    participant P240 as cmd_table()
    participant P241 as post_drive_plans()
    participant P242 as main()
    participant P243 as new_dir()
    participant P244 as load_track()
    participant P245 as find_table()
    participant P246 as load_config()
    participant P247 as read_active_settings()
    participant P248 as staged_tables()
    participant P249 as main()
    participant P250 as print_report()
    participant P251 as load_frames()
    participant P252 as spawn_offsets()
    participant P253 as reference_en()
    participant P254 as final_pose_en()
    participant P255 as .__init__()
    participant P256 as fig_registration()
    participant P257 as fig_scatter()
    participant P258 as scan_downloads_for_pack()
    participant P259 as read_meta_domain()
    participant P260 as cmd_srt()
    participant P261 as main()
    participant P262 as sha()
    participant P263 as .setUp()
    participant P264 as main()
    participant P265 as main()
    participant P266 as prior_throttle()
    participant P267 as truth_medians()
    participant P268 as fig_labels()
    participant P269 as fig_forest()
    participant P270 as load_manifest()
    participant P271 as .__init__()
    participant P272 as font()
    participant P273 as .__init__()
    participant P274 as .__init__()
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
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P180: calls
    P180-->>- P1: return
    P1->>+ P181: calls
    P181-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P182: calls
    P182-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P183: calls
    P183-->>- P1: return
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P184: calls
    P184-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P185: calls
    P185-->>- P1: return
    P1->>+ P186: calls
    P186-->>- P1: return
    P1->>+ P60: calls
    P60-->>- P1: return
    P1->>+ P187: calls
    P187-->>- P1: return
    P1->>+ P188: calls
    P188-->>- P1: return
    P1->>+ P189: calls
    P189-->>- P1: return
    P1->>+ P190: calls
    P190-->>- P1: return
    P1->>+ P80: calls
    P80-->>- P1: return
    P1->>+ P191: calls
    P191-->>- P1: return
    P1->>+ P192: calls
    P192-->>- P1: return
    P1->>+ P193: calls
    P193-->>- P1: return
    P1->>+ P133: calls
    P133-->>- P1: return
    P1->>+ P194: calls
    P194-->>- P1: return
    P1->>+ P195: calls
    P195-->>- P1: return
    P1->>+ P196: calls
    P196-->>- P1: return
    P1->>+ P197: calls
    P197-->>- P1: return
    P1->>+ P159: calls
    P159-->>- P1: return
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
    P0->>+ P207: calls
    P207-->>- P0: return
    P0->>+ P3: calls
    P3-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P210: calls
    P210-->>- P0: return
    P0->>+ P211: calls
    P211-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P212: calls
    P212-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P213: calls
    P213-->>- P0: return
    P0->>+ P214: calls
    P214-->>- P0: return
    P0->>+ P215: calls
    P215-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P216: calls
    P216-->>- P0: return
    P0->>+ P34: calls
    P34-->>- P0: return
    P0->>+ P37: calls
    P37-->>- P0: return
    P0->>+ P217: calls
    P217-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P41: calls
    P41-->>- P0: return
    P0->>+ P218: calls
    P218-->>- P0: return
    P0->>+ P219: calls
    P219-->>- P0: return
    P0->>+ P43: calls
    P43-->>- P0: return
    P0->>+ P44: calls
    P44-->>- P0: return
    P0->>+ P220: calls
    P220-->>- P0: return
    P0->>+ P46: calls
    P46-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P183: calls
    P183-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P56: calls
    P56-->>- P0: return
    P0->>+ P221: calls
    P221-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P185: calls
    P185-->>- P0: return
    P0->>+ P222: calls
    P222-->>- P0: return
    P0->>+ P223: calls
    P223-->>- P0: return
    P0->>+ P224: calls
    P224-->>- P0: return
    P0->>+ P225: calls
    P225-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P226: calls
    P226-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P227: calls
    P227-->>- P0: return
    P0->>+ P228: calls
    P228-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P229: calls
    P229-->>- P0: return
    P0->>+ P230: calls
    P230-->>- P0: return
    P0->>+ P231: calls
    P231-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P232: calls
    P232-->>- P0: return
    P0->>+ P233: calls
    P233-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P234: calls
    P234-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P95: calls
    P95-->>- P0: return
    P0->>+ P98: calls
    P98-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P236: calls
    P236-->>- P0: return
    P0->>+ P105: calls
    P105-->>- P0: return
    P0->>+ P106: calls
    P106-->>- P0: return
    P0->>+ P237: calls
    P237-->>- P0: return
    P0->>+ P107: calls
    P107-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P238: calls
    P238-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P239: calls
    P239-->>- P0: return
    P0->>+ P240: calls
    P240-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P241: calls
    P241-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P242: calls
    P242-->>- P0: return
    P0->>+ P243: calls
    P243-->>- P0: return
    P0->>+ P244: calls
    P244-->>- P0: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
    P0->>+ P120: calls
    P120-->>- P0: return
    P0->>+ P247: calls
    P247-->>- P0: return
    P0->>+ P131: calls
    P131-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P248: calls
    P248-->>- P0: return
    P0->>+ P249: calls
    P249-->>- P0: return
    P0->>+ P250: calls
    P250-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P251: calls
    P251-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P252: calls
    P252-->>- P0: return
    P0->>+ P253: calls
    P253-->>- P0: return
    P0->>+ P254: calls
    P254-->>- P0: return
    P0->>+ P255: calls
    P255-->>- P0: return
    P0->>+ P256: calls
    P256-->>- P0: return
    P0->>+ P257: calls
    P257-->>- P0: return
    P0->>+ P258: calls
    P258-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P262: calls
    P262-->>- P0: return
    P0->>+ P159: calls
    P159-->>- P0: return
    P0->>+ P160: calls
    P160-->>- P0: return
    P0->>+ P263: calls
    P263-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P267: calls
    P267-->>- P0: return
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
    P0->>+ P273: calls
    P273-->>- P0: return
    P0->>+ P201: calls
    P201-->>- P0: return
    P0->>+ P274: calls
    P274-->>- P0: return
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
