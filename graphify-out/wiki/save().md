# save()

> God node · 35 connections · [/home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py](file:///home/holetown/resource_aware_exploration/scripts/plot_wp5_expanded.py#L49)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as build()
    participant P2 as str
    participant P3 as convert()
    participant P4 as load_dino_costmap()
    participant P5 as .run()
    participant P6 as .run_cli()
    participant P7 as train()
    participant P8 as train()
    participant P9 as main()
    participant P10 as load_backbone()
    participant P11 as .sample()
    participant P12 as main()
    participant P13 as export_evaluation_artifacts()
    participant P14 as ._poll_entry()
    participant P15 as main()
    participant P16 as .connect()
    participant P17 as inspect_bag()
    participant P18 as load_nadir_camera_intrinsics()
    participant P19 as main()
    participant P20 as main()
    participant P21 as stage()
    participant P22 as build_images_manifest()
    participant P23 as main()
    participant P24 as main()
    participant P25 as main()
    participant P26 as main()
    participant P27 as _run_cli()
    participant P28 as main()
    participant P29 as sh()
    participant P30 as step_labels()
    participant P31 as ._check_velocity()
    participant P32 as import_skeletal_source()
    participant P33 as collect_report()
    participant P34 as write_report()
    participant P35 as analyse()
    participant P36 as main()
    participant P37 as main()
    participant P38 as main()
    participant P39 as test_export_evaluation_artifacts_generates_all_files()
    participant P40 as build_backbone_metadata()
    participant P41 as ._consume_response()
    participant P42 as finish()
    participant P43 as md_cell()
    participant P44 as first_git_date()
    participant P45 as source_hashes()
    participant P46 as main()
    participant P47 as main()
    participant P48 as .lidar_ground_estimate()
    participant P49 as check_run()
    participant P50 as step_models()
    participant P51 as test_argv_preserves_spaces_without_shell_eval()
    participant P52 as test_blocked_preflight_cannot_start_recorder()
    participant P53 as test_scripted_import_does_not_certify_unknown_clock()
    participant P54 as test_e2e_cli_live_evaluation_execution()
    participant P55 as test_e2e_cli_zero_variance_rejected()
    participant P56 as .test_zero_variance_input_exit_code_2()
    participant P57 as .test_non_finite_input_exit_code_1()
    participant P58 as .test_start_inside_obstacle_exit_code_3()
    participant P59 as .test_unreachable_goal_exit_code_3()
    participant P60 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P61 as test_visualize_invalid_costmap_raises()
    participant P62 as finish()
    participant P63 as main()
    participant P64 as main()
    participant P65 as main()
    participant P66 as main()
    participant P67 as crash_report()
    participant P68 as state_worker()
    participant P69 as main()
    participant P70 as main()
    participant P71 as git_commit()
    participant P72 as step_dataset()
    participant P73 as recorder_command()
    participant P74 as source_provenance()
    participant P75 as test_e2e_cli_quarantine_path_rejected()
    participant P76 as test_visualize_start_equals_goal()
    participant P77 as test_load_dino_costmap_from_live_tokens()
    participant P78 as test_load_dino_costmap_from_directory()
    participant P79 as test_load_dino_costmap_with_fixture_weights()
    participant P80 as test_fixture_without_allow_fixture_rejected()
    participant P81 as test_quarantine_data_strictly_rejected()
    participant P82 as main()
    participant P83 as run()
    participant P84 as fmt_num()
    participant P85 as session_gate_summary()
    participant P86 as main()
    participant P87 as main()
    participant P88 as main()
    participant P89 as get_pose_and_state()
    participant P90 as .do_GET()
    participant P91 as main()
    participant P92 as step_bootstrap()
    participant P93 as test_recorder_gracefully_stops_only_its_child()
    participant P94 as tick()
    participant P95 as run_all_adversarial_tests()
    participant P96 as main()
    participant P97 as find_drone_image_dir()
    participant P98 as .takeoff_callback()
    participant P99 as generate_launch_description()
    participant P100 as main()
    participant P101 as .do_GET()
    participant P102 as .takeoff_cb()
    participant P103 as .land_cb()
    participant P104 as .land_callback()
    participant P105 as .__init__()
    participant P106 as ValueError
    participant P107 as sha256()
    participant P108 as test_fixture_training_evaluation_and_integrity()
    participant P109 as validate_splits()
    participant P110 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P111 as test_fixture_training_evaluation_and_integrity()
    participant P112 as gaussian_smooth_1d()
    participant P113 as window_labels()
    participant P114 as aligned_patch()
    participant P115 as interpolate_pose()
    participant P116 as test_view_ranking_projects_xy_not_yx()
    participant P117 as finite_array()
    participant P118 as test_hercules_import_feeds_pipeline_build()
    participant P119 as read_csv()
    participant P120 as test_fixture_end_to_end_reproducible()
    participant P121 as test_unverified_calibration_rejected()
    participant P122 as test_stationary_data_cannot_generate_dataset()
    participant P123 as test_clock_offset_and_stale_images_are_rejected()
    participant P124 as test_gap_during_travel_window_rejected()
    participant P125 as main()
    participant P126 as close()
    participant P127 as make_fixture()
    participant P128 as measure()
    participant P129 as make_hercules_fixture()
    participant P130 as annotate()
    participant P131 as main()
    participant P132 as fig_bars()
    participant P133 as photo()
    participant P134 as fig_diagnostics()
    participant P135 as main()
    participant P136 as main()
    participant P137 as main()
    participant P138 as fig_scatter()
    participant P139 as .test_non_square_token_counts_raise_runtime_error()
    participant P140 as .test_fixture_without_allow_fixture_prohibited()
    participant P141 as test_zero_variance_costmap_rejection()
    participant P142 as test_invalid_shape_tokens_rejected()
    participant P143 as test_nan_tokens_rejected()
    participant P144 as test_camera_mount_translation_changes_projection()
    participant P145 as main()
    participant P146 as main()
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
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P106: calls
    P106-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P53: calls
    P53-->>- P1: return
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
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P128: calls
    P128-->>- P0: return
    P0->>+ P129: calls
    P129-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P131: calls
    P131-->>- P0: return
    P0->>+ P132: calls
    P132-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P135: calls
    P135-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P137: calls
    P137-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P56: calls
    P56-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P59: calls
    P59-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P142: calls
    P142-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P145: calls
    P145-->>- P0: return
    P0->>+ P146: calls
    P146-->>- P0: return
```

## Connections by Relation

### calls
- [[build()]] `INFERRED`
- [[close()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[measure()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[annotate()]] `INFERRED`
- [[test_evaluate_rejects_backbone_stub_mismatch()]] `INFERRED`
- [[main()]] `INFERRED`
- [[fig_bars()]] `EXTRACTED`
- [[photo()]] `INFERRED`
- [[test_view_ranking_projects_xy_not_yx()]] `INFERRED`
- [[fig_diagnostics()]] `EXTRACTED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_e2e_cli_zero_variance_rejected()]] `INFERRED`

### contains
- [[plot_wp5_expanded.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
