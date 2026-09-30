# load_dino_costmap()

> God node · 28 connections · [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load_dino_costmap()
    participant P1 as str
    participant P2 as run()
    participant P3 as ValueError
    participant P4 as save()
    participant P5 as sha256()
    participant P6 as grid()
    participant P7 as .run_cli()
    participant P8 as main()
    participant P9 as aligned_patch()
    participant P10 as main()
    participant P11 as main()
    participant P12 as main()
    participant P13 as _run_cli()
    participant P14 as Predictor
    participant P15 as sh()
    participant P16 as load_frames()
    participant P17 as run_checked()
    participant P18 as fuse_footprints()
    participant P19 as dijkstra()
    participant P20 as path_profile()
    participant P21 as first_git_date()
    participant P22 as git_tracked_counts()
    participant P23 as unreal_processes()
    participant P24 as path_label_fractions()
    participant P25 as main()
    participant P26 as port_owners()
    participant P27 as main()
    participant P28 as patch_inside()
    participant P29 as .cell_of()
    participant P30 as straight_path()
    participant P31 as git_commit()
    participant P32 as _get_git_commit()
    participant P33 as surface_map()
    participant P34 as ground_footprint()
    participant P35 as .xy_of()
    participant P36 as rec_status_loop()
    participant P37 as truth_medians()
    participant P38 as main()
    participant P39 as convert()
    participant P40 as build()
    participant P41 as train()
    participant P42 as load_backbone()
    participant P43 as train()
    participant P44 as main()
    participant P45 as .sample()
    participant P46 as export_evaluation_artifacts()
    participant P47 as ._poll_entry()
    participant P48 as .run()
    participant P49 as main()
    participant P50 as .connect()
    participant P51 as inspect_bag()
    participant P52 as load_nadir_camera_intrinsics()
    participant P53 as main()
    participant P54 as main()
    participant P55 as main()
    participant P56 as stage()
    participant P57 as main()
    participant P58 as build_images_manifest()
    participant P59 as main()
    participant P60 as main()
    participant P61 as main()
    participant P62 as step_labels()
    participant P63 as main()
    participant P64 as ._check_velocity()
    participant P65 as import_skeletal_source()
    participant P66 as collect_report()
    participant P67 as write_report()
    participant P68 as analyse()
    participant P69 as main()
    participant P70 as main()
    participant P71 as main()
    participant P72 as test_export_evaluation_artifacts_generates_all_files()
    participant P73 as build_backbone_metadata()
    participant P74 as ._consume_response()
    participant P75 as finish()
    participant P76 as md_cell()
    participant P77 as source_hashes()
    participant P78 as main()
    participant P79 as main()
    participant P80 as .lidar_ground_estimate()
    participant P81 as check_run()
    participant P82 as step_models()
    participant P83 as test_argv_preserves_spaces_without_shell_eval()
    participant P84 as test_blocked_preflight_cannot_start_recorder()
    participant P85 as test_scripted_import_does_not_certify_unknown_clock()
    participant P86 as test_e2e_cli_live_evaluation_execution()
    participant P87 as test_e2e_cli_zero_variance_rejected()
    participant P88 as .test_zero_variance_input_exit_code_2()
    participant P89 as .test_non_finite_input_exit_code_1()
    participant P90 as .test_start_inside_obstacle_exit_code_3()
    participant P91 as .test_unreachable_goal_exit_code_3()
    participant P92 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P93 as test_visualize_invalid_costmap_raises()
    participant P94 as finish()
    participant P95 as main()
    participant P96 as main()
    participant P97 as main()
    participant P98 as crash_report()
    participant P99 as state_worker()
    participant P100 as main()
    participant P101 as main()
    participant P102 as main()
    participant P103 as step_dataset()
    participant P104 as recorder_command()
    participant P105 as source_provenance()
    participant P106 as test_e2e_cli_quarantine_path_rejected()
    participant P107 as test_visualize_start_equals_goal()
    participant P108 as test_load_dino_costmap_from_live_tokens()
    participant P109 as test_load_dino_costmap_from_directory()
    participant P110 as test_load_dino_costmap_with_fixture_weights()
    participant P111 as test_fixture_without_allow_fixture_rejected()
    participant P112 as test_quarantine_data_strictly_rejected()
    participant P113 as main()
    participant P114 as run()
    participant P115 as fmt_num()
    participant P116 as session_gate_summary()
    participant P117 as main()
    participant P118 as main()
    participant P119 as main()
    participant P120 as get_pose_and_state()
    participant P121 as .do_GET()
    participant P122 as main()
    participant P123 as step_bootstrap()
    participant P124 as test_recorder_gracefully_stops_only_its_child()
    participant P125 as tick()
    participant P126 as run_all_adversarial_tests()
    participant P127 as main()
    participant P128 as find_drone_image_dir()
    participant P129 as .takeoff_callback()
    participant P130 as generate_launch_description()
    participant P131 as main()
    participant P132 as main()
    participant P133 as .do_GET()
    participant P134 as .takeoff_cb()
    participant P135 as .land_cb()
    participant P136 as .land_callback()
    participant P137 as .__init__()
    participant P138 as .update()
    participant P139 as load()
    participant P140 as .test_non_square_token_counts_raise_runtime_error()
    participant P141 as .test_fixture_without_allow_fixture_prohibited()
    participant P142 as test_zero_variance_costmap_rejection()
    participant P143 as test_invalid_shape_tokens_rejected()
    participant P144 as test_nan_tokens_rejected()
    participant P145 as _build_mlp_head()
    participant P146 as .test_strictly_flat_arrays_rejected()
    participant P147 as .test_std_below_min_acceptable_variance_rejected()
    participant P148 as .test_std_exactly_at_threshold_rejected()
    participant P149 as .test_single_pixel_perturbation_rejected()
    participant P150 as .test_out_of_bounds_clipping_to_constant_rejected()
    participant P151 as .test_valid_variance_accepted()
    participant P152 as .test_unsupported_tensor_dimensions()
    participant P153 as .test_nan_and_inf_detection()
    participant P154 as .test_out_of_range_costs_clipping()
    participant P155 as .test_quarantine_path_strictly_prohibited()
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
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P40: calls
    P40-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P42: calls
    P42-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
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
    P1->>+ P11: calls
    P11-->>- P1: return
    P1->>+ P59: calls
    P59-->>- P1: return
    P1->>+ P60: calls
    P60-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P61: calls
    P61-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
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
    P1->>+ P16: calls
    P16-->>- P1: return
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
    P1->>+ P21: calls
    P21-->>- P1: return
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
    P1->>+ P24: calls
    P24-->>- P1: return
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
    P1->>+ P27: calls
    P27-->>- P1: return
    P1->>+ P100: calls
    P100-->>- P1: return
    P1->>+ P101: calls
    P101-->>- P1: return
    P1->>+ P102: calls
    P102-->>- P1: return
    P1->>+ P31: calls
    P31-->>- P1: return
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
    P0->>+ P3: calls
    P3-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P109: calls
    P109-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P142: calls
    P142-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P145: calls
    P145-->>- P0: return
    P0->>+ P146: calls
    P146-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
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
    P0->>+ P155: calls
    P155-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[ValueError]] `INFERRED`
- [[.update()]] `INFERRED`
- [[load()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.test_non_square_token_counts_raise_runtime_error()]] `INFERRED`
- [[.test_fixture_without_allow_fixture_prohibited()]] `INFERRED`
- [[test_load_dino_costmap_from_live_tokens()]] `INFERRED`
- [[test_load_dino_costmap_from_directory()]] `INFERRED`
- [[test_load_dino_costmap_with_fixture_weights()]] `INFERRED`
- [[test_zero_variance_costmap_rejection()]] `INFERRED`
- [[test_fixture_without_allow_fixture_rejected()]] `INFERRED`
- [[test_quarantine_data_strictly_rejected()]] `INFERRED`
- [[test_invalid_shape_tokens_rejected()]] `INFERRED`
- [[test_nan_tokens_rejected()]] `INFERRED`
- [[_build_mlp_head()]] `EXTRACTED`
- [[.test_strictly_flat_arrays_rejected()]] `INFERRED`
- [[.test_std_below_min_acceptable_variance_rejected()]] `INFERRED`
- [[.test_std_exactly_at_threshold_rejected()]] `INFERRED`
- [[.test_single_pixel_perturbation_rejected()]] `INFERRED`

### contains
- [[costmap.py]] `EXTRACTED`

### rationale_for
- [[Loads spatial patch tokens or predictions and constructs a 2D terrain costmap.]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
