# load()

> God node · 109 connections · [/home/holetown/resource_aware_exploration/ml/exploration/online.py](file:///home/holetown/resource_aware_exploration/ml/exploration/online.py#L82)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as load()
    participant P1 as path
    participant P2 as guard_outputs()
    participant P3 as str
    participant P4 as prepare()
    participant P5 as main()
    participant P6 as main()
    participant P7 as main()
    participant P8 as main()
    participant P9 as main()
    participant P10 as train()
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
    participant P22 as main()
    participant P23 as main()
    participant P24 as main()
    participant P25 as main()
    participant P26 as main()
    participant P27 as main()
    participant P28 as main()
    participant P29 as main()
    participant P30 as main()
    participant P31 as main()
    participant P32 as main()
    participant P33 as main()
    participant P34 as main()
    participant P35 as main()
    participant P36 as main()
    participant P37 as main()
    participant P38 as main()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as main()
    participant P43 as main()
    participant P44 as main()
    participant P45 as main()
    participant P46 as main()
    participant P47 as main()
    participant P48 as main()
    participant P49 as main()
    participant P50 as main()
    participant P51 as main()
    participant P52 as main()
    participant P53 as main()
    participant P54 as report()
    participant P55 as main()
    participant P56 as main()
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
    participant P67 as main()
    participant P68 as main()
    participant P69 as main()
    participant P70 as main()
    participant P71 as main()
    participant P72 as main()
    participant P73 as main()
    participant P74 as main()
    participant P75 as main()
    participant P76 as main()
    participant P77 as main()
    participant P78 as main()
    participant P79 as main()
    participant P80 as main()
    participant P81 as main()
    participant P82 as main()
    participant P83 as main()
    participant P84 as main()
    participant P85 as main()
    participant P86 as main()
    participant P87 as main()
    participant P88 as main()
    participant P89 as main()
    participant P90 as main()
    participant P91 as main()
    participant P92 as main()
    participant P93 as main()
    participant P94 as main()
    participant P95 as main()
    participant P96 as main()
    participant P97 as main()
    participant P98 as main()
    participant P99 as main()
    participant P100 as main()
    participant P101 as main()
    participant P102 as main()
    participant P103 as main()
    participant P104 as main()
    participant P105 as main()
    participant P106 as main()
    participant P107 as main()
    participant P108 as main()
    participant P109 as main()
    participant P110 as test_output_overwrite_requires_explicit_flag()
    participant P111 as convert()
    participant P112 as .save()
    participant P113 as sha256()
    participant P114 as build()
    participant P115 as load_dino_costmap()
    participant P116 as run()
    participant P117 as main()
    participant P118 as train()
    participant P119 as train()
    participant P120 as make_fixture()
    participant P121 as build_images_manifest()
    participant P122 as load_backbone()
    participant P123 as cmd_sweep()
    participant P124 as main()
    participant P125 as main()
    participant P126 as run()
    participant P127 as build_layers()
    participant P128 as export_evaluation_artifacts()
    participant P129 as evaluate()
    participant P130 as make_hercules_fixture()
    participant P131 as cmd_run()
    participant P132 as inspect_bag()
    participant P133 as cmd_reproduce()
    participant P134 as evaluate()
    participant P135 as load_nadir_camera_intrinsics()
    participant P136 as cmd_plans()
    participant P137 as main()
    participant P138 as main()
    participant P139 as main()
    participant P140 as audit_bag()
    participant P141 as load_samples()
    participant P142 as main()
    participant P143 as drive_key()
    participant P144 as cmd_reach_plans()
    participant P145 as main()
    participant P146 as main()
    participant P147 as main()
    participant P148 as load_manifest()
    participant P149 as .add()
    participant P150 as drive()
    participant P151 as make_table()
    participant P152 as cmd_score()
    participant P153 as cmd_run()
    participant P154 as load_frames()
    participant P155 as ._init_paper()
    participant P156 as step_labels()
    participant P157 as main()
    participant P158 as main()
    participant P159 as digest()
    participant P160 as record_process()
    participant P161 as validate_gltf_files()
    participant P162 as sha256_file()
    participant P163 as build_map()
    participant P164 as photo()
    participant P165 as main()
    participant P166 as photo()
    participant P167 as write_json()
    participant P168 as main()
    participant P169 as main()
    participant P170 as _read_space_table()
    participant P171 as write_pipeline_config()
    participant P172 as main()
    participant P173 as shot()
    participant P174 as crash_report()
    participant P175 as source_hashes()
    participant P176 as patch_m_per_px()
    participant P177 as cmd_report()
    participant P178 as load_known_area()
    participant P179 as oof()
    participant P180 as preds()
    participant P181 as load_config()
    participant P182 as test_scripted_import_does_not_certify_unknown_clock()
    participant P183 as test_visualize_start_equals_goal()
    participant P184 as .integrate_capture()
    participant P185 as simulation_transit_planner()
    participant P186 as build_front_images()
    participant P187 as main()
    participant P188 as load_sessions()
    participant P189 as make_mp4()
    participant P190 as print_report()
    participant P191 as load_scans()
    participant P192 as measured_pitch()
    participant P193 as cmd_table()
    participant P194 as post_drive_plans()
    participant P195 as main()
    participant P196 as read()
    participant P197 as read_manifests()
    participant P198 as load()
    participant P199 as find_table()
    participant P200 as write_json()
    participant P201 as main()
    participant P202 as source_provenance()
    participant P203 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P204 as test_explicit_overwrite_cli()
    participant P205 as test_pair_builder_duplicate_is_rejected()
    participant P206 as test_block_fold_builder_refuses_empty_test_group()
    participant P207 as write_csv()
    participant P208 as main()
    participant P209 as main()
    participant P210 as staged_tables()
    participant P211 as main()
    participant P212 as load_frames()
    participant P213 as check()
    participant P214 as camera_info()
    participant P215 as spawn_offsets()
    participant P216 as reference_en()
    participant P217 as final_pose_en()
    participant P218 as .__init__()
    participant P219 as fig_labels()
    participant P220 as fig_registration()
    participant P221 as fig_scatter()
    participant P222 as sha()
    participant P223 as sha()
    participant P224 as .__init__()
    participant P225 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P226 as render()
    participant P227 as test_active_cli_refuses_existing_output_before_input_io()
    participant P228 as .__init__()
    participant P229 as find_drone_image_dir()
    participant P230 as generate_launch_description()
    participant P231 as .setUp()
    participant P232 as main()
    participant P233 as prior_throttle()
    participant P234 as truth_medians()
    participant P235 as fig_forest()
    participant P236 as load_manifest()
    participant P237 as link_tree()
    participant P238 as .__init__()
    participant P239 as font()
    participant P240 as .__init__()
    participant P241 as .__init__()
    participant P242 as write_provenance_files()
    participant P243 as .__init__()
    participant P244 as .__init__()
    participant P245 as main()
    participant P246 as main()
    participant P247 as load_calib()
    participant P248 as main()
    participant P249 as single_frame_reference()
    participant P250 as stage1()
    participant P251 as main()
    participant P252 as deploy_figure()
    participant P253 as drone_features()
    participant P254 as main()
    participant P255 as extract()
    participant P256 as dinov2()
    participant P257 as main()
    participant P258 as .test_artifact_export_with_varied_parameters()
    participant P259 as test_export_evaluation_artifacts_generates_all_files()
    participant P260 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P261 as test_correct_applies_factors_and_keeps_the_base()
    participant P262 as .__init__()
    participant P263 as main()
    participant P264 as init_front()
    participant P265 as main()
    participant P266 as test_e2e_cli_live_evaluation_execution()
    participant P267 as model()
    participant P268 as .__init__()
    participant P269 as whole_frame()
    participant P270 as raw_image()
    participant P271 as .structure()
    participant P272 as load_passes()
    participant P273 as main()
    participant P274 as load_segments()
    participant P275 as lidar_scan_outcomes()
    participant P276 as preds()
    participant P277 as preds()
    participant P278 as poses()
    participant P279 as init_drone()
    participant P280 as preds()
    participant P281 as .test_existing_results_json_schema()
    participant P282 as pooled_windows()
    participant P283 as route()
    participant P284 as main()
    participant P285 as .__init__()
    participant P286 as .scan()
    participant P287 as .__init__()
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
    P1->>+ P0: calls
    P0-->>- P1: return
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
    P1->>+ P5: calls
    P5-->>- P1: return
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
    P1->>+ P121: calls
    P121-->>- P1: return
    P1->>+ P122: calls
    P122-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P123: calls
    P123-->>- P1: return
    P1->>+ P8: calls
    P8-->>- P1: return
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
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P130: calls
    P130-->>- P1: return
    P1->>+ P131: calls
    P131-->>- P1: return
    P1->>+ P15: calls
    P15-->>- P1: return
    P1->>+ P132: calls
    P132-->>- P1: return
    P1->>+ P133: calls
    P133-->>- P1: return
    P1->>+ P19: calls
    P19-->>- P1: return
    P1->>+ P134: calls
    P134-->>- P1: return
    P1->>+ P135: calls
    P135-->>- P1: return
    P1->>+ P136: calls
    P136-->>- P1: return
    P1->>+ P27: calls
    P27-->>- P1: return
    P1->>+ P28: calls
    P28-->>- P1: return
    P1->>+ P137: calls
    P137-->>- P1: return
    P1->>+ P29: calls
    P29-->>- P1: return
    P1->>+ P30: calls
    P30-->>- P1: return
    P1->>+ P138: calls
    P138-->>- P1: return
    P1->>+ P139: calls
    P139-->>- P1: return
    P1->>+ P32: calls
    P32-->>- P1: return
    P1->>+ P140: calls
    P140-->>- P1: return
    P1->>+ P141: calls
    P141-->>- P1: return
    P1->>+ P142: calls
    P142-->>- P1: return
    P1->>+ P143: calls
    P143-->>- P1: return
    P1->>+ P144: calls
    P144-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P146: calls
    P146-->>- P1: return
    P1->>+ P35: calls
    P35-->>- P1: return
    P1->>+ P147: calls
    P147-->>- P1: return
    P1->>+ P38: calls
    P38-->>- P1: return
    P1->>+ P39: calls
    P39-->>- P1: return
    P1->>+ P41: calls
    P41-->>- P1: return
    P1->>+ P148: calls
    P148-->>- P1: return
    P1->>+ P149: calls
    P149-->>- P1: return
    P1->>+ P150: calls
    P150-->>- P1: return
    P1->>+ P45: calls
    P45-->>- P1: return
    P1->>+ P151: calls
    P151-->>- P1: return
    P1->>+ P47: calls
    P47-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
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
    P1->>+ P66: calls
    P66-->>- P1: return
    P1->>+ P67: calls
    P67-->>- P1: return
    P1->>+ P159: calls
    P159-->>- P1: return
    P1->>+ P160: calls
    P160-->>- P1: return
    P1->>+ P161: calls
    P161-->>- P1: return
    P1->>+ P69: calls
    P69-->>- P1: return
    P1->>+ P71: calls
    P71-->>- P1: return
    P1->>+ P162: calls
    P162-->>- P1: return
    P1->>+ P163: calls
    P163-->>- P1: return
    P1->>+ P73: calls
    P73-->>- P1: return
    P1->>+ P164: calls
    P164-->>- P1: return
    P1->>+ P165: calls
    P165-->>- P1: return
    P1->>+ P166: calls
    P166-->>- P1: return
    P1->>+ P77: calls
    P77-->>- P1: return
    P1->>+ P167: calls
    P167-->>- P1: return
    P1->>+ P168: calls
    P168-->>- P1: return
    P1->>+ P169: calls
    P169-->>- P1: return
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
    P1->>+ P83: calls
    P83-->>- P1: return
    P1->>+ P178: calls
    P178-->>- P1: return
    P1->>+ P85: calls
    P85-->>- P1: return
    P1->>+ P88: calls
    P88-->>- P1: return
    P1->>+ P179: calls
    P179-->>- P1: return
    P1->>+ P180: calls
    P180-->>- P1: return
    P1->>+ P92: calls
    P92-->>- P1: return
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
    P1->>+ P225: calls
    P225-->>- P1: return
    P1->>+ P226: calls
    P226-->>- P1: return
    P1->>+ P227: calls
    P227-->>- P1: return
    P1->>+ P228: calls
    P228-->>- P1: return
    P1->>+ P229: calls
    P229-->>- P1: return
    P1->>+ P230: calls
    P230-->>- P1: return
    P1->>+ P231: calls
    P231-->>- P1: return
    P1->>+ P232: calls
    P232-->>- P1: return
    P1->>+ P233: calls
    P233-->>- P1: return
    P1->>+ P234: calls
    P234-->>- P1: return
    P1->>+ P235: calls
    P235-->>- P1: return
    P1->>+ P236: calls
    P236-->>- P1: return
    P1->>+ P237: calls
    P237-->>- P1: return
    P1->>+ P238: calls
    P238-->>- P1: return
    P1->>+ P239: calls
    P239-->>- P1: return
    P1->>+ P240: calls
    P240-->>- P1: return
    P1->>+ P241: calls
    P241-->>- P1: return
    P1->>+ P242: calls
    P242-->>- P1: return
    P1->>+ P243: calls
    P243-->>- P1: return
    P1->>+ P244: calls
    P244-->>- P1: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P115: calls
    P115-->>- P0: return
    P0->>+ P122: calls
    P122-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P124: calls
    P124-->>- P0: return
    P0->>+ P247: calls
    P247-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P125: calls
    P125-->>- P0: return
    P0->>+ P126: calls
    P126-->>- P0: return
    P0->>+ P127: calls
    P127-->>- P0: return
    P0->>+ P10: calls
    P10-->>- P0: return
    P0->>+ P11: calls
    P11-->>- P0: return
    P0->>+ P129: calls
    P129-->>- P0: return
    P0->>+ P13: calls
    P13-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P16: calls
    P16-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P133: calls
    P133-->>- P0: return
    P0->>+ P248: calls
    P248-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P134: calls
    P134-->>- P0: return
    P0->>+ P25: calls
    P25-->>- P0: return
    P0->>+ P249: calls
    P249-->>- P0: return
    P0->>+ P137: calls
    P137-->>- P0: return
    P0->>+ P250: calls
    P250-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P138: calls
    P138-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
    P0->>+ P139: calls
    P139-->>- P0: return
    P0->>+ P32: calls
    P32-->>- P0: return
    P0->>+ P251: calls
    P251-->>- P0: return
    P0->>+ P252: calls
    P252-->>- P0: return
    P0->>+ P35: calls
    P35-->>- P0: return
    P0->>+ P36: calls
    P36-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P37: calls
    P37-->>- P0: return
    P0->>+ P253: calls
    P253-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P41: calls
    P41-->>- P0: return
    P0->>+ P254: calls
    P254-->>- P0: return
    P0->>+ P44: calls
    P44-->>- P0: return
    P0->>+ P255: calls
    P255-->>- P0: return
    P0->>+ P256: calls
    P256-->>- P0: return
    P0->>+ P48: calls
    P48-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P257: calls
    P257-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P258: calls
    P258-->>- P0: return
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P61: calls
    P61-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P157: calls
    P157-->>- P0: return
    P0->>+ P64: calls
    P64-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P67: calls
    P67-->>- P0: return
    P0->>+ P68: calls
    P68-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P69: calls
    P69-->>- P0: return
    P0->>+ P262: calls
    P262-->>- P0: return
    P0->>+ P76: calls
    P76-->>- P0: return
    P0->>+ P77: calls
    P77-->>- P0: return
    P0->>+ P263: calls
    P263-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P79: calls
    P79-->>- P0: return
    P0->>+ P80: calls
    P80-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P267: calls
    P267-->>- P0: return
    P0->>+ P268: calls
    P268-->>- P0: return
    P0->>+ P269: calls
    P269-->>- P0: return
    P0->>+ P270: calls
    P270-->>- P0: return
    P0->>+ P271: calls
    P271-->>- P0: return
    P0->>+ P272: calls
    P272-->>- P0: return
    P0->>+ P88: calls
    P88-->>- P0: return
    P0->>+ P179: calls
    P179-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P273: calls
    P273-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P274: calls
    P274-->>- P0: return
    P0->>+ P275: calls
    P275-->>- P0: return
    P0->>+ P276: calls
    P276-->>- P0: return
    P0->>+ P277: calls
    P277-->>- P0: return
    P0->>+ P278: calls
    P278-->>- P0: return
    P0->>+ P279: calls
    P279-->>- P0: return
    P0->>+ P280: calls
    P280-->>- P0: return
    P0->>+ P281: calls
    P281-->>- P0: return
    P0->>+ P212: calls
    P212-->>- P0: return
    P0->>+ P218: calls
    P218-->>- P0: return
    P0->>+ P282: calls
    P282-->>- P0: return
    P0->>+ P283: calls
    P283-->>- P0: return
    P0->>+ P284: calls
    P284-->>- P0: return
    P0->>+ P285: calls
    P285-->>- P0: return
    P0->>+ P286: calls
    P286-->>- P0: return
    P0->>+ P287: calls
    P287-->>- P0: return
```

## Connections by Relation

### calls
- [[path]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_dino_costmap()]] `INFERRED`
- [[load_backbone()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_calib()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[build_layers()]] `INFERRED`
- [[train()]] `INFERRED`
- [[main()]] `INFERRED`
- [[evaluate()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[online.py]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
