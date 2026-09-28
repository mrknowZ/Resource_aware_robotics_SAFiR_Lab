# load()

> God node · 23 connections · [/home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py](file:///home/holetown/resource_aware_exploration/scripts/field/analyze_outdoor_session.py#L39)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load()
    participant P1 as load_dino_costmap()
    participant P2 as str
    participant P3 as convert()
    participant P4 as .run()
    participant P5 as build()
    participant P6 as .run_cli()
    participant P7 as train()
    participant P8 as load_backbone()
    participant P9 as train()
    participant P10 as main()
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
    participant P21 as main()
    participant P22 as stage()
    participant P23 as main()
    participant P24 as build_images_manifest()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as _run_cli()
    participant P30 as main()
    participant P31 as sh()
    participant P32 as step_labels()
    participant P33 as main()
    participant P34 as ._check_velocity()
    participant P35 as import_skeletal_source()
    participant P36 as collect_report()
    participant P37 as write_report()
    participant P38 as analyse()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as test_export_evaluation_artifacts_generates_all_files()
    participant P43 as build_backbone_metadata()
    participant P44 as ._consume_response()
    participant P45 as finish()
    participant P46 as md_cell()
    participant P47 as first_git_date()
    participant P48 as source_hashes()
    participant P49 as main()
    participant P50 as main()
    participant P51 as .lidar_ground_estimate()
    participant P52 as check_run()
    participant P53 as step_models()
    participant P54 as test_argv_preserves_spaces_without_shell_eval()
    participant P55 as test_blocked_preflight_cannot_start_recorder()
    participant P56 as test_scripted_import_does_not_certify_unknown_clock()
    participant P57 as test_e2e_cli_live_evaluation_execution()
    participant P58 as test_e2e_cli_zero_variance_rejected()
    participant P59 as .test_zero_variance_input_exit_code_2()
    participant P60 as .test_non_finite_input_exit_code_1()
    participant P61 as .test_start_inside_obstacle_exit_code_3()
    participant P62 as .test_unreachable_goal_exit_code_3()
    participant P63 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P64 as test_visualize_invalid_costmap_raises()
    participant P65 as finish()
    participant P66 as main()
    participant P67 as main()
    participant P68 as main()
    participant P69 as main()
    participant P70 as crash_report()
    participant P71 as state_worker()
    participant P72 as main()
    participant P73 as main()
    participant P74 as main()
    participant P75 as main()
    participant P76 as git_commit()
    participant P77 as step_dataset()
    participant P78 as recorder_command()
    participant P79 as source_provenance()
    participant P80 as test_e2e_cli_quarantine_path_rejected()
    participant P81 as test_visualize_start_equals_goal()
    participant P82 as test_load_dino_costmap_from_live_tokens()
    participant P83 as test_load_dino_costmap_from_directory()
    participant P84 as test_load_dino_costmap_with_fixture_weights()
    participant P85 as test_fixture_without_allow_fixture_rejected()
    participant P86 as test_quarantine_data_strictly_rejected()
    participant P87 as main()
    participant P88 as run()
    participant P89 as fmt_num()
    participant P90 as session_gate_summary()
    participant P91 as main()
    participant P92 as main()
    participant P93 as main()
    participant P94 as get_pose_and_state()
    participant P95 as .do_GET()
    participant P96 as main()
    participant P97 as step_bootstrap()
    participant P98 as test_recorder_gracefully_stops_only_its_child()
    participant P99 as tick()
    participant P100 as run_all_adversarial_tests()
    participant P101 as main()
    participant P102 as find_drone_image_dir()
    participant P103 as .takeoff_callback()
    participant P104 as generate_launch_description()
    participant P105 as main()
    participant P106 as main()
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
    participant P130 as evaluate()
    participant P131 as evaluate()
    participant P132 as main()
    participant P133 as extract()
    participant P134 as .test_artifact_export_with_varied_parameters()
    participant P135 as read_csv()
    participant P136 as model()
    participant P137 as main()
    participant P138 as .test_existing_results_json_schema()
    participant P139 as main()
    participant P140 as .__init__()
    participant P141 as tick()
    participant P142 as tick()
    participant P143 as read_active_settings()
    participant P144 as main()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P4: calls
    P4-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P112: calls
    P112-->>- P1: return
    P1->>+ P113: calls
    P113-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P114: calls
    P114-->>- P1: return
    P1->>+ P115: calls
    P115-->>- P1: return
    P1->>+ P82: calls
    P82-->>- P1: return
    P1->>+ P83: calls
    P83-->>- P1: return
    P1->>+ P84: calls
    P84-->>- P1: return
    P1->>+ P116: calls
    P116-->>- P1: return
    P1->>+ P85: calls
    P85-->>- P1: return
    P1->>+ P86: calls
    P86-->>- P1: return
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
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P131: calls
    P131-->>- P0: return
    P0->>+ P132: calls
    P132-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P135: calls
    P135-->>- P0: return
    P0->>+ P42: calls
    P42-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P137: calls
    P137-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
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
```

## Connections by Relation

### calls
- [[load_dino_costmap()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[main()]] `EXTRACTED`
- [[extract()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.test_artifact_export_with_varied_parameters()]] `INFERRED`
- [[read_csv()]] `INFERRED`
- [[test_export_evaluation_artifacts_generates_all_files()]] `INFERRED`
- [[model()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_e2e_cli_live_evaluation_execution()]] `INFERRED`
- [[.test_existing_results_json_schema()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[tick()]] `INFERRED`
- [[tick()]] `INFERRED`

### contains
- [[analyze_outdoor_session.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
