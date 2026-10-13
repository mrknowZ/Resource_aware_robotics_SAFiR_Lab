# save()

> God node · 47 connections · [/home/holetown/resource_aware_exploration/scripts/pc_figures.py](file:///home/holetown/resource_aware_exploration/scripts/pc_figures.py#L38)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as save()
    participant P1 as close()
    participant P2 as main()
    participant P3 as str
    participant P4 as OPEN
    participant P5 as path
    participant P6 as guard_outputs()
    participant P7 as .update()
    participant P8 as write()
    participant P9 as now()
    participant P10 as .pose()
    participant P11 as .poll()
    participant P12 as PathFollower
    participant P13 as gimbal_relative()
    participant P14 as qmul()
    participant P15 as speed_command()
    participant P16 as optical_axis_tilt_deg()
    participant P17 as q_axis()
    participant P18 as .initial_heading()
    participant P19 as wheel_energy_build_info()
    participant P20 as wait_ready()
    participant P21 as wheel_energy_line()
    participant P22 as .point_at()
    participant P23 as lane_reference()
    participant P24 as yaw_of()
    participant P25 as export_evaluation_artifacts()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as main()
    participant P30 as main()
    participant P31 as main()
    participant P32 as deploy_figure()
    participant P33 as main()
    participant P34 as main()
    participant P35 as drive()
    participant P36 as main()
    participant P37 as main()
    participant P38 as report()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as main()
    participant P43 as main()
    participant P44 as stage_media()
    participant P45 as fig2()
    participant P46 as main()
    participant P47 as plot_plans()
    participant P48 as fig3()
    participant P49 as fig_bars()
    participant P50 as fig_scatter()
    participant P51 as save()
    participant P52 as fig1()
    participant P53 as _figures()
    participant P54 as port_open()
    participant P55 as plot_validation()
    participant P56 as wait_port()
    participant P57 as port_open()
    participant P58 as build()
    participant P59 as prepare()
    participant P60 as run()
    participant P61 as make_fixture()
    participant P62 as train()
    participant P63 as train()
    participant P64 as main()
    participant P65 as main()
    participant P66 as cmd_patches()
    participant P67 as train()
    participant P68 as make_hercules_fixture()
    participant P69 as measure()
    participant P70 as main()
    participant P71 as annotate()
    participant P72 as main()
    participant P73 as main()
    participant P74 as main()
    participant P75 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P76 as photo()
    participant P77 as main()
    participant P78 as test_views_field_and_dino_path_with_stub()
    participant P79 as test_view_ranking_projects_xy_not_yx()
    participant P80 as main()
    participant P81 as main()
    participant P82 as test_e2e_cli_zero_variance_rejected()
    participant P83 as .test_zero_variance_input_exit_code_2()
    participant P84 as .test_non_finite_input_exit_code_1()
    participant P85 as .test_start_inside_obstacle_exit_code_3()
    participant P86 as .test_unreachable_goal_exit_code_3()
    participant P87 as .test_valid_execution_with_allow_fixture_exit_code_0()
    participant P88 as test_camera_mount_translation_changes_projection()
    participant P89 as test_manifest_tilt_option_with_level_poses_equals_default()
    participant P90 as test_husky_track_ground_uses_track_height()
    participant P91 as fig_registration()
    participant P92 as fig_scatter()
    participant P93 as .test_non_square_token_counts_raise_runtime_error()
    participant P94 as .test_fixture_without_allow_fixture_prohibited()
    participant P95 as test_zero_variance_costmap_rejection()
    participant P96 as test_invalid_shape_tokens_rejected()
    participant P97 as test_nan_tokens_rejected()
    participant P98 as fig_labels()
    participant P99 as fig_forest()
    P0->>+ P1: calls
    P1-->>- P0: return
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P25: calls
    P25-->>- P1: return
    P1->>+ P26: calls
    P26-->>- P1: return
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
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P59: calls
    P59-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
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
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P36: calls
    P36-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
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
```

## Connections by Relation

### calls
- [[close()]] `INFERRED`
- [[build()]] `INFERRED`
- [[prepare()]] `INFERRED`
- [[run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[train()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[cmd_patches()]] `INFERRED`
- [[train()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[measure()]] `INFERRED`
- [[main()]] `INFERRED`
- [[annotate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[pc_figures.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
