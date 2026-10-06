# save()

> God node · 44 connections · [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as build()
    participant P2 as str
    participant P3 as convert()
    participant P4 as load_dino_costmap()
    participant P5 as analyze_capture()
    participant P6 as run()
    participant P7 as main()
    participant P8 as main()
    participant P9 as build_images_manifest()
    participant P10 as main()
    participant P11 as main()
    participant P12 as cmd_track()
    participant P13 as cmd_patches()
    participant P14 as .run_cli()
    participant P15 as train()
    participant P16 as load_backbone()
    participant P17 as train()
    participant P18 as main()
    participant P19 as main()
    participant P20 as export_evaluation_artifacts()
    participant P21 as cmd_sync()
    participant P22 as cmd_speed()
    participant P23 as main()
    participant P24 as .sample()
    participant P25 as ._poll_entry()
    participant P26 as main()
    participant P27 as .run()
    participant P28 as make_fixture()
    participant P29 as main()
    participant P30 as stage()
    participant P31 as read_table()
    participant P32 as load_nadir_camera_intrinsics()
    participant P33 as main()
    participant P34 as .connect()
    participant P35 as inspect_bag()
    participant P36 as main()
    participant P37 as dino_extractor()
    participant P38 as main()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as main()
    participant P43 as analyze()
    participant P44 as load_samples()
    participant P45 as make_kfold()
    participant P46 as make_table()
    participant P47 as main()
    participant P48 as _run_cli()
    participant P49 as main()
    participant P50 as .add()
    participant P51 as make_explicit_folds()
    participant P52 as .__init__()
    participant P53 as sh()
    participant P54 as step_labels()
    participant P55 as main()
    participant P56 as still_detections()
    participant P57 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P58 as ._check_velocity()
    participant P59 as import_skeletal_source()
    participant P60 as collect_report()
    participant P61 as write_report()
    participant P62 as build_map()
    participant P63 as main()
    participant P64 as cmd_run()
    participant P65 as analyse()
    participant P66 as main()
    participant P67 as main()
    participant P68 as export_control_log()
    participant P69 as main()
    participant P70 as main()
    participant P71 as check_run()
    participant P72 as load_frames()
    participant P73 as iter_video()
    participant P74 as test_argv_preserves_spaces_without_shell_eval()
    participant P75 as test_views_field_and_dino_path_with_stub()
    participant P76 as main()
    participant P77 as test_export_evaluation_artifacts_generates_all_files()
    participant P78 as build_backbone_metadata()
    participant P79 as path_label_fractions()
    participant P80 as ._consume_response()
    participant P81 as finish()
    participant P82 as main()
    participant P83 as md_cell()
    participant P84 as first_git_date()
    participant P85 as main()
    participant P86 as source_hashes()
    participant P87 as main()
    participant P88 as wheel_energy_build_info()
    participant P89 as wheel_energy_line()
    participant P90 as main()
    participant P91 as main()
    participant P92 as .lidar_ground_estimate()
    participant P93 as step_models()
    participant P94 as test_blocked_preflight_cannot_start_recorder()
    participant P95 as make_fixture_capture()
    participant P96 as test_paper_table1_paired_comparison()
    participant P97 as test_scripted_import_does_not_certify_unknown_clock()
    participant P98 as test_e2e_cli_live_evaluation_execution()
    participant P99 as test_e2e_cli_zero_variance_rejected()
    participant P100 as .test_zero_variance_input_exit_code_2()
    participant P101 as .test_non_finite_input_exit_code_1()
    participant P102 as .test_start_inside_obstacle_exit_code_3()
    participant P103 as .test_unreachable_goal_exit_code_3()
    participant P104 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P105 as test_visualize_invalid_costmap_raises()
    participant P106 as build_front_images()
    participant P107 as finish()
    participant P108 as main()
    participant P109 as main()
    participant P110 as main()
    participant P111 as main()
    participant P112 as crash_report()
    participant P113 as main()
    participant P114 as load_scans()
    participant P115 as check()
    participant P116 as state_worker()
    participant P117 as .do_GET()
    participant P118 as measured_pitch()
    participant P119 as cmd_report()
    participant P120 as main()
    participant P121 as main()
    participant P122 as main()
    participant P123 as main()
    participant P124 as git_commit()
    participant P125 as step_dataset()
    participant P126 as read_manifests()
    participant P127 as recorder_command()
    participant P128 as source_provenance()
    participant P129 as test_end_to_end_resnet18_on_fixture()
    participant P130 as test_e2e_cli_quarantine_path_rejected()
    participant P131 as test_visualize_start_equals_goal()
    participant P132 as test_load_dino_costmap_from_live_tokens()
    participant P133 as test_load_dino_costmap_from_directory()
    participant P134 as test_load_dino_costmap_with_fixture_weights()
    participant P135 as test_fixture_without_allow_fixture_rejected()
    participant P136 as test_quarantine_data_strictly_rejected()
    participant P137 as main()
    participant P138 as run()
    participant P139 as fmt_num()
    participant P140 as session_gate_summary()
    participant P141 as main()
    participant P142 as main()
    participant P143 as main()
    participant P144 as main()
    participant P145 as get_pose_and_state()
    participant P146 as camera_info()
    participant P147 as main()
    participant P148 as .do_GET()
    participant P149 as step_bootstrap()
    participant P150 as main()
    participant P151 as test_recorder_gracefully_stops_only_its_child()
    participant P152 as test_fixture_refused_without_flag()
    participant P153 as tick()
    participant P154 as run_all_adversarial_tests()
    participant P155 as main()
    participant P156 as find_drone_image_dir()
    participant P157 as .takeoff_callback()
    participant P158 as generate_launch_description()
    participant P159 as main()
    participant P160 as main()
    participant P161 as .takeoff_cb()
    participant P162 as .land_cb()
    participant P163 as .land_callback()
    participant P164 as .__init__()
    participant P165 as ValueError
    participant P166 as sha256()
    participant P167 as aligned_patch()
    participant P168 as compute_mp_sim()
    participant P169 as validate_splits()
    participant P170 as test_fixture_training_evaluation_and_integrity()
    participant P171 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P172 as test_fixture_training_evaluation_and_integrity()
    participant P173 as gaussian_smooth_1d()
    participant P174 as window_labels()
    participant P175 as read_csv()
    participant P176 as interpolate_pose()
    participant P177 as test_view_ranking_projects_xy_not_yx()
    participant P178 as finite_array()
    participant P179 as test_hercules_import_feeds_pipeline_build()
    participant P180 as test_mp_sim_constant_control_gives_known_value()
    participant P181 as test_mp_sim_absent_where_log_does_not_cover_window()
    participant P182 as test_multi_view_lists_every_valid_view()
    participant P183 as fixture_dataset()
    participant P184 as fixture_dataset()
    participant P185 as test_fixture_end_to_end_reproducible()
    participant P186 as test_unverified_calibration_rejected()
    participant P187 as test_stationary_data_cannot_generate_dataset()
    participant P188 as test_clock_offset_and_stale_images_are_rejected()
    participant P189 as test_gap_during_travel_window_rejected()
    participant P190 as test_mp_sim_absent_without_control_log()
    participant P191 as test_min_label_window()
    participant P192 as main()
    participant P193 as close()
    participant P194 as make_fixture()
    participant P195 as make_hercules_fixture()
    participant P196 as measure()
    participant P197 as annotate()
    participant P198 as main()
    participant P199 as photo()
    participant P200 as main()
    participant P201 as main()
    participant P202 as main()
    participant P203 as main()
    participant P204 as test_manifest_tilt_option_with_level_poses_equals_default()
    participant P205 as test_husky_track_ground_uses_track_height()
    participant P206 as .test_non_square_token_counts_raise_runtime_error()
    participant P207 as .test_fixture_without_allow_fixture_prohibited()
    participant P208 as test_zero_variance_costmap_rejection()
    participant P209 as test_invalid_shape_tokens_rejected()
    participant P210 as test_nan_tokens_rejected()
    participant P211 as test_camera_mount_translation_changes_projection()
    participant P212 as fig_scatter()
    participant P213 as main()
    participant P214 as main()
    participant P215 as fig_labels()
    participant P216 as fig_registration()
    participant P217 as fig_forest()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P165: calls
    P165-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P97: calls
    P97-->>- P1: return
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
    P0->>+ P193: calls
    P193-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P194: calls
    P194-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P195: calls
    P195-->>- P0: return
    P0->>+ P196: calls
    P196-->>- P0: return
    P0->>+ P197: calls
    P197-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P198: calls
    P198-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P200: calls
    P200-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P201: calls
    P201-->>- P0: return
    P0->>+ P202: calls
    P202-->>- P0: return
    P0->>+ P203: calls
    P203-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P102: calls
    P102-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P204: calls
    P204-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P206: calls
    P206-->>- P0: return
    P0->>+ P207: calls
    P207-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P210: calls
    P210-->>- P0: return
    P0->>+ P211: calls
    P211-->>- P0: return
    P0->>+ P212: calls
    P212-->>- P0: return
    P0->>+ P213: calls
    P213-->>- P0: return
    P0->>+ P214: calls
    P214-->>- P0: return
    P0->>+ P215: calls
    P215-->>- P0: return
    P0->>+ P216: calls
    P216-->>- P0: return
    P0->>+ P217: calls
    P217-->>- P0: return
```

## Connections by Relation

### calls
- [[build()]] `INFERRED`
- [[close()]] `INFERRED`
- [[run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[main()]] `INFERRED`
- [[cmd_patches()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[measure()]] `INFERRED`
- [[annotate()]] `INFERRED`
- [[test_evaluate_rejects_backbone_stub_mismatch()]] `INFERRED`
- [[main()]] `INFERRED`
- [[photo()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_views_field_and_dino_path_with_stub()]] `INFERRED`
- [[test_view_ranking_projects_xy_not_yx()]] `INFERRED`

### contains
- [[pc_figures.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
