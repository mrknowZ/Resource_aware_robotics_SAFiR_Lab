# load_dino_costmap()

> God node · 27 connections · [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/costmap.py#L134)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load_dino_costmap()
    participant P1 as str
    participant P2 as convert()
    participant P3 as main()
    participant P4 as load_nadir_camera_intrinsics()
    participant P5 as build_images_manifest()
    participant P6 as main()
    participant P7 as main()
    participant P8 as aligned_patch()
    participant P9 as read_imu_txt()
    participant P10 as read_pose_world_frame()
    participant P11 as main()
    participant P12 as .__getitem__()
    participant P13 as test_hercules_import_feeds_pipeline_build()
    participant P14 as convert_pose_table()
    participant P15 as convert_imu_table()
    participant P16 as main()
    participant P17 as main()
    participant P18 as .__getitem__()
    participant P19 as test_fixture_domain_rejected_for_real_config()
    participant P20 as find_drone_image_dir()
    participant P21 as grab()
    participant P22 as get_image()
    participant P23 as test_missing_husky_imu_raises()
    participant P24 as test_missing_drone_images_raises()
    participant P25 as test_gravity_sign_warning_flagged()
    participant P26 as write_csv()
    participant P27 as write_provenance_files()
    participant P28 as patch_features()
    participant P29 as .run()
    participant P30 as build()
    participant P31 as .run_cli()
    participant P32 as train()
    participant P33 as train()
    participant P34 as main()
    participant P35 as .sample()
    participant P36 as export_evaluation_artifacts()
    participant P37 as load_backbone()
    participant P38 as ._poll_entry()
    participant P39 as .connect()
    participant P40 as inspect_bag()
    participant P41 as main()
    participant P42 as main()
    participant P43 as stage()
    participant P44 as main()
    participant P45 as _run_cli()
    participant P46 as main()
    participant P47 as main()
    participant P48 as ._check_velocity()
    participant P49 as import_skeletal_source()
    participant P50 as collect_report()
    participant P51 as write_report()
    participant P52 as main()
    participant P53 as main()
    participant P54 as main()
    participant P55 as build_backbone_metadata()
    participant P56 as ._consume_response()
    participant P57 as finish()
    participant P58 as md_cell()
    participant P59 as first_git_date()
    participant P60 as source_hashes()
    participant P61 as main()
    participant P62 as .lidar_ground_estimate()
    participant P63 as check_run()
    participant P64 as test_argv_preserves_spaces_without_shell_eval()
    participant P65 as test_blocked_preflight_cannot_start_recorder()
    participant P66 as test_scripted_import_does_not_certify_unknown_clock()
    participant P67 as test_e2e_cli_zero_variance_rejected()
    participant P68 as .test_zero_variance_input_exit_code_2()
    participant P69 as .test_non_finite_input_exit_code_1()
    participant P70 as .test_start_inside_obstacle_exit_code_3()
    participant P71 as .test_unreachable_goal_exit_code_3()
    participant P72 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P73 as test_export_evaluation_artifacts_generates_all_files()
    participant P74 as test_visualize_invalid_costmap_raises()
    participant P75 as finish()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as main()
    participant P80 as crash_report()
    participant P81 as state_worker()
    participant P82 as main()
    participant P83 as main()
    participant P84 as recorder_command()
    participant P85 as source_provenance()
    participant P86 as test_e2e_cli_live_evaluation_execution()
    participant P87 as test_e2e_cli_quarantine_path_rejected()
    participant P88 as test_visualize_start_equals_goal()
    participant P89 as test_load_dino_costmap_from_live_tokens()
    participant P90 as test_load_dino_costmap_from_directory()
    participant P91 as test_load_dino_costmap_with_fixture_weights()
    participant P92 as test_fixture_without_allow_fixture_rejected()
    participant P93 as test_quarantine_data_strictly_rejected()
    participant P94 as run()
    participant P95 as fmt_num()
    participant P96 as session_gate_summary()
    participant P97 as main()
    participant P98 as main()
    participant P99 as get_pose_and_state()
    participant P100 as .do_GET()
    participant P101 as test_recorder_gracefully_stops_only_its_child()
    participant P102 as tick()
    participant P103 as run_all_adversarial_tests()
    participant P104 as main()
    participant P105 as .takeoff_callback()
    participant P106 as generate_launch_description()
    participant P107 as .do_GET()
    participant P108 as .takeoff_cb()
    participant P109 as .land_cb()
    participant P110 as .land_callback()
    participant P111 as .__init__()
    participant P112 as ValueError
    participant P113 as .update()
    participant P114 as .test_non_square_token_counts_raise_runtime_error()
    participant P115 as .test_fixture_without_allow_fixture_prohibited()
    participant P116 as test_zero_variance_costmap_rejection()
    participant P117 as test_invalid_shape_tokens_rejected()
    participant P118 as test_nan_tokens_rejected()
    participant P119 as _build_mlp_head()
    participant P120 as .test_strictly_flat_arrays_rejected()
    participant P121 as .test_std_below_min_acceptable_variance_rejected()
    participant P122 as .test_std_exactly_at_threshold_rejected()
    participant P123 as .test_single_pixel_perturbation_rejected()
    participant P124 as .test_out_of_bounds_clipping_to_constant_rejected()
    participant P125 as .test_valid_variance_accepted()
    participant P126 as .test_unsupported_tensor_dimensions()
    participant P127 as .test_nan_and_inf_detection()
    participant P128 as .test_out_of_range_costs_clipping()
    participant P129 as .test_quarantine_path_strictly_prohibited()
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
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P29: calls
    P29-->>- P1: return
    P1->>+ P30: calls
    P30-->>- P1: return
    P1->>+ P31: calls
    P31-->>- P1: return
    P1->>+ P32: calls
    P32-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P35: calls
    P35-->>- P1: return
    P1->>+ P36: calls
    P36-->>- P1: return
    P1->>+ P37: calls
    P37-->>- P1: return
    P1->>+ P38: calls
    P38-->>- P1: return
    P1->>+ P3: calls
    P3-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P40: calls
    P40-->>- P1: return
    P1->>+ P4: calls
    P4-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P42: calls
    P42-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P6: calls
    P6-->>- P1: return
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
    P1->>+ P16: calls
    P16-->>- P1: return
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
    P1->>+ P20: calls
    P20-->>- P1: return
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
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P90: calls
    P90-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P117: calls
    P117-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P120: calls
    P120-->>- P0: return
    P0->>+ P121: calls
    P121-->>- P0: return
    P0->>+ P122: calls
    P122-->>- P0: return
    P0->>+ P123: calls
    P123-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P128: calls
    P128-->>- P0: return
    P0->>+ P129: calls
    P129-->>- P0: return
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[ValueError]] `INFERRED`
- [[.update()]] `INFERRED`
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
- [[.test_out_of_bounds_clipping_to_constant_rejected()]] `INFERRED`

### contains
- [[costmap.py]] `EXTRACTED`

### rationale_for
- [[Loads spatial patch tokens or predictions and constructs a 2D terrain costmap.]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
