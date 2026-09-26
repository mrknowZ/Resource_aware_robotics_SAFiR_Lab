# Parameters

> God node · 23 connections · [/home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py](file:///home/holetown/resource_aware_exploration/ros2_ws/src/terrain_geometry/terrain_geometry/core.py#L13)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as Parameters
    participant P1 as train()
    participant P2 as str
    participant P3 as convert()
    participant P4 as load_dino_costmap()
    participant P5 as .run()
    participant P6 as build()
    participant P7 as .run_cli()
    participant P8 as train()
    participant P9 as main()
    participant P10 as .sample()
    participant P11 as export_evaluation_artifacts()
    participant P12 as load_backbone()
    participant P13 as ._poll_entry()
    participant P14 as main()
    participant P15 as .connect()
    participant P16 as inspect_bag()
    participant P17 as load_nadir_camera_intrinsics()
    participant P18 as main()
    participant P19 as main()
    participant P20 as stage()
    participant P21 as build_images_manifest()
    participant P22 as main()
    participant P23 as main()
    participant P24 as _run_cli()
    participant P25 as main()
    participant P26 as main()
    participant P27 as ._check_velocity()
    participant P28 as import_skeletal_source()
    participant P29 as collect_report()
    participant P30 as write_report()
    participant P31 as main()
    participant P32 as main()
    participant P33 as main()
    participant P34 as build_backbone_metadata()
    participant P35 as ._consume_response()
    participant P36 as finish()
    participant P37 as md_cell()
    participant P38 as first_git_date()
    participant P39 as source_hashes()
    participant P40 as main()
    participant P41 as .lidar_ground_estimate()
    participant P42 as check_run()
    participant P43 as test_argv_preserves_spaces_without_shell_eval()
    participant P44 as test_blocked_preflight_cannot_start_recorder()
    participant P45 as test_scripted_import_does_not_certify_unknown_clock()
    participant P46 as test_e2e_cli_zero_variance_rejected()
    participant P47 as .test_zero_variance_input_exit_code_2()
    participant P48 as .test_non_finite_input_exit_code_1()
    participant P49 as .test_start_inside_obstacle_exit_code_3()
    participant P50 as .test_unreachable_goal_exit_code_3()
    participant P51 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P52 as test_export_evaluation_artifacts_generates_all_files()
    participant P53 as test_visualize_invalid_costmap_raises()
    participant P54 as finish()
    participant P55 as main()
    participant P56 as main()
    participant P57 as main()
    participant P58 as main()
    participant P59 as crash_report()
    participant P60 as state_worker()
    participant P61 as main()
    participant P62 as main()
    participant P63 as recorder_command()
    participant P64 as source_provenance()
    participant P65 as test_e2e_cli_live_evaluation_execution()
    participant P66 as test_e2e_cli_quarantine_path_rejected()
    participant P67 as test_visualize_start_equals_goal()
    participant P68 as test_load_dino_costmap_from_live_tokens()
    participant P69 as test_load_dino_costmap_from_directory()
    participant P70 as test_load_dino_costmap_with_fixture_weights()
    participant P71 as test_fixture_without_allow_fixture_rejected()
    participant P72 as test_quarantine_data_strictly_rejected()
    participant P73 as main()
    participant P74 as run()
    participant P75 as fmt_num()
    participant P76 as session_gate_summary()
    participant P77 as main()
    participant P78 as main()
    participant P79 as get_pose_and_state()
    participant P80 as .do_GET()
    participant P81 as test_recorder_gracefully_stops_only_its_child()
    participant P82 as tick()
    participant P83 as run_all_adversarial_tests()
    participant P84 as main()
    participant P85 as find_drone_image_dir()
    participant P86 as .takeoff_callback()
    participant P87 as generate_launch_description()
    participant P88 as .do_GET()
    participant P89 as .takeoff_cb()
    participant P90 as .land_cb()
    participant P91 as .land_callback()
    participant P92 as .__init__()
    participant P93 as ValueError
    participant P94 as save()
    participant P95 as sha256()
    participant P96 as Patches
    participant P97 as grid_size()
    participant P98 as load_manifest()
    participant P99 as build_model()
    participant P100 as normalization()
    participant P101 as errors()
    participant P102 as predictions()
    participant P103 as main()
    participant P104 as TerrainMapper
    participant P105 as test_model_scalar_output_and_frozen_backbone()
    participant P106 as test_real_model_loading_and_features()
    participant P107 as test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape()
    participant P108 as .__init__()
    participant P109 as test_surface_mesh_generation()
    participant P110 as .__init__()
    participant P111 as test_invalid_parameters_and_bounds()
    participant P112 as test_estimate_flat_ground()
    participant P113 as test_estimate_steep_slope_obstacle()
    participant P114 as test_estimate_step_discontinuity()
    participant P115 as Passive PointCloud2 -> geometric layers. Never publishes control commands.
    participant P116 as Explicit analytic fixtures; these are not field or simulator results.
    participant P117 as Unit tests for terrain_geometry.core and terrain_geometry.visualization.
    participant P118 as .__init__()
    participant P119 as .__init__()
    participant P120 as test_parameters_validation()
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
    P2->>+ P6: calls
    P6-->>- P2: return
    P2->>+ P7: calls
    P7-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P1->>+ P93: calls
    P93-->>- P1: return
    P1->>+ P94: calls
    P94-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P101: calls
    P101-->>- P1: return
    P1->>+ P102: calls
    P102-->>- P1: return
    P1->>+ P103: calls
    P103-->>- P1: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P104: uses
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
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P115: uses
    P115-->>- P0: return
    P0->>+ P116: uses
    P116-->>- P0: return
    P0->>+ P117: uses
    P117-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P120: calls
    P120-->>- P0: return
```

## Connections by Relation

### calls
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[main()]] `INFERRED`
- [[test_model_scalar_output_and_frozen_backbone()]] `INFERRED`
- [[test_real_model_loading_and_features()]] `INFERRED`
- [[test_real_pinned_checkpoint_loads_and_produces_expected_feature_shape()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[test_surface_mesh_generation()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[test_invalid_parameters_and_bounds()]] `INFERRED`
- [[test_estimate_flat_ground()]] `INFERRED`
- [[test_estimate_steep_slope_obstacle()]] `INFERRED`
- [[test_estimate_step_discontinuity()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[.__init__()]] `INFERRED`
- [[test_parameters_validation()]] `INFERRED`

### contains
- [[core.py]] `EXTRACTED`

### method
- [[.__post_init__()]] `EXTRACTED`

### uses
- [[TerrainMapper]] `INFERRED`
- [[Passive PointCloud2 -> geometric layers. Never publishes control commands.]] `INFERRED`
- [[Explicit analytic fixtures; these are not field or simulator results.]] `INFERRED`
- [[Unit tests for terrain_geometry.core and terrain_geometry.visualization.]] `INFERRED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
