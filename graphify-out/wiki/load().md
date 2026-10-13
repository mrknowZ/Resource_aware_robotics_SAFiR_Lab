# load()

> God node · 111 connections · [/home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py](file:///home/holetown/resource_aware_exploration/scripts/field/audit_sites_driving.py#L49)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load()
    participant P1 as OPEN
    participant P2 as sha256()
    participant P3 as path
    participant P4 as .update()
    participant P5 as build()
    participant P6 as run()
    participant P7 as train()
    participant P8 as train()
    participant P9 as load_backbone()
    participant P10 as build_gltf()
    participant P11 as main()
    participant P12 as evaluate()
    participant P13 as inspect_bag()
    participant P14 as main()
    participant P15 as evaluate()
    participant P16 as main()
    participant P17 as main()
    participant P18 as main()
    participant P19 as main()
    participant P20 as main()
    participant P21 as .add()
    participant P22 as main()
    participant P23 as load_frames()
    participant P24 as step_labels()
    participant P25 as main()
    participant P26 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P27 as read_binary_stl()
    participant P28 as sha256_file()
    participant P29 as main()
    participant P30 as .__init__()
    participant P31 as sha()
    participant P32 as main()
    participant P33 as digest()
    participant P34 as main()
    participant P35 as .__getitem__()
    participant P36 as source_hashes()
    participant P37 as spatial_roles()
    participant P38 as build_backbone_metadata()
    participant P39 as .__getitem__()
    participant P40 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P41 as hash_rank()
    participant P42 as main()
    participant P43 as sha()
    participant P44 as sha()
    participant P45 as convert()
    participant P46 as prepare()
    participant P47 as main()
    participant P48 as make_fixture()
    participant P49 as main()
    participant P50 as build_images_manifest()
    participant P51 as main()
    participant P52 as load_calib()
    participant P53 as main()
    participant P54 as main()
    participant P55 as run()
    participant P56 as export_evaluation_artifacts()
    participant P57 as main()
    participant P58 as main()
    participant P59 as main()
    participant P60 as grab()
    participant P61 as main()
    participant P62 as make_hercules_fixture()
    participant P63 as cmd_run()
    participant P64 as main()
    participant P65 as make_fixture()
    participant P66 as main()
    participant P67 as .run()
    participant P68 as main()
    participant P69 as main()
    participant P70 as stage_tables()
    participant P71 as main()
    participant P72 as main()
    participant P73 as main()
    participant P74 as stage1()
    participant P75 as main()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as drone_features()
    participant P80 as main()
    participant P81 as main()
    participant P82 as main()
    participant P83 as main()
    participant P84 as main()
    participant P85 as write_json()
    participant P86 as main()
    participant P87 as cmd_reach_plans()
    participant P88 as main()
    participant P89 as single_frame_reference()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as main()
    participant P94 as main()
    participant P95 as main()
    participant P96 as main()
    participant P97 as main()
    participant P98 as load_layout()
    participant P99 as main()
    participant P100 as drive()
    participant P101 as main()
    participant P102 as main()
    participant P103 as main()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as main()
    participant P108 as main()
    participant P109 as main()
    participant P110 as main()
    participant P111 as main()
    participant P112 as main()
    participant P113 as main()
    participant P114 as main()
    participant P115 as write_csv()
    participant P116 as cmd_score()
    participant P117 as main()
    participant P118 as main()
    participant P119 as main()
    participant P120 as cmd_run()
    participant P121 as log_entry()
    participant P122 as main()
    participant P123 as main()
    participant P124 as front_features()
    participant P125 as main()
    participant P126 as main()
    participant P127 as main()
    participant P128 as main()
    participant P129 as main()
    participant P130 as main()
    participant P131 as record_process()
    participant P132 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P133 as .test_artifact_export_with_varied_parameters()
    participant P134 as main()
    participant P135 as main()
    participant P136 as run_checked()
    participant P137 as export_control_log()
    participant P138 as main()
    participant P139 as crop_features()
    participant P140 as main()
    participant P141 as main()
    participant P142 as main()
    participant P143 as main()
    participant P144 as init_front()
    participant P145 as main()
    participant P146 as main()
    participant P147 as main()
    participant P148 as test_views_field_and_dino_path_with_stub()
    participant P149 as test_export_evaluation_artifacts_generates_all_files()
    participant P150 as _read_space_table()
    participant P151 as read_csv()
    participant P152 as test_view_ranking_projects_xy_not_yx()
    participant P153 as main()
    participant P154 as main()
    participant P155 as main()
    participant P156 as whole_frame()
    participant P157 as raw_image()
    participant P158 as main()
    participant P159 as load_passes()
    participant P160 as main()
    participant P161 as oof()
    participant P162 as main()
    participant P163 as preds()
    participant P164 as main()
    participant P165 as main()
    participant P166 as main()
    participant P167 as main()
    participant P168 as main()
    participant P169 as test_e2e_cli_live_evaluation_execution()
    participant P170 as _write_ppm()
    participant P171 as detect_bumper()
    participant P172 as patch_m_per_px()
    participant P173 as rebase_pose_file()
    participant P174 as main()
    participant P175 as read_power()
    participant P176 as main()
    participant P177 as preds()
    participant P178 as load()
    participant P179 as main()
    participant P180 as sha256()
    participant P181 as preds()
    participant P182 as poses()
    participant P183 as init_drone()
    participant P184 as main()
    participant P185 as preds()
    participant P186 as main()
    participant P187 as test_patches_match_ground_truth_texture()
    participant P188 as read_active_settings()
    participant P189 as _write_power()
    participant P190 as .test_existing_results_json_schema()
    participant P191 as .test_existing_results_latex_table_syntax()
    participant P192 as main()
    participant P193 as write_csv()
    participant P194 as load_rgb()
    participant P195 as _write()
    participant P196 as get_image()
    participant P197 as fig_registration()
    participant P198 as load()
    participant P199 as main()
    participant P200 as route()
    participant P201 as load()
    participant P202 as .__init__()
    participant P203 as open_reader()
    participant P204 as main()
    participant P205 as tick()
    participant P206 as tick()
    participant P207 as test_score_requires_capture_gates_and_observed_event()
    participant P208 as main()
    participant P209 as patch_features()
    participant P210 as load_poses()
    participant P211 as write_csv()
    participant P212 as feats()
    participant P213 as load()
    participant P214 as .__init__()
    participant P215 as windows()
    participant P216 as .__init__()
    participant P217 as rd()
    participant P218 as load_cal()
    participant P219 as write_json()
    participant P220 as frame_lists()
    participant P221 as .test_existing_results_png_dpi_and_dimensions()
    participant P222 as .__init__()
    participant P223 as write_csv()
    participant P224 as test_module_is_numpy_only()
    participant P225 as read_table()
    participant P226 as load_dino_costmap()
    participant P227 as main()
    participant P228 as build_layers()
    participant P229 as train()
    participant P230 as main()
    participant P231 as cmd_reproduce()
    participant P232 as deploy_figure()
    participant P233 as extract()
    participant P234 as dinov2()
    participant P235 as main()
    participant P236 as main()
    participant P237 as model()
    participant P238 as .structure()
    participant P239 as load_scans()
    participant P240 as lidar_scan_outcomes()
    participant P241 as load_frames()
    participant P242 as .__init__()
    participant P243 as pooled_windows()
    participant P244 as .__init__()
    participant P245 as .scan()
    participant P246 as .__init__()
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
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P5: calls
    P5-->>- P1: return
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
    P1->>+ P11: calls
    P11-->>- P1: return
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
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P73: calls
    P73-->>- P1: return
    P1->>+ P74: calls
    P74-->>- P1: return
    P1->>+ P75: calls
    P75-->>- P1: return
    P1->>+ P76: calls
    P76-->>- P1: return
    P1->>+ P14: calls
    P14-->>- P1: return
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
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P92: calls
    P92-->>- P1: return
    P1->>+ P93: calls
    P93-->>- P1: return
    P1->>+ P94: calls
    P94-->>- P1: return
    P1->>+ P20: calls
    P20-->>- P1: return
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
    P1->>+ P21: calls
    P21-->>- P1: return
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
    P1->>+ P22: calls
    P22-->>- P1: return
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
    P1->>+ P23: calls
    P23-->>- P1: return
    P1->>+ P121: calls
    P121-->>- P1: return
    P1->>+ P122: calls
    P122-->>- P1: return
    P1->>+ P123: calls
    P123-->>- P1: return
    P1->>+ P25: calls
    P25-->>- P1: return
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
    P1->>+ P138: calls
    P138-->>- P1: return
    P1->>+ P139: calls
    P139-->>- P1: return
    P1->>+ P140: calls
    P140-->>- P1: return
    P1->>+ P141: calls
    P141-->>- P1: return
    P1->>+ P142: calls
    P142-->>- P1: return
    P1->>+ P143: calls
    P143-->>- P1: return
    P1->>+ P31: calls
    P31-->>- P1: return
    P1->>+ P144: calls
    P144-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P146: calls
    P146-->>- P1: return
    P1->>+ P32: calls
    P32-->>- P1: return
    P1->>+ P147: calls
    P147-->>- P1: return
    P1->>+ P33: calls
    P33-->>- P1: return
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P148: calls
    P148-->>- P1: return
    P1->>+ P149: calls
    P149-->>- P1: return
    P1->>+ P35: calls
    P35-->>- P1: return
    P1->>+ P150: calls
    P150-->>- P1: return
    P1->>+ P151: calls
    P151-->>- P1: return
    P1->>+ P152: calls
    P152-->>- P1: return
    P1->>+ P153: calls
    P153-->>- P1: return
    P1->>+ P154: calls
    P154-->>- P1: return
    P1->>+ P155: calls
    P155-->>- P1: return
    P1->>+ P156: calls
    P156-->>- P1: return
    P1->>+ P157: calls
    P157-->>- P1: return
    P1->>+ P158: calls
    P158-->>- P1: return
    P1->>+ P159: calls
    P159-->>- P1: return
    P1->>+ P160: calls
    P160-->>- P1: return
    P1->>+ P161: calls
    P161-->>- P1: return
    P1->>+ P162: calls
    P162-->>- P1: return
    P1->>+ P163: calls
    P163-->>- P1: return
    P1->>+ P164: calls
    P164-->>- P1: return
    P1->>+ P165: calls
    P165-->>- P1: return
    P1->>+ P166: calls
    P166-->>- P1: return
    P1->>+ P167: calls
    P167-->>- P1: return
    P1->>+ P168: calls
    P168-->>- P1: return
    P1->>+ P169: calls
    P169-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P170: calls
    P170-->>- P1: return
    P1->>+ P171: calls
    P171-->>- P1: return
    P1->>+ P172: calls
    P172-->>- P1: return
    P1->>+ P173: calls
    P173-->>- P1: return
    P1->>+ P174: calls
    P174-->>- P1: return
    P1->>+ P175: calls
    P175-->>- P1: return
    P1->>+ P176: calls
    P176-->>- P1: return
    P1->>+ P177: calls
    P177-->>- P1: return
    P1->>+ P178: calls
    P178-->>- P1: return
    P1->>+ P179: calls
    P179-->>- P1: return
    P1->>+ P180: calls
    P180-->>- P1: return
    P1->>+ P181: calls
    P181-->>- P1: return
    P1->>+ P182: calls
    P182-->>- P1: return
    P1->>+ P183: calls
    P183-->>- P1: return
    P1->>+ P184: calls
    P184-->>- P1: return
    P1->>+ P185: calls
    P185-->>- P1: return
    P1->>+ P186: calls
    P186-->>- P1: return
    P1->>+ P187: calls
    P187-->>- P1: return
    P1->>+ P188: calls
    P188-->>- P1: return
    P1->>+ P189: calls
    P189-->>- P1: return
    P1->>+ P190: calls
    P190-->>- P1: return
    P1->>+ P191: calls
    P191-->>- P1: return
    P1->>+ P192: calls
    P192-->>- P1: return
    P1->>+ P193: calls
    P193-->>- P1: return
    P1->>+ P194: calls
    P194-->>- P1: return
    P1->>+ P195: calls
    P195-->>- P1: return
    P1->>+ P196: calls
    P196-->>- P1: return
    P1->>+ P197: calls
    P197-->>- P1: return
    P1->>+ P198: calls
    P198-->>- P1: return
    P1->>+ P199: calls
    P199-->>- P1: return
    P1->>+ P200: calls
    P200-->>- P1: return
    P1->>+ P201: calls
    P201-->>- P1: return
    P1->>+ P202: calls
    P202-->>- P1: return
    P1->>+ P203: calls
    P203-->>- P1: return
    P1->>+ P204: calls
    P204-->>- P1: return
    P1->>+ P205: calls
    P205-->>- P1: return
    P1->>+ P206: calls
    P206-->>- P1: return
    P1->>+ P207: calls
    P207-->>- P1: return
    P1->>+ P208: calls
    P208-->>- P1: return
    P1->>+ P209: calls
    P209-->>- P1: return
    P1->>+ P210: calls
    P210-->>- P1: return
    P1->>+ P211: calls
    P211-->>- P1: return
    P1->>+ P212: calls
    P212-->>- P1: return
    P1->>+ P213: calls
    P213-->>- P1: return
    P1->>+ P214: calls
    P214-->>- P1: return
    P1->>+ P215: calls
    P215-->>- P1: return
    P1->>+ P216: calls
    P216-->>- P1: return
    P1->>+ P217: calls
    P217-->>- P1: return
    P1->>+ P218: calls
    P218-->>- P1: return
    P1->>+ P219: calls
    P219-->>- P1: return
    P1->>+ P220: calls
    P220-->>- P1: return
    P1->>+ P221: calls
    P221-->>- P1: return
    P1->>+ P222: calls
    P222-->>- P1: return
    P1->>+ P223: calls
    P223-->>- P1: return
    P1->>+ P224: calls
    P224-->>- P1: return
    P0->>+ P225: calls
    P225-->>- P0: return
    P0->>+ P226: calls
    P226-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P227: calls
    P227-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P228: calls
    P228-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P229: calls
    P229-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P12: calls
    P12-->>- P0: return
    P0->>+ P230: calls
    P230-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P231: calls
    P231-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
    P0->>+ P78: calls
    P78-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P82: calls
    P82-->>- P0: return
    P0->>+ P83: calls
    P83-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P90: calls
    P90-->>- P0: return
    P0->>+ P232: calls
    P232-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P19: calls
    P19-->>- P0: return
    P0->>+ P93: calls
    P93-->>- P0: return
    P0->>+ P94: calls
    P94-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P95: calls
    P95-->>- P0: return
    P0->>+ P97: calls
    P97-->>- P0: return
    P0->>+ P233: calls
    P233-->>- P0: return
    P0->>+ P234: calls
    P234-->>- P0: return
    P0->>+ P103: calls
    P103-->>- P0: return
    P0->>+ P104: calls
    P104-->>- P0: return
    P0->>+ P105: calls
    P105-->>- P0: return
    P0->>+ P106: calls
    P106-->>- P0: return
    P0->>+ P109: calls
    P109-->>- P0: return
    P0->>+ P110: calls
    P110-->>- P0: return
    P0->>+ P22: calls
    P22-->>- P0: return
    P0->>+ P111: calls
    P111-->>- P0: return
    P0->>+ P112: calls
    P112-->>- P0: return
    P0->>+ P113: calls
    P113-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P129: calls
    P129-->>- P0: return
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P132: calls
    P132-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P236: calls
    P236-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P140: calls
    P140-->>- P0: return
    P0->>+ P141: calls
    P141-->>- P0: return
    P0->>+ P144: calls
    P144-->>- P0: return
    P0->>+ P145: calls
    P145-->>- P0: return
    P0->>+ P146: calls
    P146-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P149: calls
    P149-->>- P0: return
    P0->>+ P237: calls
    P237-->>- P0: return
    P0->>+ P165: calls
    P165-->>- P0: return
    P0->>+ P153: calls
    P153-->>- P0: return
    P0->>+ P156: calls
    P156-->>- P0: return
    P0->>+ P157: calls
    P157-->>- P0: return
    P0->>+ P238: calls
    P238-->>- P0: return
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
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P239: calls
    P239-->>- P0: return
    P0->>+ P240: calls
    P240-->>- P0: return
    P0->>+ P177: calls
    P177-->>- P0: return
    P0->>+ P181: calls
    P181-->>- P0: return
    P0->>+ P182: calls
    P182-->>- P0: return
    P0->>+ P183: calls
    P183-->>- P0: return
    P0->>+ P185: calls
    P185-->>- P0: return
    P0->>+ P186: calls
    P186-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P241: calls
    P241-->>- P0: return
    P0->>+ P242: calls
    P242-->>- P0: return
    P0->>+ P243: calls
    P243-->>- P0: return
    P0->>+ P200: calls
    P200-->>- P0: return
    P0->>+ P204: calls
    P204-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P206: calls
    P206-->>- P0: return
    P0->>+ P244: calls
    P244-->>- P0: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
```

## Connections by Relation

### calls
- [[OPEN]] `INFERRED`
- [[read_table()]] `INFERRED`
- [[load_dino_costmap()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_calib()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[build_layers()]] `INFERRED`
- [[main()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[cmd_reproduce()]] `INFERRED`

### contains
- [[audit_sites_driving.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
