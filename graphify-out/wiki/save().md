# save()

> God node · 40 connections · [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as run()
    participant P2 as str
    participant P3 as convert()
    participant P4 as build()
    participant P5 as load_dino_costmap()
    participant P6 as main()
    participant P7 as main()
    participant P8 as .run_cli()
    participant P9 as train()
    participant P10 as load_backbone()
    participant P11 as train()
    participant P12 as analyze_capture()
    participant P13 as main()
    participant P14 as main()
    participant P15 as export_evaluation_artifacts()
    participant P16 as .sample()
    participant P17 as ._poll_entry()
    participant P18 as main()
    participant P19 as main()
    participant P20 as .run()
    participant P21 as main()
    participant P22 as stage()
    participant P23 as .connect()
    participant P24 as inspect_bag()
    participant P25 as load_nadir_camera_intrinsics()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as main()
    participant P30 as main()
    participant P31 as main()
    participant P32 as build_images_manifest()
    participant P33 as analyze()
    participant P34 as main()
    participant P35 as make_kfold()
    participant P36 as make_table()
    participant P37 as _run_cli()
    participant P38 as main()
    participant P39 as load_samples()
    participant P40 as .add()
    participant P41 as make_explicit_folds()
    participant P42 as dino_extractor()
    participant P43 as sh()
    participant P44 as step_labels()
    participant P45 as main()
    participant P46 as ._check_velocity()
    participant P47 as import_skeletal_source()
    participant P48 as collect_report()
    participant P49 as write_report()
    participant P50 as main()
    participant P51 as cmd_run()
    participant P52 as analyse()
    participant P53 as main()
    participant P54 as main()
    participant P55 as check_run()
    participant P56 as load_frames()
    participant P57 as test_views_field_and_dino_path_with_stub()
    participant P58 as main()
    participant P59 as test_export_evaluation_artifacts_generates_all_files()
    participant P60 as build_backbone_metadata()
    participant P61 as path_label_fractions()
    participant P62 as ._consume_response()
    participant P63 as finish()
    participant P64 as main()
    participant P65 as md_cell()
    participant P66 as first_git_date()
    participant P67 as source_hashes()
    participant P68 as main()
    participant P69 as export_control_log()
    participant P70 as main()
    participant P71 as .lidar_ground_estimate()
    participant P72 as step_models()
    participant P73 as test_argv_preserves_spaces_without_shell_eval()
    participant P74 as test_blocked_preflight_cannot_start_recorder()
    participant P75 as test_paper_table1_paired_comparison()
    participant P76 as test_scripted_import_does_not_certify_unknown_clock()
    participant P77 as test_e2e_cli_live_evaluation_execution()
    participant P78 as test_e2e_cli_zero_variance_rejected()
    participant P79 as .test_zero_variance_input_exit_code_2()
    participant P80 as .test_non_finite_input_exit_code_1()
    participant P81 as .test_start_inside_obstacle_exit_code_3()
    participant P82 as .test_unreachable_goal_exit_code_3()
    participant P83 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P84 as test_visualize_invalid_costmap_raises()
    participant P85 as build_front_images()
    participant P86 as finish()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as main()
    participant P91 as main()
    participant P92 as crash_report()
    participant P93 as main()
    participant P94 as check()
    participant P95 as state_worker()
    participant P96 as .do_GET()
    participant P97 as measured_pitch()
    participant P98 as cmd_report()
    participant P99 as main()
    participant P100 as main()
    participant P101 as main()
    participant P102 as main()
    participant P103 as git_commit()
    participant P104 as step_dataset()
    participant P105 as recorder_command()
    participant P106 as source_provenance()
    participant P107 as test_end_to_end_resnet18_on_fixture()
    participant P108 as test_e2e_cli_quarantine_path_rejected()
    participant P109 as test_visualize_start_equals_goal()
    participant P110 as test_load_dino_costmap_from_live_tokens()
    participant P111 as test_load_dino_costmap_from_directory()
    participant P112 as test_load_dino_costmap_with_fixture_weights()
    participant P113 as test_fixture_without_allow_fixture_rejected()
    participant P114 as test_quarantine_data_strictly_rejected()
    participant P115 as main()
    participant P116 as run()
    participant P117 as fmt_num()
    participant P118 as session_gate_summary()
    participant P119 as main()
    participant P120 as main()
    participant P121 as main()
    participant P122 as main()
    participant P123 as get_pose_and_state()
    participant P124 as camera_info()
    participant P125 as main()
    participant P126 as main()
    participant P127 as .do_GET()
    participant P128 as step_bootstrap()
    participant P129 as main()
    participant P130 as test_recorder_gracefully_stops_only_its_child()
    participant P131 as test_fixture_refused_without_flag()
    participant P132 as tick()
    participant P133 as run_all_adversarial_tests()
    participant P134 as main()
    participant P135 as find_drone_image_dir()
    participant P136 as .takeoff_callback()
    participant P137 as generate_launch_description()
    participant P138 as main()
    participant P139 as main()
    participant P140 as .takeoff_cb()
    participant P141 as .land_cb()
    participant P142 as .land_callback()
    participant P143 as .__init__()
    participant P144 as ValueError
    participant P145 as sha256()
    participant P146 as grid()
    participant P147 as aligned_patch()
    participant P148 as main()
    participant P149 as Predictor
    participant P150 as dijkstra()
    participant P151 as path_profile()
    participant P152 as run_checked()
    participant P153 as fuse_footprints()
    participant P154 as .cell_of()
    participant P155 as git_tracked_counts()
    participant P156 as unreal_processes()
    participant P157 as wait_for_gpu()
    participant P158 as straight_path()
    participant P159 as .xy_of()
    participant P160 as port_owners()
    participant P161 as patch_inside()
    participant P162 as _get_git_commit()
    participant P163 as surface_map()
    participant P164 as ground_footprint()
    participant P165 as rec_status_loop()
    participant P166 as truth_medians()
    participant P167 as main()
    participant P168 as close()
    participant P169 as make_fixture()
    participant P170 as make_hercules_fixture()
    participant P171 as measure()
    participant P172 as annotate()
    participant P173 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P174 as main()
    participant P175 as photo()
    participant P176 as test_view_ranking_projects_xy_not_yx()
    participant P177 as main()
    participant P178 as main()
    participant P179 as main()
    participant P180 as main()
    participant P181 as .test_non_square_token_counts_raise_runtime_error()
    participant P182 as .test_fixture_without_allow_fixture_prohibited()
    participant P183 as test_zero_variance_costmap_rejection()
    participant P184 as test_invalid_shape_tokens_rejected()
    participant P185 as test_nan_tokens_rejected()
    participant P186 as test_camera_mount_translation_changes_projection()
    participant P187 as fig_scatter()
    participant P188 as main()
    participant P189 as main()
    participant P190 as fig_labels()
    participant P191 as fig_registration()
    participant P192 as fig_forest()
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
    P1->>+ P144: calls
    P144-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P146: calls
    P146-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P147: calls
    P147-->>- P1: return
    P1->>+ P148: calls
    P148-->>- P1: return
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P37: calls
    P37-->>- P1: return
    P1->>+ P149: calls
    P149-->>- P1: return
    P1->>+ P150: calls
    P150-->>- P1: return
    P1->>+ P151: calls
    P151-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P152: calls
    P152-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P153: calls
    P153-->>- P1: return
    P1->>+ P154: calls
    P154-->>- P1: return
    P1->>+ P61: calls
    P61-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P66: calls
    P66-->>- P1: return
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
    P1->>+ P75: calls
    P75-->>- P1: return
    P1->>+ P90: calls
    P90-->>- P1: return
    P1->>+ P160: calls
    P160-->>- P1: return
    P1->>+ P99: calls
    P99-->>- P1: return
    P1->>+ P101: calls
    P101-->>- P1: return
    P1->>+ P161: calls
    P161-->>- P1: return
    P1->>+ P103: calls
    P103-->>- P1: return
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
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P168: calls
    P168-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P170: calls
    P170-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P173: calls
    P173-->>- P0: return
    P0->>+ P174: calls
    P174-->>- P0: return
    P0->>+ P175: calls
    P175-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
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
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P80: calls
    P80-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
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
```

## Connections by Relation

### calls
- [[run()]] `INFERRED`
- [[build()]] `INFERRED`
- [[close()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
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
- [[test_views_field_and_dino_path_with_stub()]] `INFERRED`
- [[test_view_ranking_projects_xy_not_yx()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[pc_figures.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
