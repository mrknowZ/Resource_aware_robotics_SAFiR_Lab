# save()

> God node · 39 connections · [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L30)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as run()
    participant P2 as str
    participant P3 as convert()
    participant P4 as load_dino_costmap()
    participant P5 as build()
    participant P6 as main()
    participant P7 as .run_cli()
    participant P8 as train()
    participant P9 as analyze_capture()
    participant P10 as load_backbone()
    participant P11 as train()
    participant P12 as main()
    participant P13 as main()
    participant P14 as export_evaluation_artifacts()
    participant P15 as .sample()
    participant P16 as ._poll_entry()
    participant P17 as main()
    participant P18 as main()
    participant P19 as .run()
    participant P20 as main()
    participant P21 as stage()
    participant P22 as .connect()
    participant P23 as inspect_bag()
    participant P24 as load_nadir_camera_intrinsics()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as main()
    participant P30 as build_images_manifest()
    participant P31 as main()
    participant P32 as main()
    participant P33 as _run_cli()
    participant P34 as main()
    participant P35 as sh()
    participant P36 as step_labels()
    participant P37 as main()
    participant P38 as ._check_velocity()
    participant P39 as import_skeletal_source()
    participant P40 as collect_report()
    participant P41 as analyze()
    participant P42 as write_report()
    participant P43 as main()
    participant P44 as analyse()
    participant P45 as main()
    participant P46 as main()
    participant P47 as check_run()
    participant P48 as load_frames()
    participant P49 as main()
    participant P50 as test_export_evaluation_artifacts_generates_all_files()
    participant P51 as build_backbone_metadata()
    participant P52 as path_label_fractions()
    participant P53 as ._consume_response()
    participant P54 as finish()
    participant P55 as md_cell()
    participant P56 as first_git_date()
    participant P57 as source_hashes()
    participant P58 as main()
    participant P59 as main()
    participant P60 as .lidar_ground_estimate()
    participant P61 as step_models()
    participant P62 as test_argv_preserves_spaces_without_shell_eval()
    participant P63 as test_blocked_preflight_cannot_start_recorder()
    participant P64 as test_scripted_import_does_not_certify_unknown_clock()
    participant P65 as test_e2e_cli_live_evaluation_execution()
    participant P66 as test_e2e_cli_zero_variance_rejected()
    participant P67 as .test_zero_variance_input_exit_code_2()
    participant P68 as .test_non_finite_input_exit_code_1()
    participant P69 as .test_start_inside_obstacle_exit_code_3()
    participant P70 as .test_unreachable_goal_exit_code_3()
    participant P71 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P72 as test_visualize_invalid_costmap_raises()
    participant P73 as build_front_images()
    participant P74 as finish()
    participant P75 as main()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as main()
    participant P80 as crash_report()
    participant P81 as main()
    participant P82 as state_worker()
    participant P83 as .do_GET()
    participant P84 as main()
    participant P85 as main()
    participant P86 as main()
    participant P87 as main()
    participant P88 as git_commit()
    participant P89 as step_dataset()
    participant P90 as recorder_command()
    participant P91 as source_provenance()
    participant P92 as test_e2e_cli_quarantine_path_rejected()
    participant P93 as test_visualize_start_equals_goal()
    participant P94 as test_load_dino_costmap_from_live_tokens()
    participant P95 as test_load_dino_costmap_from_directory()
    participant P96 as test_load_dino_costmap_with_fixture_weights()
    participant P97 as test_fixture_without_allow_fixture_rejected()
    participant P98 as test_quarantine_data_strictly_rejected()
    participant P99 as main()
    participant P100 as run()
    participant P101 as fmt_num()
    participant P102 as session_gate_summary()
    participant P103 as main()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as get_pose_and_state()
    participant P108 as main()
    participant P109 as main()
    participant P110 as .do_GET()
    participant P111 as step_bootstrap()
    participant P112 as test_recorder_gracefully_stops_only_its_child()
    participant P113 as tick()
    participant P114 as run_all_adversarial_tests()
    participant P115 as main()
    participant P116 as find_drone_image_dir()
    participant P117 as .takeoff_callback()
    participant P118 as generate_launch_description()
    participant P119 as main()
    participant P120 as .takeoff_cb()
    participant P121 as .land_cb()
    participant P122 as .land_callback()
    participant P123 as .__init__()
    participant P124 as ValueError
    participant P125 as sha256()
    participant P126 as grid()
    participant P127 as aligned_patch()
    participant P128 as main()
    participant P129 as Predictor
    participant P130 as dijkstra()
    participant P131 as path_profile()
    participant P132 as run_checked()
    participant P133 as fuse_footprints()
    participant P134 as .cell_of()
    participant P135 as git_tracked_counts()
    participant P136 as unreal_processes()
    participant P137 as straight_path()
    participant P138 as .xy_of()
    participant P139 as port_owners()
    participant P140 as patch_inside()
    participant P141 as _get_git_commit()
    participant P142 as surface_map()
    participant P143 as ground_footprint()
    participant P144 as rec_status_loop()
    participant P145 as truth_medians()
    participant P146 as main()
    participant P147 as close()
    participant P148 as make_fixture()
    participant P149 as make_hercules_fixture()
    participant P150 as measure()
    participant P151 as annotate()
    participant P152 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P153 as main()
    participant P154 as photo()
    participant P155 as test_view_ranking_projects_xy_not_yx()
    participant P156 as main()
    participant P157 as main()
    participant P158 as main()
    participant P159 as main()
    participant P160 as .test_non_square_token_counts_raise_runtime_error()
    participant P161 as .test_fixture_without_allow_fixture_prohibited()
    participant P162 as test_zero_variance_costmap_rejection()
    participant P163 as test_invalid_shape_tokens_rejected()
    participant P164 as test_nan_tokens_rejected()
    participant P165 as test_camera_mount_translation_changes_projection()
    participant P166 as fig_scatter()
    participant P167 as main()
    participant P168 as main()
    participant P169 as fig_labels()
    participant P170 as fig_registration()
    participant P171 as fig_forest()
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
    P1->>+ P124: calls
    P124-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P125: calls
    P125-->>- P1: return
    P1->>+ P126: calls
    P126-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P127: calls
    P127-->>- P1: return
    P1->>+ P128: calls
    P128-->>- P1: return
    P1->>+ P31: calls
    P31-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
    P1->>+ P129: calls
    P129-->>- P1: return
    P1->>+ P130: calls
    P130-->>- P1: return
    P1->>+ P131: calls
    P131-->>- P1: return
    P1->>+ P35: calls
    P35-->>- P1: return
    P1->>+ P48: calls
    P48-->>- P1: return
    P1->>+ P132: calls
    P132-->>- P1: return
    P1->>+ P133: calls
    P133-->>- P1: return
    P1->>+ P134: calls
    P134-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P135: calls
    P135-->>- P1: return
    P1->>+ P136: calls
    P136-->>- P1: return
    P1->>+ P137: calls
    P137-->>- P1: return
    P1->>+ P138: calls
    P138-->>- P1: return
    P1->>+ P78: calls
    P78-->>- P1: return
    P1->>+ P139: calls
    P139-->>- P1: return
    P1->>+ P84: calls
    P84-->>- P1: return
    P1->>+ P86: calls
    P86-->>- P1: return
    P1->>+ P140: calls
    P140-->>- P1: return
    P1->>+ P88: calls
    P88-->>- P1: return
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
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P148: calls
    P148-->>- P0: return
    P0->>+ P149: calls
    P149-->>- P0: return
    P0->>+ P150: calls
    P150-->>- P0: return
    P0->>+ P151: calls
    P151-->>- P0: return
    P0->>+ P152: calls
    P152-->>- P0: return
    P0->>+ P153: calls
    P153-->>- P0: return
    P0->>+ P154: calls
    P154-->>- P0: return
    P0->>+ P43: calls
    P43-->>- P0: return
    P0->>+ P155: calls
    P155-->>- P0: return
    P0->>+ P156: calls
    P156-->>- P0: return
    P0->>+ P157: calls
    P157-->>- P0: return
    P0->>+ P158: calls
    P158-->>- P0: return
    P0->>+ P159: calls
    P159-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P67: calls
    P67-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P69: calls
    P69-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P160: calls
    P160-->>- P0: return
    P0->>+ P161: calls
    P161-->>- P0: return
    P0->>+ P162: calls
    P162-->>- P0: return
    P0->>+ P163: calls
    P163-->>- P0: return
    P0->>+ P164: calls
    P164-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P166: calls
    P166-->>- P0: return
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P168: calls
    P168-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P170: calls
    P170-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
```

## Connections by Relation

### calls
- [[run()]] `INFERRED`
- [[build()]] `INFERRED`
- [[close()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[measure()]] `INFERRED`
- [[annotate()]] `INFERRED`
- [[test_evaluate_rejects_backbone_stub_mismatch()]] `INFERRED`
- [[main()]] `INFERRED`
- [[photo()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_view_ranking_projects_xy_not_yx()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[pc_figures.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
