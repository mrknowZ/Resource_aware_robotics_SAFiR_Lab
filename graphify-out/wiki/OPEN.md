# OPEN

> God node · 196 connections · [/home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js](file:///home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js#L13)

## Call Trace Diagram

```mermaid
sequenceDiagram
    participant P0 as OPEN
    participant P1 as sha256()
    participant P2 as path
    participant P3 as guard_outputs()
    participant P4 as load()
    participant P5 as .save()
    participant P6 as convert()
    participant P7 as build()
    participant P8 as load_dino_costmap()
    participant P9 as main()
    participant P10 as run()
    participant P11 as main()
    participant P12 as train()
    participant P13 as train()
    participant P14 as make_fixture()
    participant P15 as build_images_manifest()
    participant P16 as load_backbone()
    participant P17 as main()
    participant P18 as main()
    participant P19 as cmd_sweep()
    participant P20 as main()
    participant P21 as run()
    participant P22 as build_layers()
    participant P23 as main()
    participant P24 as export_evaluation_artifacts()
    participant P25 as evaluate()
    participant P26 as main()
    participant P27 as main()
    participant P28 as make_hercules_fixture()
    participant P29 as cmd_run()
    participant P30 as main()
    participant P31 as inspect_bag()
    participant P32 as cmd_reproduce()
    participant P33 as main()
    participant P34 as evaluate()
    participant P35 as load_nadir_camera_intrinsics()
    participant P36 as cmd_plans()
    participant P37 as main()
    participant P38 as main()
    participant P39 as main()
    participant P40 as main()
    participant P41 as main()
    participant P42 as main()
    participant P43 as main()
    participant P44 as main()
    participant P45 as audit_bag()
    participant P46 as load_samples()
    participant P47 as main()
    participant P48 as drive_key()
    participant P49 as cmd_reach_plans()
    participant P50 as main()
    participant P51 as main()
    participant P52 as main()
    participant P53 as main()
    participant P54 as main()
    participant P55 as main()
    participant P56 as load_manifest()
    participant P57 as .add()
    participant P58 as drive()
    participant P59 as main()
    participant P60 as make_table()
    participant P61 as main()
    participant P62 as main()
    participant P63 as main()
    participant P64 as main()
    participant P65 as cmd_score()
    participant P66 as cmd_run()
    participant P67 as load_frames()
    participant P68 as ._init_paper()
    participant P69 as step_labels()
    participant P70 as main()
    participant P71 as main()
    participant P72 as main()
    participant P73 as main()
    participant P74 as digest()
    participant P75 as record_process()
    participant P76 as validate_gltf_files()
    participant P77 as main()
    participant P78 as main()
    participant P79 as sha256_file()
    participant P80 as build_map()
    participant P81 as main()
    participant P82 as photo()
    participant P83 as main()
    participant P84 as photo()
    participant P85 as main()
    participant P86 as write_json()
    participant P87 as main()
    participant P88 as main()
    participant P89 as _read_space_table()
    participant P90 as write_pipeline_config()
    participant P91 as main()
    participant P92 as shot()
    participant P93 as crash_report()
    participant P94 as source_hashes()
    participant P95 as main()
    participant P96 as load_known_area()
    participant P97 as main()
    participant P98 as main()
    participant P99 as oof()
    participant P100 as preds()
    participant P101 as main()
    participant P102 as load_config()
    participant P103 as test_scripted_import_does_not_certify_unknown_clock()
    participant P104 as test_visualize_start_equals_goal()
    participant P105 as .integrate_capture()
    participant P106 as simulation_transit_planner()
    participant P107 as build_front_images()
    participant P108 as main()
    participant P109 as load_sessions()
    participant P110 as make_mp4()
    participant P111 as print_report()
    participant P112 as load_scans()
    participant P113 as measured_pitch()
    participant P114 as patch_m_per_px()
    participant P115 as cmd_table()
    participant P116 as cmd_report()
    participant P117 as post_drive_plans()
    participant P118 as main()
    participant P119 as read()
    participant P120 as read_manifests()
    participant P121 as load()
    participant P122 as find_table()
    participant P123 as write_json()
    participant P124 as main()
    participant P125 as source_provenance()
    participant P126 as test_fresh_pairing_preserves_sample_labels_groups_and_pixels()
    participant P127 as test_explicit_overwrite_cli()
    participant P128 as test_pair_builder_duplicate_is_rejected()
    participant P129 as test_block_fold_builder_refuses_empty_test_group()
    participant P130 as write_csv()
    participant P131 as main()
    participant P132 as main()
    participant P133 as staged_tables()
    participant P134 as main()
    participant P135 as load_frames()
    participant P136 as check()
    participant P137 as camera_info()
    participant P138 as spawn_offsets()
    participant P139 as reference_en()
    participant P140 as final_pose_en()
    participant P141 as .__init__()
    participant P142 as fig_labels()
    participant P143 as fig_registration()
    participant P144 as fig_scatter()
    participant P145 as sha()
    participant P146 as sha()
    participant P147 as .__init__()
    participant P148 as test_pairing_refuses_all_existing_destinations_before_input_io()
    participant P149 as render()
    participant P150 as test_active_cli_refuses_existing_output_before_input_io()
    participant P151 as .__init__()
    participant P152 as find_drone_image_dir()
    participant P153 as generate_launch_description()
    participant P154 as .setUp()
    participant P155 as main()
    participant P156 as prior_throttle()
    participant P157 as truth_medians()
    participant P158 as fig_forest()
    participant P159 as load_manifest()
    participant P160 as link_tree()
    participant P161 as .__init__()
    participant P162 as font()
    participant P163 as .__init__()
    participant P164 as .__init__()
    participant P165 as write_provenance_files()
    participant P166 as .__init__()
    participant P167 as .__init__()
    participant P168 as .update()
    participant P169 as .read()
    participant P170 as build_gltf()
    participant P171 as main()
    participant P172 as main()
    participant P173 as main()
    participant P174 as main()
    participant P175 as main()
    participant P176 as sha()
    participant P177 as test_evaluate_rejects_backbone_stub_mismatch()
    participant P178 as read_binary_stl()
    participant P179 as .__init__()
    participant P180 as main()
    participant P181 as .__getitem__()
    participant P182 as spatial_roles()
    participant P183 as build_backbone_metadata()
    participant P184 as .__getitem__()
    participant P185 as hash_rank()
    participant P186 as main()
    participant P187 as main()
    participant P188 as prepare()
    participant P189 as main()
    participant P190 as load_calib()
    participant P191 as main()
    participant P192 as main()
    participant P193 as main()
    participant P194 as main()
    participant P195 as main()
    participant P196 as stage_tables()
    participant P197 as main()
    participant P198 as main()
    participant P199 as main()
    participant P200 as main()
    participant P201 as main()
    participant P202 as single_frame_reference()
    participant P203 as stage1()
    participant P204 as main()
    participant P205 as main()
    participant P206 as main()
    participant P207 as main()
    participant P208 as main()
    participant P209 as drone_features()
    participant P210 as main()
    participant P211 as main()
    participant P212 as main()
    participant P213 as main()
    participant P214 as main()
    participant P215 as main()
    participant P216 as main()
    participant P217 as main()
    participant P218 as main()
    participant P219 as main()
    participant P220 as main()
    participant P221 as main()
    participant P222 as main()
    participant P223 as main()
    participant P224 as .test_artifact_export_with_varied_parameters()
    participant P225 as test_export_evaluation_artifacts_generates_all_files()
    participant P226 as main()
    participant P227 as measure_leg()
    participant P228 as log_entry()
    participant P229 as front_features()
    participant P230 as main()
    participant P231 as main()
    participant P232 as main()
    participant P233 as main()
    participant P234 as test_final_checkpoint_roundtrip_through_build_costmap()
    participant P235 as main()
    participant P236 as run_checked()
    participant P237 as write_record()
    participant P238 as export_control_log()
    participant P239 as main()
    participant P240 as main()
    participant P241 as crop_features()
    participant P242 as main()
    participant P243 as main()
    participant P244 as init_front()
    participant P245 as main()
    participant P246 as main()
    participant P247 as main()
    participant P248 as test_views_field_and_dino_path_with_stub()
    participant P249 as test_e2e_cli_live_evaluation_execution()
    participant P250 as read_csv()
    participant P251 as test_view_ranking_projects_xy_not_yx()
    participant P252 as main()
    participant P253 as main()
    participant P254 as whole_frame()
    participant P255 as raw_image()
    participant P256 as main()
    participant P257 as main()
    participant P258 as load_passes()
    participant P259 as main()
    participant P260 as main()
    participant P261 as main()
    participant P262 as main()
    participant P263 as main()
    participant P264 as .test_existing_results_latex_table_syntax()
    participant P265 as _write_ppm()
    participant P266 as detect_bumper()
    participant P267 as rebase_pose_file()
    participant P268 as read_power()
    participant P269 as main()
    participant P270 as preds()
    participant P271 as main()
    participant P272 as preds()
    participant P273 as poses()
    participant P274 as init_drone()
    participant P275 as main()
    participant P276 as preds()
    participant P277 as _write_power()
    participant P278 as .test_existing_results_json_schema()
    participant P279 as crop_to()
    participant P280 as picture()
    participant P281 as crop_to()
    participant P282 as picture()
    participant P283 as write_csv()
    participant P284 as load_rgb()
    participant P285 as _write()
    participant P286 as grab()
    participant P287 as load()
    participant P288 as route()
    participant P289 as load()
    participant P290 as open_reader()
    participant P291 as load()
    participant P292 as main()
    participant P293 as _cpu()
    participant P294 as test_score_requires_capture_gates_and_observed_event()
    participant P295 as main()
    participant P296 as pic()
    participant P297 as patch_features()
    participant P298 as load_poses()
    participant P299 as write_csv()
    participant P300 as feats()
    participant P301 as load()
    participant P302 as .__init__()
    participant P303 as windows()
    participant P304 as rd()
    participant P305 as load_cal()
    participant P306 as frame_lists()
    participant P307 as .test_existing_results_png_dpi_and_dimensions()
    participant P308 as test_module_is_numpy_only()
    participant P309 as set_pic()
    participant P310 as .__init__()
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
    P2->>+ P1: calls
    P1-->>- P2: return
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
    P2->>+ P112: calls
    P112-->>- P2: return
    P2->>+ P113: calls
    P113-->>- P2: return
    P2->>+ P114: calls
    P114-->>- P2: return
    P2->>+ P115: calls
    P115-->>- P2: return
    P2->>+ P116: calls
    P116-->>- P2: return
    P2->>+ P117: calls
    P117-->>- P2: return
    P2->>+ P118: calls
    P118-->>- P2: return
    P2->>+ P119: calls
    P119-->>- P2: return
    P2->>+ P120: calls
    P120-->>- P2: return
    P2->>+ P121: calls
    P121-->>- P2: return
    P2->>+ P122: calls
    P122-->>- P2: return
    P2->>+ P123: calls
    P123-->>- P2: return
    P2->>+ P124: calls
    P124-->>- P2: return
    P2->>+ P125: calls
    P125-->>- P2: return
    P2->>+ P126: calls
    P126-->>- P2: return
    P2->>+ P127: calls
    P127-->>- P2: return
    P2->>+ P128: calls
    P128-->>- P2: return
    P2->>+ P129: calls
    P129-->>- P2: return
    P2->>+ P130: calls
    P130-->>- P2: return
    P2->>+ P131: calls
    P131-->>- P2: return
    P2->>+ P132: calls
    P132-->>- P2: return
    P2->>+ P133: calls
    P133-->>- P2: return
    P2->>+ P134: calls
    P134-->>- P2: return
    P2->>+ P135: calls
    P135-->>- P2: return
    P2->>+ P136: calls
    P136-->>- P2: return
    P2->>+ P137: calls
    P137-->>- P2: return
    P2->>+ P138: calls
    P138-->>- P2: return
    P2->>+ P139: calls
    P139-->>- P2: return
    P2->>+ P140: calls
    P140-->>- P2: return
    P2->>+ P141: calls
    P141-->>- P2: return
    P2->>+ P142: calls
    P142-->>- P2: return
    P2->>+ P143: calls
    P143-->>- P2: return
    P2->>+ P144: calls
    P144-->>- P2: return
    P2->>+ P145: calls
    P145-->>- P2: return
    P2->>+ P146: calls
    P146-->>- P2: return
    P2->>+ P147: calls
    P147-->>- P2: return
    P2->>+ P148: calls
    P148-->>- P2: return
    P2->>+ P149: calls
    P149-->>- P2: return
    P2->>+ P150: calls
    P150-->>- P2: return
    P2->>+ P151: calls
    P151-->>- P2: return
    P2->>+ P152: calls
    P152-->>- P2: return
    P2->>+ P153: calls
    P153-->>- P2: return
    P2->>+ P154: calls
    P154-->>- P2: return
    P2->>+ P155: calls
    P155-->>- P2: return
    P2->>+ P156: calls
    P156-->>- P2: return
    P2->>+ P157: calls
    P157-->>- P2: return
    P2->>+ P158: calls
    P158-->>- P2: return
    P2->>+ P159: calls
    P159-->>- P2: return
    P2->>+ P160: calls
    P160-->>- P2: return
    P2->>+ P161: calls
    P161-->>- P2: return
    P2->>+ P162: calls
    P162-->>- P2: return
    P2->>+ P163: calls
    P163-->>- P2: return
    P2->>+ P164: calls
    P164-->>- P2: return
    P2->>+ P165: calls
    P165-->>- P2: return
    P2->>+ P166: calls
    P166-->>- P2: return
    P2->>+ P167: calls
    P167-->>- P2: return
    P1->>+ P168: calls
    P168-->>- P1: return
    P1->>+ P7: calls
    P7-->>- P1: return
    P1->>+ P169: calls
    P169-->>- P1: return
    P1->>+ P10: calls
    P10-->>- P1: return
    P1->>+ P12: calls
    P12-->>- P1: return
    P1->>+ P13: calls
    P13-->>- P1: return
    P1->>+ P16: calls
    P16-->>- P1: return
    P1->>+ P18: calls
    P18-->>- P1: return
    P1->>+ P170: calls
    P170-->>- P1: return
    P1->>+ P25: calls
    P25-->>- P1: return
    P1->>+ P31: calls
    P31-->>- P1: return
    P1->>+ P171: calls
    P171-->>- P1: return
    P1->>+ P172: calls
    P172-->>- P1: return
    P1->>+ P34: calls
    P34-->>- P1: return
    P1->>+ P47: calls
    P47-->>- P1: return
    P1->>+ P50: calls
    P50-->>- P1: return
    P1->>+ P51: calls
    P51-->>- P1: return
    P1->>+ P52: calls
    P52-->>- P1: return
    P1->>+ P173: calls
    P173-->>- P1: return
    P1->>+ P57: calls
    P57-->>- P1: return
    P1->>+ P174: calls
    P174-->>- P1: return
    P1->>+ P67: calls
    P67-->>- P1: return
    P1->>+ P69: calls
    P69-->>- P1: return
    P1->>+ P175: calls
    P175-->>- P1: return
    P1->>+ P176: calls
    P176-->>- P1: return
    P1->>+ P74: calls
    P74-->>- P1: return
    P1->>+ P177: calls
    P177-->>- P1: return
    P1->>+ P178: calls
    P178-->>- P1: return
    P1->>+ P79: calls
    P79-->>- P1: return
    P1->>+ P83: calls
    P83-->>- P1: return
    P1->>+ P179: calls
    P179-->>- P1: return
    P1->>+ P84: calls
    P84-->>- P1: return
    P1->>+ P180: calls
    P180-->>- P1: return
    P1->>+ P87: calls
    P87-->>- P1: return
    P1->>+ P181: calls
    P181-->>- P1: return
    P1->>+ P94: calls
    P94-->>- P1: return
    P1->>+ P182: calls
    P182-->>- P1: return
    P1->>+ P183: calls
    P183-->>- P1: return
    P1->>+ P184: calls
    P184-->>- P1: return
    P1->>+ P119: calls
    P119-->>- P1: return
    P1->>+ P126: calls
    P126-->>- P1: return
    P1->>+ P185: calls
    P185-->>- P1: return
    P1->>+ P186: calls
    P186-->>- P1: return
    P1->>+ P145: calls
    P145-->>- P1: return
    P1->>+ P146: calls
    P146-->>- P1: return
    P0->>+ P6: calls
    P6-->>- P0: return
    P0->>+ P187: calls
    P187-->>- P0: return
    P0->>+ P7: calls
    P7-->>- P0: return
    P0->>+ P188: calls
    P188-->>- P0: return
    P0->>+ P9: calls
    P9-->>- P0: return
    P0->>+ P169: calls
    P169-->>- P0: return
    P0->>+ P189: calls
    P189-->>- P0: return
    P0->>+ P14: calls
    P14-->>- P0: return
    P0->>+ P15: calls
    P15-->>- P0: return
    P0->>+ P17: calls
    P17-->>- P0: return
    P0->>+ P18: calls
    P18-->>- P0: return
    P0->>+ P20: calls
    P20-->>- P0: return
    P0->>+ P190: calls
    P190-->>- P0: return
    P0->>+ P191: calls
    P191-->>- P0: return
    P0->>+ P21: calls
    P21-->>- P0: return
    P0->>+ P23: calls
    P23-->>- P0: return
    P0->>+ P192: calls
    P192-->>- P0: return
    P0->>+ P24: calls
    P24-->>- P0: return
    P0->>+ P26: calls
    P26-->>- P0: return
    P0->>+ P27: calls
    P27-->>- P0: return
    P0->>+ P28: calls
    P28-->>- P0: return
    P0->>+ P29: calls
    P29-->>- P0: return
    P0->>+ P30: calls
    P30-->>- P0: return
    P0->>+ P193: calls
    P193-->>- P0: return
    P0->>+ P31: calls
    P31-->>- P0: return
    P0->>+ P194: calls
    P194-->>- P0: return
    P0->>+ P195: calls
    P195-->>- P0: return
    P0->>+ P33: calls
    P33-->>- P0: return
    P0->>+ P196: calls
    P196-->>- P0: return
    P0->>+ P197: calls
    P197-->>- P0: return
    P0->>+ P198: calls
    P198-->>- P0: return
    P0->>+ P199: calls
    P199-->>- P0: return
    P0->>+ P200: calls
    P200-->>- P0: return
    P0->>+ P172: calls
    P172-->>- P0: return
    P0->>+ P201: calls
    P201-->>- P0: return
    P0->>+ P38: calls
    P38-->>- P0: return
    P0->>+ P202: calls
    P202-->>- P0: return
    P0->>+ P39: calls
    P39-->>- P0: return
    P0->>+ P203: calls
    P203-->>- P0: return
    P0->>+ P40: calls
    P40-->>- P0: return
    P0->>+ P41: calls
    P41-->>- P0: return
    P0->>+ P42: calls
    P42-->>- P0: return
    P0->>+ P204: calls
    P204-->>- P0: return
    P0->>+ P43: calls
    P43-->>- P0: return
    P0->>+ P44: calls
    P44-->>- P0: return
    P0->>+ P205: calls
    P205-->>- P0: return
    P0->>+ P49: calls
    P49-->>- P0: return
    P0->>+ P206: calls
    P206-->>- P0: return
    P0->>+ P207: calls
    P207-->>- P0: return
    P0->>+ P52: calls
    P52-->>- P0: return
    P0->>+ P208: calls
    P208-->>- P0: return
    P0->>+ P209: calls
    P209-->>- P0: return
    P0->>+ P53: calls
    P53-->>- P0: return
    P0->>+ P54: calls
    P54-->>- P0: return
    P0->>+ P173: calls
    P173-->>- P0: return
    P0->>+ P55: calls
    P55-->>- P0: return
    P0->>+ P210: calls
    P210-->>- P0: return
    P0->>+ P211: calls
    P211-->>- P0: return
    P0->>+ P212: calls
    P212-->>- P0: return
    P0->>+ P213: calls
    P213-->>- P0: return
    P0->>+ P57: calls
    P57-->>- P0: return
    P0->>+ P58: calls
    P58-->>- P0: return
    P0->>+ P214: calls
    P214-->>- P0: return
    P0->>+ P215: calls
    P215-->>- P0: return
    P0->>+ P216: calls
    P216-->>- P0: return
    P0->>+ P217: calls
    P217-->>- P0: return
    P0->>+ P62: calls
    P62-->>- P0: return
    P0->>+ P218: calls
    P218-->>- P0: return
    P0->>+ P219: calls
    P219-->>- P0: return
    P0->>+ P63: calls
    P63-->>- P0: return
    P0->>+ P220: calls
    P220-->>- P0: return
    P0->>+ P221: calls
    P221-->>- P0: return
    P0->>+ P174: calls
    P174-->>- P0: return
    P0->>+ P222: calls
    P222-->>- P0: return
    P0->>+ P223: calls
    P223-->>- P0: return
    P0->>+ P224: calls
    P224-->>- P0: return
    P0->>+ P225: calls
    P225-->>- P0: return
    P0->>+ P65: calls
    P65-->>- P0: return
    P0->>+ P226: calls
    P226-->>- P0: return
    P0->>+ P227: calls
    P227-->>- P0: return
    P0->>+ P66: calls
    P66-->>- P0: return
    P0->>+ P67: calls
    P67-->>- P0: return
    P0->>+ P228: calls
    P228-->>- P0: return
    P0->>+ P175: calls
    P175-->>- P0: return
    P0->>+ P229: calls
    P229-->>- P0: return
    P0->>+ P230: calls
    P230-->>- P0: return
    P0->>+ P231: calls
    P231-->>- P0: return
    P0->>+ P70: calls
    P70-->>- P0: return
    P0->>+ P71: calls
    P71-->>- P0: return
    P0->>+ P232: calls
    P232-->>- P0: return
    P0->>+ P176: calls
    P176-->>- P0: return
    P0->>+ P233: calls
    P233-->>- P0: return
    P0->>+ P72: calls
    P72-->>- P0: return
    P0->>+ P73: calls
    P73-->>- P0: return
    P0->>+ P74: calls
    P74-->>- P0: return
    P0->>+ P75: calls
    P75-->>- P0: return
    P0->>+ P234: calls
    P234-->>- P0: return
    P0->>+ P235: calls
    P235-->>- P0: return
    P0->>+ P81: calls
    P81-->>- P0: return
    P0->>+ P236: calls
    P236-->>- P0: return
    P0->>+ P237: calls
    P237-->>- P0: return
    P0->>+ P238: calls
    P238-->>- P0: return
    P0->>+ P84: calls
    P84-->>- P0: return
    P0->>+ P239: calls
    P239-->>- P0: return
    P0->>+ P240: calls
    P240-->>- P0: return
    P0->>+ P241: calls
    P241-->>- P0: return
    P0->>+ P85: calls
    P85-->>- P0: return
    P0->>+ P242: calls
    P242-->>- P0: return
    P0->>+ P243: calls
    P243-->>- P0: return
    P0->>+ P244: calls
    P244-->>- P0: return
    P0->>+ P245: calls
    P245-->>- P0: return
    P0->>+ P246: calls
    P246-->>- P0: return
    P0->>+ P180: calls
    P180-->>- P0: return
    P0->>+ P247: calls
    P247-->>- P0: return
    P0->>+ P86: calls
    P86-->>- P0: return
    P0->>+ P87: calls
    P87-->>- P0: return
    P0->>+ P248: calls
    P248-->>- P0: return
    P0->>+ P249: calls
    P249-->>- P0: return
    P0->>+ P181: calls
    P181-->>- P0: return
    P0->>+ P89: calls
    P89-->>- P0: return
    P0->>+ P250: calls
    P250-->>- P0: return
    P0->>+ P251: calls
    P251-->>- P0: return
    P0->>+ P91: calls
    P91-->>- P0: return
    P0->>+ P252: calls
    P252-->>- P0: return
    P0->>+ P253: calls
    P253-->>- P0: return
    P0->>+ P254: calls
    P254-->>- P0: return
    P0->>+ P255: calls
    P255-->>- P0: return
    P0->>+ P256: calls
    P256-->>- P0: return
    P0->>+ P257: calls
    P257-->>- P0: return
    P0->>+ P258: calls
    P258-->>- P0: return
    P0->>+ P98: calls
    P98-->>- P0: return
    P0->>+ P99: calls
    P99-->>- P0: return
    P0->>+ P259: calls
    P259-->>- P0: return
    P0->>+ P100: calls
    P100-->>- P0: return
    P0->>+ P260: calls
    P260-->>- P0: return
    P0->>+ P261: calls
    P261-->>- P0: return
    P0->>+ P101: calls
    P101-->>- P0: return
    P0->>+ P262: calls
    P262-->>- P0: return
    P0->>+ P263: calls
    P263-->>- P0: return
    P0->>+ P264: calls
    P264-->>- P0: return
    P0->>+ P184: calls
    P184-->>- P0: return
    P0->>+ P265: calls
    P265-->>- P0: return
    P0->>+ P266: calls
    P266-->>- P0: return
    P0->>+ P114: calls
    P114-->>- P0: return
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
    P0->>+ P121: calls
    P121-->>- P0: return
    P0->>+ P272: calls
    P272-->>- P0: return
    P0->>+ P273: calls
    P273-->>- P0: return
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
    P0->>+ P130: calls
    P130-->>- P0: return
    P0->>+ P279: calls
    P279-->>- P0: return
    P0->>+ P280: calls
    P280-->>- P0: return
    P0->>+ P281: calls
    P281-->>- P0: return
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
    P0->>+ P143: calls
    P143-->>- P0: return
    P0->>+ P287: calls
    P287-->>- P0: return
    P0->>+ P288: calls
    P288-->>- P0: return
    P0->>+ P289: calls
    P289-->>- P0: return
    P0->>+ P147: calls
    P147-->>- P0: return
    P0->>+ P290: calls
    P290-->>- P0: return
    P0->>+ P291: calls
    P291-->>- P0: return
    P0->>+ P292: calls
    P292-->>- P0: return
    P0->>+ P293: calls
    P293-->>- P0: return
    P0->>+ P294: calls
    P294-->>- P0: return
    P0->>+ P151: calls
    P151-->>- P0: return
    P0->>+ P295: calls
    P295-->>- P0: return
    P0->>+ P296: calls
    P296-->>- P0: return
    P0->>+ P297: calls
    P297-->>- P0: return
    P0->>+ P298: calls
    P298-->>- P0: return
    P0->>+ P299: calls
    P299-->>- P0: return
    P0->>+ P300: calls
    P300-->>- P0: return
    P0->>+ P301: calls
    P301-->>- P0: return
    P0->>+ P302: calls
    P302-->>- P0: return
    P0->>+ P303: calls
    P303-->>- P0: return
    P0->>+ P161: calls
    P161-->>- P0: return
    P0->>+ P304: calls
    P304-->>- P0: return
    P0->>+ P305: calls
    P305-->>- P0: return
    P0->>+ P306: calls
    P306-->>- P0: return
    P0->>+ P307: calls
    P307-->>- P0: return
    P0->>+ P308: calls
    P308-->>- P0: return
    P0->>+ P309: calls
    P309-->>- P0: return
    P0->>+ P310: calls
    P310-->>- P0: return
```

## Connections by Relation

### calls
- [[sha256()]] `INFERRED`
- [[convert()]] `INFERRED`
- [[main()]] `INFERRED`
- [[build()]] `INFERRED`
- [[prepare()]] `INFERRED`
- [[main()]] `INFERRED`
- [[.read()]] `INFERRED`
- [[main()]] `INFERRED`
- [[make_fixture()]] `INFERRED`
- [[build_images_manifest()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[load_calib()]] `INFERRED`
- [[main()]] `INFERRED`
- [[run()]] `INFERRED`
- [[main()]] `INFERRED`
- [[main()]] `INFERRED`
- [[export_evaluation_artifacts()]] `INFERRED`
- [[main()]] `INFERRED`

### contains
- [[build_detailed_report_2026-10-06.js]] `EXTRACTED`

---

*Part of the graphify knowledge wiki. See [[index]] to navigate.*
