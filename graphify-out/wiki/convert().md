# convert()

> God node · 28 connections · [/home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py](file:///home/holetown/resource_aware_exploration/ml/aerial_features/hercules_import.py#L391)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as convert()
    participant P1 as str
    participant P2 as load_dino_costmap()
    participant P3 as ValueError
    participant P4 as .update()
    participant P5 as main()
    participant P6 as .test_non_square_token_counts_raise_runtime_error()
    participant P7 as .test_fixture_without_allow_fixture_prohibited()
    participant P8 as test_load_dino_costmap_from_live_tokens()
    participant P9 as test_load_dino_costmap_from_directory()
    participant P10 as test_load_dino_costmap_with_fixture_weights()
    participant P11 as test_zero_variance_costmap_rejection()
    participant P12 as test_fixture_without_allow_fixture_rejected()
    participant P13 as test_quarantine_data_strictly_rejected()
    participant P14 as test_invalid_shape_tokens_rejected()
    participant P15 as test_nan_tokens_rejected()
    participant P16 as _build_mlp_head()
    participant P17 as .test_strictly_flat_arrays_rejected()
    participant P18 as .test_std_below_min_acceptable_variance_rejected()
    participant P19 as .test_std_exactly_at_threshold_rejected()
    participant P20 as .test_single_pixel_perturbation_rejected()
    participant P21 as .test_out_of_bounds_clipping_to_constant_rejected()
    participant P22 as .test_valid_variance_accepted()
    participant P23 as .test_unsupported_tensor_dimensions()
    participant P24 as .test_nan_and_inf_detection()
    participant P25 as .test_out_of_range_costs_clipping()
    participant P26 as .test_quarantine_path_strictly_prohibited()
    participant P27 as build()
    participant P28 as .run()
    participant P29 as .run_cli()
    participant P30 as train()
    participant P31 as train()
    participant P32 as main()
    participant P33 as .sample()
    participant P34 as export_evaluation_artifacts()
    participant P35 as load_backbone()
    participant P36 as ._poll_entry()
    participant P37 as main()
    participant P38 as .connect()
    participant P39 as inspect_bag()
    participant P40 as load_nadir_camera_intrinsics()
    participant P41 as main()
    participant P42 as stage()
    participant P43 as build_images_manifest()
    participant P44 as main()
    participant P45 as main()
    participant P46 as _run_cli()
    participant P47 as main()
    participant P48 as main()
    participant P49 as ._check_velocity()
    participant P50 as import_skeletal_source()
    participant P51 as collect_report()
    participant P52 as write_report()
    participant P53 as main()
    participant P54 as main()
    participant P55 as build_backbone_metadata()
    participant P56 as ._consume_response()
    participant P57 as finish()
    participant P58 as source_hashes()
    participant P59 as main()
    participant P60 as .lidar_ground_estimate()
    participant P61 as test_argv_preserves_spaces_without_shell_eval()
    participant P62 as test_blocked_preflight_cannot_start_recorder()
    participant P63 as test_scripted_import_does_not_certify_unknown_clock()
    participant P64 as test_e2e_cli_zero_variance_rejected()
    participant P65 as .test_zero_variance_input_exit_code_2()
    participant P66 as .test_non_finite_input_exit_code_1()
    participant P67 as .test_start_inside_obstacle_exit_code_3()
    participant P68 as .test_unreachable_goal_exit_code_3()
    participant P69 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P70 as test_export_evaluation_artifacts_generates_all_files()
    participant P71 as test_visualize_invalid_costmap_raises()
    participant P72 as finish()
    participant P73 as main()
    participant P74 as main()
    participant P75 as main()
    participant P76 as main()
    participant P77 as state_worker()
    participant P78 as main()
    participant P79 as main()
    participant P80 as check_run()
    participant P81 as recorder_command()
    participant P82 as source_provenance()
    participant P83 as test_e2e_cli_live_evaluation_execution()
    participant P84 as test_e2e_cli_quarantine_path_rejected()
    participant P85 as test_visualize_start_equals_goal()
    participant P86 as main()
    participant P87 as run()
    participant P88 as main()
    participant P89 as main()
    participant P90 as get_pose_and_state()
    participant P91 as .do_GET()
    participant P92 as test_recorder_gracefully_stops_only_its_child()
    participant P93 as tick()
    participant P94 as run_all_adversarial_tests()
    participant P95 as main()
    participant P96 as find_drone_image_dir()
    participant P97 as .takeoff_callback()
    participant P98 as generate_launch_description()
    participant P99 as .do_GET()
    participant P100 as .takeoff_cb()
    participant P101 as .land_cb()
    participant P102 as .land_callback()
    participant P103 as .__init__()
    participant P104 as main()
    participant P105 as aligned_patch()
    participant P106 as read_imu_txt()
    participant P107 as read_pose_world_frame()
    participant P108 as main()
    participant P109 as .__getitem__()
    participant P110 as test_hercules_import_feeds_pipeline_build()
    participant P111 as convert_pose_table()
    participant P112 as convert_imu_table()
    participant P113 as main()
    participant P114 as .__getitem__()
    participant P115 as test_fixture_domain_rejected_for_real_config()
    participant P116 as grab()
    participant P117 as get_image()
    participant P118 as test_missing_husky_imu_raises()
    participant P119 as test_missing_drone_images_raises()
    participant P120 as test_gravity_sign_warning_flagged()
    participant P121 as write_csv()
    participant P122 as write_provenance_files()
    participant P123 as patch_features()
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
    P1->>+ P27: calls
    P27-->>- P1: return
    P1->>+ P28: calls
    P28-->>- P1: return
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
    P1->>+ P5: calls
    P5-->>- P1: return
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
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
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
    P0->>+ P37: calls
    P37-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P43: calls
    P43-->>- P0: return
    P0->>+ P45: calls
    P45-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P105: calls
    P105-->>- P0: return
    P0->>+ P106: calls
    P106-->>- P0: return
    P0->>+ P107: calls
    P107-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P109: calls
    P109-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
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
```

## Connections by Relation

### calls
- [[str]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_nadir_camera_intrinsics()]] `EXTRACTED`
- [[build_images_manifest()]] `EXTRACTED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[aligned_patch()]] `INFERRED`
- [[read_imu_txt()]] `EXTRACTED`
- [[read_pose_world_frame()]] `EXTRACTED`
- [[main()]] `INFERRED`
- [[.__getitem__()]] `INFERRED`
- [[test_hercules_import_feeds_pipeline_build()]] `INFERRED`
- [[convert_pose_table()]] `EXTRACTED`
- [[convert_imu_table()]] `EXTRACTED`
- [[main()]] `EXTRACTED`
- [[main()]] `INFERRED`
- [[.__getitem__()]] `INFERRED`
- [[test_fixture_domain_rejected_for_real_config()]] `INFERRED`
- [[find_drone_image_dir()]] `EXTRACTED`
- [[grab()]] `INFERRED`

### contains
- [[hercules_import.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
