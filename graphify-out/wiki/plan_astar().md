# plan_astar()

> God node · 28 connections · [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L74)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as plan_astar()
    participant P1 as ValueError
    participant P2 as load_dino_costmap()
    participant P3 as str
    participant P4 as .update()
    participant P5 as load()
    participant P6 as main()
    participant P7 as .test_non_square_token_counts_raise_runtime_error()
    participant P8 as .test_fixture_without_allow_fixture_prohibited()
    participant P9 as test_load_dino_costmap_from_live_tokens()
    participant P10 as test_load_dino_costmap_from_directory()
    participant P11 as test_load_dino_costmap_with_fixture_weights()
    participant P12 as test_zero_variance_costmap_rejection()
    participant P13 as test_fixture_without_allow_fixture_rejected()
    participant P14 as test_quarantine_data_strictly_rejected()
    participant P15 as test_invalid_shape_tokens_rejected()
    participant P16 as test_nan_tokens_rejected()
    participant P17 as _build_mlp_head()
    participant P18 as .test_strictly_flat_arrays_rejected()
    participant P19 as .test_std_below_min_acceptable_variance_rejected()
    participant P20 as .test_std_exactly_at_threshold_rejected()
    participant P21 as .test_single_pixel_perturbation_rejected()
    participant P22 as .test_out_of_bounds_clipping_to_constant_rejected()
    participant P23 as .test_valid_variance_accepted()
    participant P24 as .test_unsupported_tensor_dimensions()
    participant P25 as .test_nan_and_inf_detection()
    participant P26 as .test_out_of_range_costs_clipping()
    participant P27 as .test_quarantine_path_strictly_prohibited()
    participant P28 as build()
    participant P29 as train()
    participant P30 as load_backbone()
    participant P31 as train()
    participant P32 as evaluate()
    participant P33 as welch_psd()
    participant P34 as main()
    participant P35 as export_evaluation_artifacts()
    participant P36 as compute_mz()
    participant P37 as estimate()
    participant P38 as audit_bag()
    participant P39 as evaluate()
    participant P40 as preprocess()
    participant P41 as load_nadir_camera_intrinsics()
    participant P42 as validate_splits()
    participant P43 as main()
    participant P44 as main()
    participant P45 as stitch_costmap_patches()
    participant P46 as compute_momega()
    participant P47 as grid_size()
    participant P48 as patch_tokens()
    participant P49 as load_manifest()
    participant P50 as build_images_manifest()
    participant P51 as validate_predictions()
    participant P52 as project()
    participant P53 as normalization()
    participant P54 as aligned_patch()
    participant P55 as window_labels()
    participant P56 as .__init__()
    participant P57 as transform()
    participant P58 as errors()
    participant P59 as nadir_world_to_pixel()
    participant P60 as write_pipeline_config()
    participant P61 as time_series()
    participant P62 as interpolate_pose()
    participant P63 as .__init__()
    participant P64 as validate_node_names()
    participant P65 as .receive()
    participant P66 as decode_rgb()
    participant P67 as astar()
    participant P68 as .__getitem__()
    participant P69 as _read_space_table()
    participant P70 as finite_array()
    participant P71 as normalize_namespace()
    participant P72 as resolve_service_name()
    participant P73 as ._validate_configuration()
    participant P74 as rotation()
    participant P75 as load_config()
    participant P76 as cluster()
    participant P77 as .__getitem__()
    participant P78 as interp_1d()
    participant P79 as .__init__()
    participant P80 as .__post_init__()
    participant P81 as .add()
    participant P82 as .test_artifact_export_with_varied_parameters()
    participant P83 as test_astar_optimality_across_randomized_costmaps()
    participant P84 as test_astar_uniform_cost_returns_valid_path()
    participant P85 as test_astar_dino_terrain_cost_chooses_lower_cost_than_uniform()
    participant P86 as test_astar_corner_cutting_prevention()
    participant P87 as test_corner_cutting_diagonal_wall_quadrant_isolation()
    participant P88 as _is_obstacle_cell()
    participant P89 as test_astar_boundary_edges_and_corners()
    participant P90 as test_astar_impassable_barrier_with_passage()
    participant P91 as test_parameter_sweeps_beta()
    participant P92 as test_4_connectivity_vs_8_connectivity()
    participant P93 as test_corner_cutting_checkerboard_complete_isolation()
    participant P94 as test_corner_cutting_checkerboard_with_perimeter_detour()
    participant P95 as test_corner_cutting_anti_diagonal_wall()
    participant P96 as test_corner_cutting_single_corner_policy_toggle()
    participant P97 as test_edge_case_completely_closed_box()
    participant P98 as test_edge_case_single_cell_maze_spiral()
    participant P99 as test_edge_case_start_equals_goal_variations()
    participant P100 as test_edge_case_start_and_goal_in_pockets()
    participant P101 as test_edge_case_minimal_grids()
    participant P102 as test_astar_start_equals_goal()
    participant P103 as test_astar_impassable_barrier_completely_blocked()
    participant P104 as test_astar_out_of_bounds_raises_error()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
    P1->>+ P2: calls
    P2-->>- P1: return
    P2->>+ P3: calls
    P3-->>- P2: return
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P85: calls
    P85-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P90: calls
    P90-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P94: calls
    P94-->>- P0: return
    P0->>+ P95: calls
    P95-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P97: calls
    P97-->>- P0: return
    P0->>+ P98: calls
    P98-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P102: calls
    P102-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
```

## Connections by Relation

### calls
- [[ValueError]] `INFERRED`
- [[.add()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.test_artifact_export_with_varied_parameters()]] `INFERRED`
- [[test_astar_optimality_across_randomized_costmaps()]] `INFERRED`
- [[test_astar_uniform_cost_returns_valid_path()]] `INFERRED`
- [[test_astar_dino_terrain_cost_chooses_lower_cost_than_uniform()]] `INFERRED`
- [[test_astar_corner_cutting_prevention()]] `INFERRED`
- [[test_corner_cutting_diagonal_wall_quadrant_isolation()]] `INFERRED`
- [[_is_obstacle_cell()]] `EXTRACTED`
- [[test_astar_boundary_edges_and_corners()]] `INFERRED`
- [[test_astar_impassable_barrier_with_passage()]] `INFERRED`
- [[test_parameter_sweeps_beta()]] `INFERRED`
- [[test_4_connectivity_vs_8_connectivity()]] `INFERRED`
- [[test_corner_cutting_checkerboard_complete_isolation()]] `INFERRED`
- [[test_corner_cutting_checkerboard_with_perimeter_detour()]] `INFERRED`
- [[test_corner_cutting_anti_diagonal_wall()]] `INFERRED`
- [[test_corner_cutting_single_corner_policy_toggle()]] `INFERRED`
- [[test_edge_case_completely_closed_box()]] `INFERRED`
- [[test_edge_case_single_cell_maze_spiral()]] `INFERRED`

### contains
- [[planner.py]] `EXTRACTED`

### rationale_for
- [[Executes A* path planning on a 2D terrain costmap.      Modes:     - 'uniform':]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
