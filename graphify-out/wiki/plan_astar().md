# plan_astar()

> God node · 28 connections · [/home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py](file:///home/holetown/resource_aware_exploration/experiments/wp5_evaluation/planner.py#L74)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as plan_astar()
    participant P1 as ValueError
    participant P2 as run()
    participant P3 as str
    participant P4 as save()
    participant P5 as sha256()
    participant P6 as grid()
    participant P7 as .run_cli()
    participant P8 as main()
    participant P9 as main()
    participant P10 as aligned_patch()
    participant P11 as Predictor
    participant P12 as main()
    participant P13 as main()
    participant P14 as _run_cli()
    participant P15 as dijkstra()
    participant P16 as path_profile()
    participant P17 as sh()
    participant P18 as load_frames()
    participant P19 as surface_map()
    participant P20 as wait_for_gpu()
    participant P21 as run_checked()
    participant P22 as cmd_run()
    participant P23 as fuse_footprints()
    participant P24 as .cell_of()
    participant P25 as path_label_fractions()
    participant P26 as test_views_field_and_dino_path_with_stub()
    participant P27 as first_git_date()
    participant P28 as git_tracked_counts()
    participant P29 as unreal_processes()
    participant P30 as straight_path()
    participant P31 as .xy_of()
    participant P32 as test_paper_table1_paired_comparison()
    participant P33 as main()
    participant P34 as port_owners()
    participant P35 as main()
    participant P36 as main()
    participant P37 as patch_inside()
    participant P38 as git_commit()
    participant P39 as _get_git_commit()
    participant P40 as ground_footprint()
    participant P41 as rec_status_loop()
    participant P42 as truth_medians()
    participant P43 as main()
    participant P44 as build()
    participant P45 as load_dino_costmap()
    participant P46 as main()
    participant P47 as build_images_manifest()
    participant P48 as main()
    participant P49 as train()
    participant P50 as load_backbone()
    participant P51 as train()
    participant P52 as main()
    participant P53 as evaluate()
    participant P54 as export_evaluation_artifacts()
    participant P55 as welch_psd()
    participant P56 as compute_mz()
    participant P57 as nadir_world_to_pixel()
    participant P58 as estimate()
    participant P59 as audit_bag()
    participant P60 as compute_mp_sim()
    participant P61 as evaluate()
    participant P62 as load_nadir_camera_intrinsics()
    participant P63 as tilted_world_to_pixel()
    participant P64 as compute_momega()
    participant P65 as preprocess()
    participant P66 as depth_heights()
    participant P67 as validate_splits()
    participant P68 as main()
    participant P69 as main()
    participant P70 as stitch_costmap_patches()
    participant P71 as grid_size()
    participant P72 as patch_tokens()
    participant P73 as load_manifest()
    participant P74 as load_samples()
    participant P75 as make_kfold()
    participant P76 as interpolate_ned_pose()
    participant P77 as quat_wxyz_to_matrix()
    participant P78 as camera_world_to_pixel()
    participant P79 as .add()
    participant P80 as make_explicit_folds()
    participant P81 as validate_predictions()
    participant P82 as project()
    participant P83 as .__init__()
    participant P84 as ._init_paper()
    participant P85 as normalization()
    participant P86 as window_labels()
    participant P87 as .__init__()
    participant P88 as transform()
    participant P89 as _val_split()
    participant P90 as ground_pixel_height()
    participant P91 as .__getitem__()
    participant P92 as errors()
    participant P93 as quat_wxyz_to_matrix()
    participant P94 as write_pipeline_config()
    participant P95 as time_series()
    participant P96 as interpolate_pose()
    participant P97 as .__init__()
    participant P98 as validate_node_names()
    participant P99 as .receive()
    participant P100 as decode_rgb()
    participant P101 as astar()
    participant P102 as .__getitem__()
    participant P103 as _read_space_table()
    participant P104 as finite_array()
    participant P105 as normalize_namespace()
    participant P106 as resolve_service_name()
    participant P107 as ._validate_configuration()
    participant P108 as rotation()
    participant P109 as load_config()
    participant P110 as cluster()
    participant P111 as interp_1d()
    participant P112 as .__init__()
    participant P113 as _resolve()
    participant P114 as nadir_world_to_pixel()
    participant P115 as .__init__()
    participant P116 as .__init__()
    participant P117 as .__post_init__()
    participant P118 as .add()
    participant P119 as .test_artifact_export_with_varied_parameters()
    participant P120 as main()
    participant P121 as test_astar_optimality_across_randomized_costmaps()
    participant P122 as test_astar_uniform_cost_returns_valid_path()
    participant P123 as test_astar_dino_terrain_cost_chooses_lower_cost_than_uniform()
    participant P124 as test_astar_corner_cutting_prevention()
    participant P125 as test_corner_cutting_diagonal_wall_quadrant_isolation()
    participant P126 as _is_obstacle_cell()
    participant P127 as test_astar_boundary_edges_and_corners()
    participant P128 as test_astar_impassable_barrier_with_passage()
    participant P129 as test_parameter_sweeps_beta()
    participant P130 as test_4_connectivity_vs_8_connectivity()
    participant P131 as test_corner_cutting_checkerboard_complete_isolation()
    participant P132 as test_corner_cutting_checkerboard_with_perimeter_detour()
    participant P133 as test_corner_cutting_anti_diagonal_wall()
    participant P134 as test_corner_cutting_single_corner_policy_toggle()
    participant P135 as test_edge_case_completely_closed_box()
    participant P136 as test_edge_case_single_cell_maze_spiral()
    participant P137 as test_edge_case_start_equals_goal_variations()
    participant P138 as test_edge_case_start_and_goal_in_pockets()
    participant P139 as test_edge_case_minimal_grids()
    participant P140 as test_astar_start_equals_goal()
    participant P141 as test_astar_impassable_barrier_completely_blocked()
    participant P142 as test_astar_out_of_bounds_raises_error()
    P0->>+ P1: calls
    P1-->>- P0: return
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
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P10: calls
    P10-->>- P1: return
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
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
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
    P1->>+ P24: calls
    P24-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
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
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P131: calls
    P131-->>- P0: return
    P0->>+ P132: calls
    P132-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P135: calls
    P135-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P137: calls
    P137-->>- P0: return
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
```

## Connections by Relation

### calls
- [[ValueError]] `INFERRED`
- [[.add()]] `INFERRED`
- [[.test_artifact_export_with_varied_parameters()]] `INFERRED`
- [[main()]] `INFERRED`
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
