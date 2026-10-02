# run()

> God node · 43 connections · [/home/holetown/resource_aware_exploration/scripts/build_costmap.py](file:///home/holetown/resource_aware_exploration/scripts/build_costmap.py#L127)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as run()
    participant P1 as str
    participant P2 as convert()
    participant P3 as main()
    participant P4 as aligned_patch()
    participant P5 as load_nadir_camera_intrinsics()
    participant P6 as build_images_manifest()
    participant P7 as main()
    participant P8 as .add()
    participant P9 as main()
    participant P10 as read_pose_world_frame()
    participant P11 as read_imu_txt()
    participant P12 as load_frames()
    participant P13 as .__getitem__()
    participant P14 as main()
    participant P15 as main()
    participant P16 as main()
    participant P17 as main()
    participant P18 as .__getitem__()
    participant P19 as test_hercules_import_feeds_pipeline_build()
    participant P20 as convert_pose_table()
    participant P21 as convert_imu_table()
    participant P22 as main()
    participant P23 as test_fixture_domain_rejected_for_real_config()
    participant P24 as write_csv()
    participant P25 as find_drone_image_dir()
    participant P26 as detect_bumper()
    participant P27 as load_rgb()
    participant P28 as dark_blob_fraction()
    participant P29 as grab()
    participant P30 as get_image()
    participant P31 as test_missing_husky_imu_raises()
    participant P32 as test_missing_drone_images_raises()
    participant P33 as test_gravity_sign_warning_flagged()
    participant P34 as write_provenance_files()
    participant P35 as patch_features()
    participant P36 as build()
    participant P37 as load_dino_costmap()
    participant P38 as main()
    participant P39 as main()
    participant P40 as .run_cli()
    participant P41 as train()
    participant P42 as load_backbone()
    participant P43 as train()
    participant P44 as analyze_capture()
    participant P45 as main()
    participant P46 as export_evaluation_artifacts()
    participant P47 as .sample()
    participant P48 as ._poll_entry()
    participant P49 as main()
    participant P50 as main()
    participant P51 as .run()
    participant P52 as main()
    participant P53 as stage()
    participant P54 as .connect()
    participant P55 as inspect_bag()
    participant P56 as main()
    participant P57 as main()
    participant P58 as main()
    participant P59 as main()
    participant P60 as main()
    participant P61 as analyze()
    participant P62 as main()
    participant P63 as make_kfold()
    participant P64 as make_table()
    participant P65 as _run_cli()
    participant P66 as main()
    participant P67 as load_samples()
    participant P68 as make_explicit_folds()
    participant P69 as dino_extractor()
    participant P70 as sh()
    participant P71 as step_labels()
    participant P72 as main()
    participant P73 as ._check_velocity()
    participant P74 as import_skeletal_source()
    participant P75 as collect_report()
    participant P76 as write_report()
    participant P77 as main()
    participant P78 as cmd_run()
    participant P79 as analyse()
    participant P80 as main()
    participant P81 as main()
    participant P82 as check_run()
    participant P83 as test_views_field_and_dino_path_with_stub()
    participant P84 as main()
    participant P85 as test_export_evaluation_artifacts_generates_all_files()
    participant P86 as build_backbone_metadata()
    participant P87 as path_label_fractions()
    participant P88 as ._consume_response()
    participant P89 as finish()
    participant P90 as main()
    participant P91 as md_cell()
    participant P92 as first_git_date()
    participant P93 as source_hashes()
    participant P94 as export_control_log()
    participant P95 as main()
    participant P96 as .lidar_ground_estimate()
    participant P97 as step_models()
    participant P98 as test_argv_preserves_spaces_without_shell_eval()
    participant P99 as test_blocked_preflight_cannot_start_recorder()
    participant P100 as test_paper_table1_paired_comparison()
    participant P101 as test_scripted_import_does_not_certify_unknown_clock()
    participant P102 as test_e2e_cli_live_evaluation_execution()
    participant P103 as test_e2e_cli_zero_variance_rejected()
    participant P104 as .test_zero_variance_input_exit_code_2()
    participant P105 as .test_non_finite_input_exit_code_1()
    participant P106 as .test_start_inside_obstacle_exit_code_3()
    participant P107 as .test_unreachable_goal_exit_code_3()
    participant P108 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P109 as test_visualize_invalid_costmap_raises()
    participant P110 as build_front_images()
    participant P111 as finish()
    participant P112 as main()
    participant P113 as main()
    participant P114 as main()
    participant P115 as main()
    participant P116 as main()
    participant P117 as crash_report()
    participant P118 as main()
    participant P119 as check()
    participant P120 as state_worker()
    participant P121 as .do_GET()
    participant P122 as measured_pitch()
    participant P123 as cmd_report()
    participant P124 as main()
    participant P125 as main()
    participant P126 as main()
    participant P127 as main()
    participant P128 as git_commit()
    participant P129 as step_dataset()
    participant P130 as recorder_command()
    participant P131 as source_provenance()
    participant P132 as test_end_to_end_resnet18_on_fixture()
    participant P133 as test_e2e_cli_quarantine_path_rejected()
    participant P134 as test_visualize_start_equals_goal()
    participant P135 as test_load_dino_costmap_from_live_tokens()
    participant P136 as test_load_dino_costmap_from_directory()
    participant P137 as test_load_dino_costmap_with_fixture_weights()
    participant P138 as test_fixture_without_allow_fixture_rejected()
    participant P139 as test_quarantine_data_strictly_rejected()
    participant P140 as run()
    participant P141 as fmt_num()
    participant P142 as session_gate_summary()
    participant P143 as main()
    participant P144 as main()
    participant P145 as main()
    participant P146 as main()
    participant P147 as get_pose_and_state()
    participant P148 as camera_info()
    participant P149 as main()
    participant P150 as main()
    participant P151 as .do_GET()
    participant P152 as step_bootstrap()
    participant P153 as main()
    participant P154 as test_recorder_gracefully_stops_only_its_child()
    participant P155 as test_fixture_refused_without_flag()
    participant P156 as tick()
    participant P157 as run_all_adversarial_tests()
    participant P158 as main()
    participant P159 as .takeoff_callback()
    participant P160 as generate_launch_description()
    participant P161 as main()
    participant P162 as main()
    participant P163 as .takeoff_cb()
    participant P164 as .land_cb()
    participant P165 as .land_callback()
    participant P166 as .__init__()
    participant P167 as ValueError
    participant P168 as save()
    participant P169 as sha256()
    participant P170 as grid()
    participant P171 as main()
    participant P172 as Predictor
    participant P173 as dijkstra()
    participant P174 as path_profile()
    participant P175 as run_checked()
    participant P176 as fuse_footprints()
    participant P177 as .cell_of()
    participant P178 as git_tracked_counts()
    participant P179 as unreal_processes()
    participant P180 as wait_for_gpu()
    participant P181 as straight_path()
    participant P182 as .xy_of()
    participant P183 as port_owners()
    participant P184 as patch_inside()
    participant P185 as _get_git_commit()
    participant P186 as surface_map()
    participant P187 as ground_footprint()
    participant P188 as rec_status_loop()
    participant P189 as truth_medians()
    participant P190 as main()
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
    P1->>+ P36: calls
    P36-->>- P1: return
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
    P1->>+ P3: calls
    P3-->>- P1: return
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
    P1->>+ P53: calls
    P53-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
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
    P1->>+ P6: calls
    P6-->>- P1: return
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
    P1->>+ P8: calls
    P8-->>- P1: return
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
    P1->>+ P12: calls
    P12-->>- P1: return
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
    P1->>+ P14: calls
    P14-->>- P1: return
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
    P1->>+ P22: calls
    P22-->>- P1: return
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
    P1->>+ P25: calls
    P25-->>- P1: return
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
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P168: calls
    P168-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P170: calls
    P170-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P45: calls
    P45-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P173: calls
    P173-->>- P0: return
    P0->>+ P174: calls
    P174-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P175: calls
    P175-->>- P0: return
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P176: calls
    P176-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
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
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P183: calls
    P183-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P128: calls
    P128-->>- P0: return
    P0->>+ P185: calls
    P185-->>- P0: return
    P0->>+ P186: calls
    P186-->>- P0: return
    P0->>+ P187: calls
    P187-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
    P0->>+ P189: calls
    P189-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[ValueError]] `INFERRED`
- [[save()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[grid()]] `INFERRED`
- [[.run_cli()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[aligned_patch()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[_run_cli()]] `INFERRED`
- [[Predictor]] `EXTRACTED`
- [[dijkstra()]] `INFERRED`
- [[path_profile()]] `INFERRED`
- [[sh()]] `INFERRED`
- [[load_frames()]] `EXTRACTED`
- [[run_checked()]] `INFERRED`
- [[cmd_run()]] `INFERRED`
- [[fuse_footprints()]] `INFERRED`

### contains
- [[build_costmap.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
