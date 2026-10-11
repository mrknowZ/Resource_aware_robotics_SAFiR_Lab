# OPEN

> God node · 168 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as OPEN
    participant P1 as load()
    participant P2 as read_table()
    participant P3 as str
    participant P4 as run()
    participant P5 as cmd_patches()
    participant P6 as main()
    participant P7 as cmd_sync()
    participant P8 as cmd_speed()
    participant P9 as main()
    participant P10 as main()
    participant P11 as main()
    participant P12 as main()
    participant P13 as main()
    participant P14 as main()
    participant P15 as main()
    participant P16 as main()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as main()
    participant P21 as main()
    participant P22 as init_front()
    participant P23 as main()
    participant P24 as main()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as load_track()
    participant P29 as audit()
    participant P30 as test_patches_match_ground_truth_texture()
    participant P31 as maybe_table()
    participant P32 as .__init__()
    participant P33 as .__init__()
    participant P34 as load_events()
    participant P35 as test_track_parallax_correction()
    participant P36 as test_speed_and_slip_recovered()
    participant P37 as load_dino_costmap()
    participant P38 as main()
    participant P39 as main()
    participant P40 as load_backbone()
    participant P41 as build_layers()
    participant P42 as evaluate()
    participant P43 as main()
    participant P44 as cmd_reproduce()
    participant P45 as main()
    participant P46 as main()
    participant P47 as evaluate()
    participant P48 as main()
    participant P49 as load_calib()
    participant P50 as main()
    participant P51 as extract()
    participant P52 as main()
    participant P53 as main()
    participant P54 as main()
    participant P55 as main()
    participant P56 as main()
    participant P57 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P58 as .test_artifact_export_with_varied_parameters()
    participant P59 as .__init__()
    participant P60 as main()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as main()
    participant P65 as main()
    participant P66 as test_export_evaluation_artifacts_generates_all_files()
    participant P67 as model()
    participant P68 as main()
    participant P69 as main()
    participant P70 as main()
    participant P71 as .structure()
    participant P72 as load_passes()
    participant P73 as oof()
    participant P74 as main()
    participant P75 as preds()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as test_e2e_cli_live_evaluation_execution()
    participant P80 as main()
    participant P81 as load_scans()
    participant P82 as lidar_scan_outcomes()
    participant P83 as preds()
    participant P84 as main()
    participant P85 as main()
    participant P86 as preds()
    participant P87 as poses()
    participant P88 as init_drone()
    participant P89 as main()
    participant P90 as main()
    participant P91 as read_active_settings()
    participant P92 as .test_existing_results_json_schema()
    participant P93 as main()
    participant P94 as load_frames()
    participant P95 as .__init__()
    participant P96 as route()
    participant P97 as main()
    participant P98 as main()
    participant P99 as tick()
    participant P100 as tick()
    participant P101 as main()
    participant P102 as .__init__()
    participant P103 as .scan()
    participant P104 as main()
    participant P105 as .__init__()
    participant P106 as sha256()
    participant P107 as convert()
    participant P108 as build()
    participant P109 as main()
    participant P110 as make_fixture()
    participant P111 as build_images_manifest()
    participant P112 as main()
    participant P113 as export_evaluation_artifacts()
    participant P114 as make_hercules_fixture()
    participant P115 as cmd_run()
    participant P116 as make_fixture()
    participant P117 as main()
    participant P118 as .run()
    participant P119 as stage_tables()
    participant P120 as inspect_bag()
    participant P121 as grab()
    participant P122 as cmd_reach_plans()
    participant P123 as main()
    participant P124 as load_layout()
    participant P125 as write_json()
    participant P126 as .add()
    participant P127 as drive()
    participant P128 as main()
    participant P129 as write_csv()
    participant P130 as cmd_score()
    participant P131 as cmd_run()
    participant P132 as main()
    participant P133 as load_frames()
    participant P134 as log_entry()
    participant P135 as main()
    participant P136 as main()
    participant P137 as main()
    participant P138 as main()
    participant P139 as record_process()
    participant P140 as main()
    participant P141 as main()
    participant P142 as run_checked()
    participant P143 as export_control_log()
    participant P144 as main()
    participant P145 as digest()
    participant P146 as main()
    participant P147 as test_views_field_and_dino_path_with_stub()
    participant P148 as .__getitem__()
    participant P149 as _read_space_table()
    participant P150 as read_csv()
    participant P151 as test_view_ranking_projects_xy_not_yx()
    participant P152 as main()
    participant P153 as main()
    participant P154 as main()
    participant P155 as .__getitem__()
    participant P156 as _write_ppm()
    participant P157 as main()
    participant P158 as detect_bumper()
    participant P159 as main()
    participant P160 as patch_m_per_px()
    participant P161 as rebase_pose_file()
    participant P162 as main()
    participant P163 as read_power()
    participant P164 as main()
    participant P165 as load()
    participant P166 as main()
    participant P167 as main()
    participant P168 as sha256()
    participant P169 as _write_power()
    participant P170 as .test_existing_results_latex_table_syntax()
    participant P171 as main()
    participant P172 as write_csv()
    participant P173 as load_rgb()
    participant P174 as _write()
    participant P175 as get_image()
    participant P176 as fig_registration()
    participant P177 as main()
    participant P178 as main()
    participant P179 as open_reader()
    participant P180 as main()
    participant P181 as main()
    participant P182 as main()
    participant P183 as test_score_requires_capture_gates_and_observed_event()
    participant P184 as main()
    participant P185 as patch_features()
    participant P186 as load_poses()
    participant P187 as write_csv()
    participant P188 as feats()
    participant P189 as load()
    participant P190 as windows()
    participant P191 as .__init__()
    participant P192 as main()
    participant P193 as rd()
    participant P194 as load_cal()
    participant P195 as write_json()
    participant P196 as .test_existing_results_png_dpi_and_dimensions()
    participant P197 as .__init__()
    participant P198 as write_csv()
    participant P199 as test_module_is_numpy_only()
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
    P1->>+ P37: calls
    P37-->>- P1: return
    P1->>+ P38: calls
    P38-->>- P1: return
    P1->>+ P4: calls
    P4-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P40: calls
    P40-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P42: calls
    P42-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P11: calls
    P11-->>- P1: return
    P1->>+ P46: calls
    P46-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P47: calls
    P47-->>- P1: return
    P1->>+ P48: calls
    P48-->>- P1: return
    P1->>+ P49: calls
    P49-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P53: calls
    P53-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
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
    P1->>+ P22: calls
    P22-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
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
    P1->>+ P25: calls
    P25-->>- P1: return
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
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P117: calls
    P117-->>- P0: return
    P0->>+ P118: calls
    P118-->>- P0: return
    P0->>+ P45: calls
    P45-->>- P0: return
    P0->>+ P119: calls
    P119-->>- P0: return
    P0->>+ P120: calls
    P120-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P46: calls
    P46-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P48: calls
    P48-->>- P0: return
    P0->>+ P121: calls
    P121-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P122: calls
    P122-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P123: calls
    P123-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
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
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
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
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P56: calls
    P56-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P142: calls
    P142-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P145: calls
    P145-->>- P0: return
    P0->>+ P146: calls
    P146-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P148: calls
    P148-->>- P0: return
    P0->>+ P149: calls
    P149-->>- P0: return
    P0->>+ P150: calls
    P150-->>- P0: return
    P0->>+ P151: calls
    P151-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P152: calls
    P152-->>- P0: return
    P0->>+ P153: calls
    P153-->>- P0: return
    P0->>+ P69: calls
    P69-->>- P0: return
    P0->>+ P154: calls
    P154-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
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
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P85: calls
    P85-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P166: calls
    P166-->>- P0: return
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P168: calls
    P168-->>- P0: return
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
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P170: calls
    P170-->>- P0: return
    P0->>+ P171: calls
    P171-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P173: calls
    P173-->>- P0: return
    P0->>+ P174: calls
    P174-->>- P0: return
    P0->>+ P175: calls
    P175-->>- P0: return
    P0->>+ P176: calls
    P176-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P178: calls
    P178-->>- P0: return
    P0->>+ P97: calls
    P97-->>- P0: return
    P0->>+ P98: calls
    P98-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P179: calls
    P179-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P181: calls
    P181-->>- P0: return
    P0->>+ P182: calls
    P182-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P183: calls
    P183-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P185: calls
    P185-->>- P0: return
    P0->>+ P186: calls
    P186-->>- P0: return
    P0->>+ P187: calls
    P187-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
    P0->>+ P189: calls
    P189-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P193: calls
    P193-->>- P0: return
    P0->>+ P194: calls
    P194-->>- P0: return
    P0->>+ P195: calls
    P195-->>- P0: return
    P0->>+ P196: calls
    P196-->>- P0: return
    P0->>+ P197: calls
    P197-->>- P0: return
    P0->>+ P198: calls
    P198-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
```

## Connections by Relation

### calls
- [[load()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[convert()]] `INFERRED`
- [[build()]] `INFERRED`
- [[main()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[build_images_manifest()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[make_hercules_fixture()]] `INFERRED`
- [[cmd_run()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.run()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[build_detailed_report_2026-10-06.js]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
