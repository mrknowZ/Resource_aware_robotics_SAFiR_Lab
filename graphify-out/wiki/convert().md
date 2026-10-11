# convert()

> God node · 40 connections · [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L532)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as convert()
    participant P1 as str
    participant P2 as read_table()
    participant P3 as load()
    participant P4 as run()
    participant P5 as cmd_patches()
    participant P6 as main()
    participant P7 as cmd_sync()
    participant P8 as cmd_speed()
    participant P9 as main()
    participant P10 as main()
    participant P11 as main()
    participant P12 as main()
    participant P13 as main()
    participant P14 as main()
    participant P15 as main()
    participant P16 as main()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as main()
    participant P21 as main()
    participant P22 as init_front()
    participant P23 as main()
    participant P24 as main()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as load_track()
    participant P29 as audit()
    participant P30 as test_patches_match_ground_truth_texture()
    participant P31 as maybe_table()
    participant P32 as .__init__()
    participant P33 as .__init__()
    participant P34 as load_events()
    participant P35 as test_track_parallax_correction()
    participant P36 as test_speed_and_slip_recovered()
    participant P37 as build()
    participant P38 as load_dino_costmap()
    participant P39 as main()
    participant P40 as run()
    participant P41 as analyze_capture()
    participant P42 as main()
    participant P43 as build_images_manifest()
    participant P44 as main()
    participant P45 as train()
    participant P46 as train()
    participant P47 as main()
    participant P48 as main()
    participant P49 as main()
    participant P50 as export_evaluation_artifacts()
    participant P51 as load_backbone()
    participant P52 as cmd_track()
    participant P53 as .run_cli()
    participant P54 as cmd_run()
    participant P55 as make_fixture()
    participant P56 as main()
    participant P57 as main()
    participant P58 as main()
    participant P59 as .sample()
    participant P60 as .run()
    participant P61 as main()
    participant P62 as inspect_bag()
    participant P63 as ._poll_entry()
    participant P64 as load_nadir_camera_intrinsics()
    participant P65 as main()
    participant P66 as stage()
    participant P67 as main()
    participant P68 as main()
    participant P69 as cmd_reach_plans()
    participant P70 as main()
    participant P71 as .connect()
    participant P72 as main()
    participant P73 as build_datasets_index()
    participant P74 as main()
    participant P75 as load_samples()
    participant P76 as .add()
    participant P77 as dino_extractor()
    participant P78 as make_table()
    participant P79 as main()
    participant P80 as geometry_scores()
    participant P81 as main()
    participant P82 as main()
    participant P83 as analyze()
    participant P84 as make_kfold()
    participant P85 as cmd_score()
    participant P86 as cmd_run()
    participant P87 as main()
    participant P88 as load_frames()
    participant P89 as step_labels()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P94 as _run_cli()
    participant P95 as main()
    participant P96 as make_explicit_folds()
    participant P97 as build_map()
    participant P98 as main()
    participant P99 as main()
    participant P100 as export_control_log()
    participant P101 as .__init__()
    participant P102 as sh()
    participant P103 as main()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as still_detections()
    participant P108 as test_views_field_and_dino_path_with_stub()
    participant P109 as main()
    participant P110 as test_export_evaluation_artifacts_generates_all_files()
    participant P111 as ._check_velocity()
    participant P112 as import_skeletal_source()
    participant P113 as collect_report()
    participant P114 as md_cell()
    participant P115 as main()
    participant P116 as write_report()
    participant P117 as source_hashes()
    participant P118 as main()
    participant P119 as analyse()
    participant P120 as main()
    participant P121 as main()
    participant P122 as main()
    participant P123 as check_run()
    participant P124 as main()
    participant P125 as load_passes()
    participant P126 as oof()
    participant P127 as main()
    participant P128 as preds()
    participant P129 as main()
    participant P130 as main()
    participant P131 as iter_video()
    participant P132 as test_argv_preserves_spaces_without_shell_eval()
    participant P133 as test_scripted_import_does_not_certify_unknown_clock()
    participant P134 as test_e2e_cli_live_evaluation_execution()
    participant P135 as build_backbone_metadata()
    participant P136 as path_label_fractions()
    participant P137 as build_front_images()
    participant P138 as ._consume_response()
    participant P139 as finish()
    participant P140 as main()
    participant P141 as main()
    participant P142 as main()
    participant P143 as main()
    participant P144 as first_git_date()
    participant P145 as main()
    participant P146 as crash_report()
    participant P147 as load_scans()
    participant P148 as check()
    participant P149 as cmd_predict()
    participant P150 as wheel_energy_build_info()
    participant P151 as wheel_energy_line()
    participant P152 as measured_pitch()
    participant P153 as cmd_report()
    participant P154 as main()
    participant P155 as main()
    participant P156 as main()
    participant P157 as .lidar_ground_estimate()
    participant P158 as step_models()
    participant P159 as read_manifests()
    participant P160 as preds()
    participant P161 as load()
    participant P162 as cols()
    participant P163 as preds()
    participant P164 as shifts()
    participant P165 as init_drone()
    participant P166 as main()
    participant P167 as source_provenance()
    participant P168 as test_blocked_preflight_cannot_start_recorder()
    participant P169 as test_reach_plans_cut_only_non_completed_drives_and_are_marked_post_drive()
    participant P170 as make_fixture_capture()
    participant P171 as test_paper_table1_paired_comparison()
    participant P172 as test_e2e_cli_zero_variance_rejected()
    participant P173 as .test_zero_variance_input_exit_code_2()
    participant P174 as .test_non_finite_input_exit_code_1()
    participant P175 as .test_start_inside_obstacle_exit_code_3()
    participant P176 as .test_unreachable_goal_exit_code_3()
    participant P177 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P178 as test_visualize_start_equals_goal()
    participant P179 as test_visualize_invalid_costmap_raises()
    participant P180 as main()
    participant P181 as finish()
    participant P182 as main()
    participant P183 as main()
    participant P184 as main()
    participant P185 as main()
    participant P186 as state_worker()
    participant P187 as .do_GET()
    participant P188 as camera_info()
    participant P189 as cmd_refs()
    participant P190 as main()
    participant P191 as main()
    participant P192 as git_commit()
    participant P193 as step_dataset()
    participant P194 as main()
    participant P195 as main()
    participant P196 as read_table()
    participant P197 as recorder_command()
    participant P198 as test_end_to_end_resnet18_on_fixture()
    participant P199 as test_score_requires_capture_gates_and_observed_event()
    participant P200 as test_e2e_cli_quarantine_path_rejected()
    participant P201 as test_load_dino_costmap_from_live_tokens()
    participant P202 as test_load_dino_costmap_from_directory()
    participant P203 as test_load_dino_costmap_with_fixture_weights()
    participant P204 as test_fixture_without_allow_fixture_rejected()
    participant P205 as test_quarantine_data_strictly_rejected()
    participant P206 as main()
    participant P207 as find_drone_image_dir()
    participant P208 as generate_launch_description()
    participant P209 as run()
    participant P210 as fmt_num()
    participant P211 as session_gate_summary()
    participant P212 as main()
    participant P213 as main()
    participant P214 as get_pose_and_state()
    participant P215 as main()
    participant P216 as .do_GET()
    participant P217 as step_bootstrap()
    participant P218 as rows()
    participant P219 as .img()
    participant P220 as do_front()
    participant P221 as main()
    participant P222 as test_recorder_gracefully_stops_only_its_child()
    participant P223 as test_fixture_refused_without_flag()
    participant P224 as tick()
    participant P225 as run_all_adversarial_tests()
    participant P226 as .takeoff_callback()
    participant P227 as main()
    participant P228 as do_drone()
    participant P229 as .takeoff_cb()
    participant P230 as .land_cb()
    participant P231 as .land_callback()
    participant P232 as .__init__()
    participant P233 as OPEN
    participant P234 as path
    participant P235 as write()
    participant P236 as aligned_patch()
    participant P237 as grab()
    participant P238 as write_csv()
    participant P239 as main()
    participant P240 as main()
    participant P241 as .__getitem__()
    participant P242 as read_pose_world_frame()
    participant P243 as read_imu_txt()
    participant P244 as convert_pose_table()
    participant P245 as main()
    participant P246 as main()
    participant P247 as .__getitem__()
    participant P248 as detect_bumper()
    participant P249 as ._paper_batch()
    participant P250 as test_hercules_import_feeds_pipeline_build()
    participant P251 as convert_imu_table()
    participant P252 as load_rgb()
    participant P253 as get_image()
    participant P254 as test_fixture_domain_rejected_for_real_config()
    participant P255 as write_provenance_files()
    participant P256 as patch_features()
    participant P257 as dark_blob_fraction()
    participant P258 as test_missing_husky_imu_raises()
    participant P259 as test_missing_drone_images_raises()
    participant P260 as test_gravity_sign_warning_flagged()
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
    P1->>+ P37: calls
    P37-->>- P1: return
    P1->>+ P38: calls
    P38-->>- P1: return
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
    P1->>+ P4: calls
    P4-->>- P1: return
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
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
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
    P1->>+ P11: calls
    P11-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P64: calls
    P64-->>- P1: return
    P1->>+ P65: calls
    P65-->>- P1: return
    P1->>+ P66: calls
    P66-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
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
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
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
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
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
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P106: calls
    P106-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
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
    P1->>+ P27: calls
    P27-->>- P1: return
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
    P0->>+ P233: calls
    P233-->>- P0: return
    P0->>+ P234: calls
    P234-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P43: calls
    P43-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P236: calls
    P236-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P237: calls
    P237-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P238: calls
    P238-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P239: calls
    P239-->>- P0: return
    P0->>+ P240: calls
    P240-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P241: calls
    P241-->>- P0: return
    P0->>+ P242: calls
    P242-->>- P0: return
    P0->>+ P243: calls
    P243-->>- P0: return
    P0->>+ P244: calls
    P244-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
    P0->>+ P247: calls
    P247-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P248: calls
    P248-->>- P0: return
    P0->>+ P249: calls
    P249-->>- P0: return
    P0->>+ P250: calls
    P250-->>- P0: return
    P0->>+ P251: calls
    P251-->>- P0: return
    P0->>+ P207: calls
    P207-->>- P0: return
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
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[OPEN]] `INFERRED`
- [[path]] `INFERRED`
- [[write()]] `INFERRED`
- [[build_images_manifest()]] `EXTRACTED`
- [[main()]] `INFERRED`
- [[aligned_patch()]] `INFERRED`
- [[load_nadir_camera_intrinsics()]] `EXTRACTED`
- [[grab()]] `INFERRED`
- [[main()]] `INFERRED`
- [[write_csv()]] `EXTRACTED`
- [[.add()]] `INFERRED`
- [[load_frames()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_final_checkpoint_roundtrip_through_build_costmap()]] `INFERRED`
- [[.__getitem__()]] `INFERRED`
- [[read_pose_world_frame()]] `EXTRACTED`
- [[read_imu_txt()]] `EXTRACTED`
- [[convert_pose_table()]] `EXTRACTED`

### contains
- [[hercules_import.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
