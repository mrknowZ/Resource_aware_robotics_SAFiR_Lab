# build()

> God node · 32 connections · [/home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/pipeline.py#L123)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as build()
    participant P1 as str
    participant P2 as run()
    participant P3 as ValueError
    participant P4 as save()
    participant P5 as sha256()
    participant P6 as grid()
    participant P7 as .run_cli()
    participant P8 as main()
    participant P9 as main()
    participant P10 as aligned_patch()
    participant P11 as Predictor
    participant P12 as main()
    participant P13 as main()
    participant P14 as _run_cli()
    participant P15 as dijkstra()
    participant P16 as path_profile()
    participant P17 as sh()
    participant P18 as load_frames()
    participant P19 as surface_map()
    participant P20 as wait_for_gpu()
    participant P21 as run_checked()
    participant P22 as cmd_run()
    participant P23 as fuse_footprints()
    participant P24 as .cell_of()
    participant P25 as path_label_fractions()
    participant P26 as test_views_field_and_dino_path_with_stub()
    participant P27 as first_git_date()
    participant P28 as git_tracked_counts()
    participant P29 as unreal_processes()
    participant P30 as straight_path()
    participant P31 as .xy_of()
    participant P32 as test_paper_table1_paired_comparison()
    participant P33 as main()
    participant P34 as port_owners()
    participant P35 as main()
    participant P36 as main()
    participant P37 as patch_inside()
    participant P38 as git_commit()
    participant P39 as _get_git_commit()
    participant P40 as ground_footprint()
    participant P41 as rec_status_loop()
    participant P42 as truth_medians()
    participant P43 as main()
    participant P44 as convert()
    participant P45 as load_dino_costmap()
    participant P46 as main()
    participant P47 as build_images_manifest()
    participant P48 as main()
    participant P49 as main()
    participant P50 as main()
    participant P51 as train()
    participant P52 as load_backbone()
    participant P53 as train()
    participant P54 as analyze_capture()
    participant P55 as main()
    participant P56 as export_evaluation_artifacts()
    participant P57 as .sample()
    participant P58 as ._poll_entry()
    participant P59 as .run()
    participant P60 as main()
    participant P61 as main()
    participant P62 as stage()
    participant P63 as load_nadir_camera_intrinsics()
    participant P64 as .connect()
    participant P65 as inspect_bag()
    participant P66 as dino_extractor()
    participant P67 as main()
    participant P68 as main()
    participant P69 as main()
    participant P70 as main()
    participant P71 as main()
    participant P72 as main()
    participant P73 as analyze()
    participant P74 as load_samples()
    participant P75 as make_kfold()
    participant P76 as make_table()
    participant P77 as main()
    participant P78 as .add()
    participant P79 as make_explicit_folds()
    participant P80 as .__init__()
    participant P81 as step_labels()
    participant P82 as main()
    participant P83 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P84 as ._check_velocity()
    participant P85 as import_skeletal_source()
    participant P86 as collect_report()
    participant P87 as write_report()
    participant P88 as main()
    participant P89 as analyse()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as check_run()
    participant P94 as main()
    participant P95 as test_export_evaluation_artifacts_generates_all_files()
    participant P96 as build_backbone_metadata()
    participant P97 as ._consume_response()
    participant P98 as finish()
    participant P99 as main()
    participant P100 as md_cell()
    participant P101 as source_hashes()
    participant P102 as main()
    participant P103 as wheel_energy_build_info()
    participant P104 as export_control_log()
    participant P105 as main()
    participant P106 as main()
    participant P107 as .lidar_ground_estimate()
    participant P108 as step_models()
    participant P109 as test_argv_preserves_spaces_without_shell_eval()
    participant P110 as test_blocked_preflight_cannot_start_recorder()
    participant P111 as test_scripted_import_does_not_certify_unknown_clock()
    participant P112 as test_e2e_cli_live_evaluation_execution()
    participant P113 as test_e2e_cli_zero_variance_rejected()
    participant P114 as .test_zero_variance_input_exit_code_2()
    participant P115 as .test_non_finite_input_exit_code_1()
    participant P116 as .test_start_inside_obstacle_exit_code_3()
    participant P117 as .test_unreachable_goal_exit_code_3()
    participant P118 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P119 as test_visualize_invalid_costmap_raises()
    participant P120 as build_front_images()
    participant P121 as finish()
    participant P122 as main()
    participant P123 as main()
    participant P124 as main()
    participant P125 as main()
    participant P126 as crash_report()
    participant P127 as main()
    participant P128 as check()
    participant P129 as state_worker()
    participant P130 as .do_GET()
    participant P131 as wheel_energy_line()
    participant P132 as measured_pitch()
    participant P133 as cmd_report()
    participant P134 as main()
    participant P135 as main()
    participant P136 as step_dataset()
    participant P137 as recorder_command()
    participant P138 as source_provenance()
    participant P139 as test_end_to_end_resnet18_on_fixture()
    participant P140 as test_e2e_cli_quarantine_path_rejected()
    participant P141 as test_visualize_start_equals_goal()
    participant P142 as test_load_dino_costmap_from_live_tokens()
    participant P143 as test_load_dino_costmap_from_directory()
    participant P144 as test_load_dino_costmap_with_fixture_weights()
    participant P145 as test_fixture_without_allow_fixture_rejected()
    participant P146 as test_quarantine_data_strictly_rejected()
    participant P147 as main()
    participant P148 as run()
    participant P149 as fmt_num()
    participant P150 as session_gate_summary()
    participant P151 as main()
    participant P152 as main()
    participant P153 as main()
    participant P154 as main()
    participant P155 as get_pose_and_state()
    participant P156 as camera_info()
    participant P157 as main()
    participant P158 as main()
    participant P159 as .do_GET()
    participant P160 as step_bootstrap()
    participant P161 as main()
    participant P162 as test_recorder_gracefully_stops_only_its_child()
    participant P163 as test_fixture_refused_without_flag()
    participant P164 as tick()
    participant P165 as run_all_adversarial_tests()
    participant P166 as main()
    participant P167 as find_drone_image_dir()
    participant P168 as .takeoff_callback()
    participant P169 as generate_launch_description()
    participant P170 as main()
    participant P171 as main()
    participant P172 as .takeoff_cb()
    participant P173 as .land_cb()
    participant P174 as .land_callback()
    participant P175 as .__init__()
    participant P176 as compute_mp_sim()
    participant P177 as validate_splits()
    participant P178 as test_fixture_training_evaluation_and_integrity()
    participant P179 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P180 as test_fixture_training_evaluation_and_integrity()
    participant P181 as gaussian_smooth_1d()
    participant P182 as window_labels()
    participant P183 as read_csv()
    participant P184 as interpolate_pose()
    participant P185 as test_view_ranking_projects_xy_not_yx()
    participant P186 as finite_array()
    participant P187 as test_hercules_import_feeds_pipeline_build()
    participant P188 as test_mp_sim_constant_control_gives_known_value()
    participant P189 as test_mp_sim_absent_where_log_does_not_cover_window()
    participant P190 as test_multi_view_lists_every_valid_view()
    participant P191 as fixture_dataset()
    participant P192 as fixture_dataset()
    participant P193 as test_fixture_end_to_end_reproducible()
    participant P194 as test_unverified_calibration_rejected()
    participant P195 as test_stationary_data_cannot_generate_dataset()
    participant P196 as test_clock_offset_and_stale_images_are_rejected()
    participant P197 as test_gap_during_travel_window_rejected()
    participant P198 as test_mp_sim_absent_without_control_log()
    participant P199 as test_min_label_window()
    participant P200 as main()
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
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P53: calls
    P53-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P58: calls
    P58-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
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
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P74: calls
    P74-->>- P1: return
    P1->>+ P75: calls
    P75-->>- P1: return
    P1->>+ P76: calls
    P76-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P77: calls
    P77-->>- P1: return
    P1->>+ P78: calls
    P78-->>- P1: return
    P1->>+ P79: calls
    P79-->>- P1: return
    P1->>+ P80: calls
    P80-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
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
    P1->>+ P87: calls
    P87-->>- P1: return
    P1->>+ P88: calls
    P88-->>- P1: return
    P1->>+ P22: calls
    P22-->>- P1: return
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
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P26: calls
    P26-->>- P1: return
    P1->>+ P94: calls
    P94-->>- P1: return
    P1->>+ P95: calls
    P95-->>- P1: return
    P1->>+ P96: calls
    P96-->>- P1: return
    P1->>+ P25: calls
    P25-->>- P1: return
    P1->>+ P97: calls
    P97-->>- P1: return
    P1->>+ P98: calls
    P98-->>- P1: return
    P1->>+ P99: calls
    P99-->>- P1: return
    P1->>+ P100: calls
    P100-->>- P1: return
    P1->>+ P27: calls
    P27-->>- P1: return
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
    P1->>+ P32: calls
    P32-->>- P1: return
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
    P1->>+ P33: calls
    P33-->>- P1: return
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
    P1->>+ P35: calls
    P35-->>- P1: return
    P1->>+ P134: calls
    P134-->>- P1: return
    P1->>+ P36: calls
    P36-->>- P1: return
    P1->>+ P135: calls
    P135-->>- P1: return
    P1->>+ P38: calls
    P38-->>- P1: return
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
    P0->>+ P3: calls
    P3-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P176: calls
    P176-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P178: calls
    P178-->>- P0: return
    P0->>+ P179: calls
    P179-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P181: calls
    P181-->>- P0: return
    P0->>+ P182: calls
    P182-->>- P0: return
    P0->>+ P183: calls
    P183-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P185: calls
    P185-->>- P0: return
    P0->>+ P186: calls
    P186-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P187: calls
    P187-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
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
