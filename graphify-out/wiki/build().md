# build()

> God node · 32 connections · [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as build()
    participant P1 as str
    participant P2 as convert()
    participant P3 as write()
    participant P4 as build_images_manifest()
    participant P5 as main()
    participant P6 as aligned_patch()
    participant P7 as load_nadir_camera_intrinsics()
    participant P8 as main()
    participant P9 as write_csv()
    participant P10 as .add()
    participant P11 as main()
    participant P12 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P13 as read_pose_world_frame()
    participant P14 as read_imu_txt()
    participant P15 as convert_pose_table()
    participant P16 as load_frames()
    participant P17 as main()
    participant P18 as .__getitem__()
    participant P19 as main()
    participant P20 as main()
    participant P21 as main()
    participant P22 as ._paper_batch()
    participant P23 as .__getitem__()
    participant P24 as test_hercules_import_feeds_pipeline_build()
    participant P25 as convert_imu_table()
    participant P26 as main()
    participant P27 as detect_bumper()
    participant P28 as grab()
    participant P29 as test_fixture_domain_rejected_for_real_config()
    participant P30 as find_drone_image_dir()
    participant P31 as load_rgb()
    participant P32 as dark_blob_fraction()
    participant P33 as get_image()
    participant P34 as test_missing_husky_imu_raises()
    participant P35 as test_missing_drone_images_raises()
    participant P36 as test_gravity_sign_warning_flagged()
    participant P37 as write_provenance_files()
    participant P38 as patch_features()
    participant P39 as load_dino_costmap()
    participant P40 as analyze_capture()
    participant P41 as run()
    participant P42 as main()
    participant P43 as main()
    participant P44 as main()
    participant P45 as main()
    participant P46 as cmd_track()
    participant P47 as cmd_patches()
    participant P48 as .run_cli()
    participant P49 as train()
    participant P50 as load_backbone()
    participant P51 as train()
    participant P52 as main()
    participant P53 as export_evaluation_artifacts()
    participant P54 as cmd_sync()
    participant P55 as cmd_speed()
    participant P56 as main()
    participant P57 as .sample()
    participant P58 as ._poll_entry()
    participant P59 as main()
    participant P60 as .run()
    participant P61 as make_fixture()
    participant P62 as main()
    participant P63 as stage()
    participant P64 as read_table()
    participant P65 as main()
    participant P66 as .connect()
    participant P67 as inspect_bag()
    participant P68 as main()
    participant P69 as dino_extractor()
    participant P70 as main()
    participant P71 as main()
    participant P72 as main()
    participant P73 as cmd_run()
    participant P74 as main()
    participant P75 as analyze()
    participant P76 as load_samples()
    participant P77 as make_kfold()
    participant P78 as make_table()
    participant P79 as main()
    participant P80 as _run_cli()
    participant P81 as main()
    participant P82 as make_explicit_folds()
    participant P83 as .__init__()
    participant P84 as sh()
    participant P85 as step_labels()
    participant P86 as main()
    participant P87 as still_detections()
    participant P88 as ._check_velocity()
    participant P89 as import_skeletal_source()
    participant P90 as collect_report()
    participant P91 as write_report()
    participant P92 as build_map()
    participant P93 as main()
    participant P94 as cmd_run()
    participant P95 as analyse()
    participant P96 as main()
    participant P97 as main()
    participant P98 as export_control_log()
    participant P99 as main()
    participant P100 as main()
    participant P101 as check_run()
    participant P102 as iter_video()
    participant P103 as test_argv_preserves_spaces_without_shell_eval()
    participant P104 as test_views_field_and_dino_path_with_stub()
    participant P105 as main()
    participant P106 as test_export_evaluation_artifacts_generates_all_files()
    participant P107 as build_backbone_metadata()
    participant P108 as path_label_fractions()
    participant P109 as ._consume_response()
    participant P110 as finish()
    participant P111 as main()
    participant P112 as md_cell()
    participant P113 as first_git_date()
    participant P114 as main()
    participant P115 as source_hashes()
    participant P116 as wheel_energy_build_info()
    participant P117 as wheel_energy_line()
    participant P118 as main()
    participant P119 as main()
    participant P120 as .lidar_ground_estimate()
    participant P121 as step_models()
    participant P122 as test_blocked_preflight_cannot_start_recorder()
    participant P123 as make_fixture_capture()
    participant P124 as test_paper_table1_paired_comparison()
    participant P125 as test_scripted_import_does_not_certify_unknown_clock()
    participant P126 as test_e2e_cli_live_evaluation_execution()
    participant P127 as test_e2e_cli_zero_variance_rejected()
    participant P128 as .test_zero_variance_input_exit_code_2()
    participant P129 as .test_non_finite_input_exit_code_1()
    participant P130 as .test_start_inside_obstacle_exit_code_3()
    participant P131 as .test_unreachable_goal_exit_code_3()
    participant P132 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P133 as test_visualize_invalid_costmap_raises()
    participant P134 as build_front_images()
    participant P135 as finish()
    participant P136 as main()
    participant P137 as main()
    participant P138 as main()
    participant P139 as main()
    participant P140 as crash_report()
    participant P141 as main()
    participant P142 as load_scans()
    participant P143 as check()
    participant P144 as state_worker()
    participant P145 as .do_GET()
    participant P146 as measured_pitch()
    participant P147 as cmd_report()
    participant P148 as main()
    participant P149 as cmd_refs()
    participant P150 as main()
    participant P151 as main()
    participant P152 as main()
    participant P153 as git_commit()
    participant P154 as step_dataset()
    participant P155 as read_manifests()
    participant P156 as recorder_command()
    participant P157 as source_provenance()
    participant P158 as test_end_to_end_resnet18_on_fixture()
    participant P159 as test_e2e_cli_quarantine_path_rejected()
    participant P160 as test_visualize_start_equals_goal()
    participant P161 as test_load_dino_costmap_from_live_tokens()
    participant P162 as test_load_dino_costmap_from_directory()
    participant P163 as test_load_dino_costmap_with_fixture_weights()
    participant P164 as test_fixture_without_allow_fixture_rejected()
    participant P165 as test_quarantine_data_strictly_rejected()
    participant P166 as run()
    participant P167 as fmt_num()
    participant P168 as session_gate_summary()
    participant P169 as main()
    participant P170 as main()
    participant P171 as main()
    participant P172 as main()
    participant P173 as get_pose_and_state()
    participant P174 as camera_info()
    participant P175 as main()
    participant P176 as .do_GET()
    participant P177 as step_bootstrap()
    participant P178 as main()
    participant P179 as test_recorder_gracefully_stops_only_its_child()
    participant P180 as test_fixture_refused_without_flag()
    participant P181 as tick()
    participant P182 as run_all_adversarial_tests()
    participant P183 as main()
    participant P184 as .takeoff_callback()
    participant P185 as generate_launch_description()
    participant P186 as main()
    participant P187 as main()
    participant P188 as .takeoff_cb()
    participant P189 as .land_cb()
    participant P190 as .land_callback()
    participant P191 as .__init__()
    participant P192 as ValueError
    participant P193 as save()
    participant P194 as sha256()
    participant P195 as compute_mp_sim()
    participant P196 as validate_splits()
    participant P197 as test_fixture_training_evaluation_and_integrity()
    participant P198 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P199 as test_fixture_training_evaluation_and_integrity()
    participant P200 as gaussian_smooth_1d()
    participant P201 as window_labels()
    participant P202 as read_csv()
    participant P203 as interpolate_pose()
    participant P204 as test_view_ranking_projects_xy_not_yx()
    participant P205 as finite_array()
    participant P206 as test_mp_sim_constant_control_gives_known_value()
    participant P207 as test_mp_sim_absent_where_log_does_not_cover_window()
    participant P208 as test_multi_view_lists_every_valid_view()
    participant P209 as fixture_dataset()
    participant P210 as fixture_dataset()
    participant P211 as test_fixture_end_to_end_reproducible()
    participant P212 as test_unverified_calibration_rejected()
    participant P213 as test_stationary_data_cannot_generate_dataset()
    participant P214 as test_clock_offset_and_stale_images_are_rejected()
    participant P215 as test_gap_during_travel_window_rejected()
    participant P216 as test_mp_sim_absent_without_control_log()
    participant P217 as test_min_label_window()
    participant P218 as main()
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
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P40: calls
    P40-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P42: calls
    P42-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P4: calls
    P4-->>- P1: return
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P46: calls
    P46-->>- P1: return
    P1->>+ P47: calls
    P47-->>- P1: return
    P1->>+ P48: calls
    P48-->>- P1: return
    P1->>+ P49: calls
    P49-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
    P1->>+ P53: calls
    P53-->>- P1: return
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
    P1->>+ P7: calls
    P7-->>- P1: return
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
    P1->>+ P8: calls
    P8-->>- P1: return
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
    P1->>+ P10: calls
    P10-->>- P1: return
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
    P1->>+ P87: calls
    P87-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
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
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P102: calls
    P102-->>- P1: return
    P1->>+ P103: calls
    P103-->>- P1: return
    P1->>+ P104: calls
    P104-->>- P1: return
    P1->>+ P105: calls
    P105-->>- P1: return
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
    P1->>+ P115: calls
    P115-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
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
    P1->>+ P132: calls
    P132-->>- P1: return
    P1->>+ P133: calls
    P133-->>- P1: return
    P1->>+ P134: calls
    P134-->>- P1: return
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
    P1->>+ P26: calls
    P26-->>- P1: return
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
    P1->>+ P30: calls
    P30-->>- P1: return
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
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P193: calls
    P193-->>- P0: return
    P0->>+ P194: calls
    P194-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P195: calls
    P195-->>- P0: return
    P0->>+ P196: calls
    P196-->>- P0: return
    P0->>+ P197: calls
    P197-->>- P0: return
    P0->>+ P198: calls
    P198-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
    P0->>+ P200: calls
    P200-->>- P0: return
    P0->>+ P201: calls
    P201-->>- P0: return
    P0->>+ P202: calls
    P202-->>- P0: return
    P0->>+ P203: calls
    P203-->>- P0: return
    P0->>+ P204: calls
    P204-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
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
    P0->>+ P218: calls
    P218-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[ValueError]] `INFERRED`
- [[save()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[aligned_patch()]] `EXTRACTED`
- [[compute_mp_sim()]] `INFERRED`
- [[validate_splits()]] `EXTRACTED`
- [[test_fixture_training_evaluation_and_integrity()]] `INFERRED`
- [[test_evaluate_rejects_backbone_stub_mismatch()]] `INFERRED`
- [[test_fixture_training_evaluation_and_integrity()]] `INFERRED`
- [[gaussian_smooth_1d()]] `INFERRED`
- [[window_labels()]] `EXTRACTED`
- [[read_csv()]] `EXTRACTED`
- [[interpolate_pose()]] `EXTRACTED`
- [[test_view_ranking_projects_xy_not_yx()]] `INFERRED`
- [[finite_array()]] `EXTRACTED`
- [[test_scripted_import_does_not_certify_unknown_clock()]] `INFERRED`
- [[test_hercules_import_feeds_pipeline_build()]] `INFERRED`
- [[test_mp_sim_constant_control_gives_known_value()]] `INFERRED`
- [[test_mp_sim_absent_where_log_does_not_cover_window()]] `INFERRED`

### contains
- [[pipeline.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
