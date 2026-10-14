# OPEN

> God node · 184 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as OPEN
    participant P1 as load()
    participant P2 as read_table()
    participant P3 as str
    participant P4 as prepare()
    participant P5 as main()
    participant P6 as main()
    participant P7 as main()
    participant P8 as run()
    participant P9 as main()
    participant P10 as main()
    participant P11 as main()
    participant P12 as main()
    participant P13 as main()
    participant P14 as main()
    participant P15 as single_frame_reference()
    participant P16 as stage1()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as deploy_figure()
    participant P21 as drone_features()
    participant P22 as main()
    participant P23 as main()
    participant P24 as main()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as front_features()
    participant P30 as main()
    participant P31 as main()
    participant P32 as init_front()
    participant P33 as main()
    participant P34 as audit()
    participant P35 as motor_energy()
    participant P36 as track_points()
    participant P37 as maybe_table()
    participant P38 as .__init__()
    participant P39 as intrinsics()
    participant P40 as .__init__()
    participant P41 as load_dino_costmap()
    participant P42 as load_backbone()
    participant P43 as main()
    participant P44 as load_calib()
    participant P45 as main()
    participant P46 as build_layers()
    participant P47 as main()
    participant P48 as train()
    participant P49 as evaluate()
    participant P50 as main()
    participant P51 as main()
    participant P52 as main()
    participant P53 as cmd_reproduce()
    participant P54 as main()
    participant P55 as main()
    participant P56 as evaluate()
    participant P57 as main()
    participant P58 as main()
    participant P59 as main()
    participant P60 as main()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as main()
    participant P65 as main()
    participant P66 as main()
    participant P67 as extract()
    participant P68 as dinov2()
    participant P69 as main()
    participant P70 as main()
    participant P71 as main()
    participant P72 as main()
    participant P73 as main()
    participant P74 as main()
    participant P75 as main()
    participant P76 as .test_artifact_export_with_varied_parameters()
    participant P77 as main()
    participant P78 as main()
    participant P79 as main()
    participant P80 as main()
    participant P81 as main()
    participant P82 as main()
    participant P83 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P84 as test_export_evaluation_artifacts_generates_all_files()
    participant P85 as main()
    participant P86 as .__init__()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as model()
    participant P94 as main()
    participant P95 as whole_frame()
    participant P96 as raw_image()
    participant P97 as .structure()
    participant P98 as load_passes()
    participant P99 as main()
    participant P100 as oof()
    participant P101 as main()
    participant P102 as preds()
    participant P103 as test_e2e_cli_live_evaluation_execution()
    participant P104 as load_scans()
    participant P105 as lidar_scan_outcomes()
    participant P106 as preds()
    participant P107 as preds()
    participant P108 as poses()
    participant P109 as init_drone()
    participant P110 as preds()
    participant P111 as main()
    participant P112 as .test_existing_results_json_schema()
    participant P113 as load_frames()
    participant P114 as .__init__()
    participant P115 as pooled_windows()
    participant P116 as route()
    participant P117 as main()
    participant P118 as .__init__()
    participant P119 as .scan()
    participant P120 as .__init__()
    participant P121 as sha256()
    participant P122 as convert()
    participant P123 as build()
    participant P124 as main()
    participant P125 as make_fixture()
    participant P126 as build_images_manifest()
    participant P127 as main()
    participant P128 as export_evaluation_artifacts()
    participant P129 as main()
    participant P130 as make_hercules_fixture()
    participant P131 as grab()
    participant P132 as cmd_run()
    participant P133 as main()
    participant P134 as stage_tables()
    participant P135 as inspect_bag()
    participant P136 as main()
    participant P137 as cmd_reach_plans()
    participant P138 as main()
    participant P139 as main()
    participant P140 as main()
    participant P141 as .add()
    participant P142 as drive()
    participant P143 as main()
    participant P144 as main()
    participant P145 as cmd_score()
    participant P146 as main()
    participant P147 as main()
    participant P148 as cmd_run()
    participant P149 as load_frames()
    participant P150 as log_entry()
    participant P151 as main()
    participant P152 as main()
    participant P153 as main()
    participant P154 as main()
    participant P155 as sha()
    participant P156 as digest()
    participant P157 as record_process()
    participant P158 as main()
    participant P159 as main()
    participant P160 as run_checked()
    participant P161 as export_control_log()
    participant P162 as photo()
    participant P163 as main()
    participant P164 as crop_features()
    participant P165 as main()
    participant P166 as write_json()
    participant P167 as main()
    participant P168 as test_views_field_and_dino_path_with_stub()
    participant P169 as .__getitem__()
    participant P170 as _read_space_table()
    participant P171 as read_csv()
    participant P172 as test_view_ranking_projects_xy_not_yx()
    participant P173 as main()
    participant P174 as main()
    participant P175 as main()
    participant P176 as main()
    participant P177 as main()
    participant P178 as main()
    participant P179 as main()
    participant P180 as .test_existing_results_latex_table_syntax()
    participant P181 as .__getitem__()
    participant P182 as _write_ppm()
    participant P183 as detect_bumper()
    participant P184 as patch_m_per_px()
    participant P185 as rebase_pose_file()
    participant P186 as read_power()
    participant P187 as main()
    participant P188 as load()
    participant P189 as main()
    participant P190 as main()
    participant P191 as _write_power()
    participant P192 as write_csv()
    participant P193 as write_csv()
    participant P194 as load_rgb()
    participant P195 as _write()
    participant P196 as fig_registration()
    participant P197 as load()
    participant P198 as main()
    participant P199 as load()
    participant P200 as open_reader()
    participant P201 as test_score_requires_capture_gates_and_observed_event()
    participant P202 as main()
    participant P203 as patch_features()
    participant P204 as load_poses()
    participant P205 as write_csv()
    participant P206 as feats()
    participant P207 as load()
    participant P208 as windows()
    participant P209 as .__init__()
    participant P210 as rd()
    participant P211 as load_cal()
    participant P212 as frame_lists()
    participant P213 as .test_existing_results_png_dpi_and_dimensions()
    participant P214 as test_module_is_numpy_only()
    participant P215 as set_pic()
    participant P216 as .__init__()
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
    P2->>+ P37: calls
    P37-->>- P2: return
    P2->>+ P38: calls
    P38-->>- P2: return
    P2->>+ P39: calls
    P39-->>- P2: return
    P2->>+ P40: calls
    P40-->>- P2: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P42: calls
    P42-->>- P1: return
    P1->>+ P43: calls
    P43-->>- P1: return
    P1->>+ P6: calls
    P6-->>- P1: return
    P1->>+ P44: calls
    P44-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P46: calls
    P46-->>- P1: return
    P1->>+ P47: calls
    P47-->>- P1: return
    P1->>+ P48: calls
    P48-->>- P1: return
    P1->>+ P9: calls
    P9-->>- P1: return
    P1->>+ P49: calls
    P49-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P53: calls
    P53-->>- P1: return
    P1->>+ P11: calls
    P11-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P54: calls
    P54-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
    P1->>+ P55: calls
    P55-->>- P1: return
    P1->>+ P56: calls
    P56-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P58: calls
    P58-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P59: calls
    P59-->>- P1: return
    P1->>+ P17: calls
    P17-->>- P1: return
    P1->>+ P60: calls
    P60-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P61: calls
    P61-->>- P1: return
    P1->>+ P62: calls
    P62-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
    P1->>+ P63: calls
    P63-->>- P1: return
    P1->>+ P64: calls
    P64-->>- P1: return
    P1->>+ P21: calls
    P21-->>- P1: return
    P1->>+ P22: calls
    P22-->>- P1: return
    P1->>+ P65: calls
    P65-->>- P1: return
    P1->>+ P66: calls
    P66-->>- P1: return
    P1->>+ P23: calls
    P23-->>- P1: return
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
    P1->>+ P26: calls
    P26-->>- P1: return
    P1->>+ P73: calls
    P73-->>- P1: return
    P1->>+ P74: calls
    P74-->>- P1: return
    P1->>+ P75: calls
    P75-->>- P1: return
    P1->>+ P27: calls
    P27-->>- P1: return
    P1->>+ P76: calls
    P76-->>- P1: return
    P1->>+ P77: calls
    P77-->>- P1: return
    P1->>+ P78: calls
    P78-->>- P1: return
    P1->>+ P30: calls
    P30-->>- P1: return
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
    P1->>+ P32: calls
    P32-->>- P1: return
    P1->>+ P90: calls
    P90-->>- P1: return
    P1->>+ P91: calls
    P91-->>- P1: return
    P1->>+ P92: calls
    P92-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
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
    P1->>+ P118: calls
    P118-->>- P1: return
    P1->>+ P119: calls
    P119-->>- P1: return
    P1->>+ P120: calls
    P120-->>- P1: return
    P0->>+ P121: calls
    P121-->>- P0: return
    P0->>+ P122: calls
    P122-->>- P0: return
    P0->>+ P123: calls
    P123-->>- P0: return
    P0->>+ P4: calls
    P4-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P5: calls
    P5-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P44: calls
    P44-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P8: calls
    P8-->>- P0: return
    P0->>+ P45: calls
    P45-->>- P0: return
    P0->>+ P47: calls
    P47-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P128: calls
    P128-->>- P0: return
    P0->>+ P129: calls
    P129-->>- P0: return
    P0->>+ P50: calls
    P50-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P131: calls
    P131-->>- P0: return
    P0->>+ P132: calls
    P132-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P135: calls
    P135-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P136: calls
    P136-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P59: calls
    P59-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P60: calls
    P60-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P137: calls
    P137-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P142: calls
    P142-->>- P0: return
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P69: calls
    P69-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P28: calls
    P28-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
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
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P29: calls
    P29-->>- P0: return
    P0->>+ P153: calls
    P153-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P154: calls
    P154-->>- P0: return
    P0->>+ P80: calls
    P80-->>- P0: return
    P0->>+ P155: calls
    P155-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P156: calls
    P156-->>- P0: return
    P0->>+ P157: calls
    P157-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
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
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P164: calls
    P164-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P90: calls
    P90-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P92: calls
    P92-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P166: calls
    P166-->>- P0: return
    P0->>+ P167: calls
    P167-->>- P0: return
    P0->>+ P168: calls
    P168-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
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
    P0->>+ P95: calls
    P95-->>- P0: return
    P0->>+ P96: calls
    P96-->>- P0: return
    P0->>+ P176: calls
    P176-->>- P0: return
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
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P94: calls
    P94-->>- P0: return
    P0->>+ P178: calls
    P178-->>- P0: return
    P0->>+ P179: calls
    P179-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P181: calls
    P181-->>- P0: return
    P0->>+ P182: calls
    P182-->>- P0: return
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
    P0->>+ P106: calls
    P106-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
    P0->>+ P189: calls
    P189-->>- P0: return
    P0->>+ P107: calls
    P107-->>- P0: return
    P0->>+ P108: calls
    P108-->>- P0: return
    P0->>+ P109: calls
    P109-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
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
    P0->>+ P116: calls
    P116-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P200: calls
    P200-->>- P0: return
    P0->>+ P117: calls
    P117-->>- P0: return
    P0->>+ P201: calls
    P201-->>- P0: return
    P0->>+ P202: calls
    P202-->>- P0: return
    P0->>+ P203: calls
    P203-->>- P0: return
    P0->>+ P204: calls
    P204-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P206: calls
    P206-->>- P0: return
    P0->>+ P207: calls
    P207-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P210: calls
    P210-->>- P0: return
    P0->>+ P211: calls
    P211-->>- P0: return
    P0->>+ P212: calls
    P212-->>- P0: return
    P0->>+ P213: calls
    P213-->>- P0: return
    P0->>+ P214: calls
    P214-->>- P0: return
    P0->>+ P215: calls
    P215-->>- P0: return
    P0->>+ P216: calls
    P216-->>- P0: return
```

## Connections by Relation

### calls
- [[load()]] `INFERRED`
- [[sha256()]] `INFERRED`
- [[convert()]] `INFERRED`
- [[build()]] `INFERRED`
- [[prepare()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[build_images_manifest()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_calib()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[build_detailed_report_2026-10-06.js]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
