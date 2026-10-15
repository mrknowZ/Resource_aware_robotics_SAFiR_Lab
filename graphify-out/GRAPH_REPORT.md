# Graph Report - /home/holetown/resource_aware_exploration  (2026-10-15)

## Corpus Check
- 306 files · ~3,890,025 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2733 nodes · 6739 edges · 54 communities detected
- Extraction: 59% EXTRACTED · 41% INFERRED · 0% AMBIGUOUS · INFERRED: 2787 edges (avg confidence: 0.79)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 19|Community 19]]
- [[_COMMUNITY_Community 20|Community 20]]
- [[_COMMUNITY_Community 21|Community 21]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]
- [[_COMMUNITY_Community 24|Community 24]]
- [[_COMMUNITY_Community 25|Community 25]]
- [[_COMMUNITY_Community 26|Community 26]]
- [[_COMMUNITY_Community 27|Community 27]]
- [[_COMMUNITY_Community 28|Community 28]]
- [[_COMMUNITY_Community 29|Community 29]]
- [[_COMMUNITY_Community 30|Community 30]]
- [[_COMMUNITY_Community 31|Community 31]]
- [[_COMMUNITY_Community 32|Community 32]]
- [[_COMMUNITY_Community 33|Community 33]]
- [[_COMMUNITY_Community 34|Community 34]]
- [[_COMMUNITY_Community 35|Community 35]]
- [[_COMMUNITY_Community 36|Community 36]]
- [[_COMMUNITY_Community 37|Community 37]]
- [[_COMMUNITY_Community 38|Community 38]]
- [[_COMMUNITY_Community 39|Community 39]]
- [[_COMMUNITY_Community 40|Community 40]]
- [[_COMMUNITY_Community 41|Community 41]]
- [[_COMMUNITY_Community 42|Community 42]]
- [[_COMMUNITY_Community 43|Community 43]]
- [[_COMMUNITY_Community 44|Community 44]]
- [[_COMMUNITY_Community 45|Community 45]]
- [[_COMMUNITY_Community 46|Community 46]]
- [[_COMMUNITY_Community 47|Community 47]]
- [[_COMMUNITY_Community 48|Community 48]]
- [[_COMMUNITY_Community 49|Community 49]]
- [[_COMMUNITY_Community 50|Community 50]]
- [[_COMMUNITY_Community 51|Community 51]]
- [[_COMMUNITY_Community 52|Community 52]]
- [[_COMMUNITY_Community 53|Community 53]]

## God Nodes (most connected - your core abstractions)
1. `OPEN` - 189 edges
2. `path` - 163 edges
3. `guard_outputs()` - 110 edges
4. `load()` - 106 edges
5. `add_overwrite_argument()` - 78 edges
6. `sha256()` - 47 edges
7. `Grid` - 46 edges
8. `convert()` - 45 edges
9. `read_table()` - 41 edges
10. `build()` - 35 edges

## Toxic Hotspots (high risk + high activity)
1. `main()` - Risk Score: 71% (FUNCTION)

## Surprising Connections (you probably didn't know these)
- `set_pic()` --calls--> `OPEN`  [INFERRED]
  /home/holetown/resource_aware_exploration/docs/reports/presentations/build_week10_from_week08.py → /home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js
- `(start, end) of a straight lane along the layout's strips: northings for north/s` --uses--> `PathFollower`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/tt_capture_run.py → /home/holetown/resource_aware_exploration/scripts/path_follow.py
- `test_explicit_fold_rejects_missing_group()` --calls--> `make_explicit_folds()`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/tests/test_safety_data_boundaries.py → /home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py
- `Every ~spacing_m along a cell path, plus the last cell; returns [[E, N], ...].` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/plan_drive_paths.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py
- `World (E, N) and ground elevation (m, up, Husky-frame origin) of every valid dep` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/plan_multiobjective.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.01
Nodes (292): corr_at(), main(), scan(), video_yaw_rate(), do_front(), init_drone(), init_front(), main() (+284 more)

### Community 1 - "Community 1"

Cohesion: 0.02
Nodes (170): sha256(), errors(), evaluate(), load_manifest(), main(), model(), normalization(), Patches (+162 more)

### Community 2 - "Community 2"

Cohesion: 0.02
Nodes (182): _inside_polygon(), load_frames(), main(), Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...]., run(), surface_map(), truth_medians(), geometry() (+174 more)

### Community 3 - "Community 3"

Cohesion: 0.02
Nodes (156): main(), source_hashes(), main(), run(), page(), set_pic(), set_table(), set_text() (+148 more)

### Community 4 - "Community 4"

Cohesion: 0.03
Nodes (145): camera_info(), cmd_run(), cmd_table(), focal_px(), ground_pixel_height(), main(), make_table(), measured_pitch() (+137 more)

### Community 5 - "Community 5"

Cohesion: 0.03
Nodes (101): dijkstra(), 8-connected Dijkstra on a cost map. Edge cost = step length (m) *     (distance_, main(), Wait until a logger subprocess prints `marker`. Reads the pipe with os.read (unb, Which plugin build sent the counters: the deploy stamp, and whether the .so on d, One wheel_energy.txt row from a getCarState response; fails loudly if the fields, wait_ready(), wheel_energy_build_info() (+93 more)

### Community 6 - "Community 6"

Cohesion: 0.03
Nodes (89): Enum, main(), Teleop, capture_terminal_quiescence_evidence(), evaluate_stop_commands(), evaluate_stop_odometry(), FirstMotionWatchdog, format_blockers() (+81 more)

### Community 7 - "Community 7"

Cohesion: 0.03
Nodes (95): analyze(), _inside(), main(), Point-in-polygon (ray casting) in (N, E); same result as a bounding box for axis, region_of(), cumdist(), find_table(), load_passes() (+87 more)

### Community 8 - "Community 8"

Cohesion: 0.03
Nodes (60): ACCENT, bullet(), caption(), children, doc, {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, ImageRun, LevelFormat, Footer, PageNumber, BorderStyle, TableOfContents,
}, FAIL, FIG (+52 more)

### Community 9 - "Community 9"

Cohesion: 0.03
Nodes (58): do_drone(), main(), Read a file, optionally only its head/tail, so huge logs stay affordable., read_slice(), inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., timing() (+50 more)

### Community 10 - "Community 10"

Cohesion: 0.05
Nodes (72): Step through a power series. ``dt`` scalar or per-sample array (power held over, build_datasets_index(), build_experiments_index(), build_results_index(), citation_texts(), cited_in(), count_files(), date_from_name() (+64 more)

### Community 11 - "Community 11"

Cohesion: 0.06
Nodes (61): Grid, build_map(), cmd_plans(), cmd_validate(), git_commit(), lidar_model(), load_frames(), load_scans() (+53 more)

### Community 12 - "Community 12"

Cohesion: 0.05
Nodes (63): band_power(), enu(), load(), main(), style(), windows(), make_fixture(), Generate geometry/signal test fixtures, never a research dataset. (+55 more)

### Community 13 - "Community 13"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 14 - "Community 14"

Cohesion: 0.06
Nodes (46): Battery, BatteryParams, current_from_power(), electrical_power(), get_params(), Robot battery model: state of charge, open-circuit voltage, internal resistance,, Stateful battery. ``step(p_elec, dt)`` or ``step_mech(p_mech, dt)``; ``run(p_ele, Invert the OCV table (needs a strictly increasing ocv_v); clips to the table ran (+38 more)

### Community 15 - "Community 15"

Cohesion: 0.05
Nodes (62): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), Shortest paths on the traversable grid and the supervisor's outputs along a path, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+54 more)

### Community 16 - "Community 16"

Cohesion: 0.07
Nodes (42): build_forest(), ensure_materials(), log(), main(), mesh_actor(), Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.  Creates, require(), spawn() (+34 more)

### Community 17 - "Community 17"

Cohesion: 0.06
Nodes (59): make_fixture_capture(), Tests for scripts/trajectory_outcomes.py pure functions (synthetic tracks; no ca, A synthetic, labelled FIXTURE capture (never data): a 4 m-radius quarter circle, FIXTURE end to end. Uses the real check_capture when importable (herculesvenv);, test_cluster_bootstrap_on_identical_drives_has_no_spread(), test_crossing_times_attributes_a_stall_to_its_window(), test_distance_to_polyline(), test_fixture_capture_end_to_end() (+51 more)

### Community 18 - "Community 18"

Cohesion: 0.06
Nodes (50): Check that the frozen risk model uses training events and combines segment risks, test_fit_uses_labeled_segments_only_and_keeps_empty_cells_finite(), test_route_risk_is_probability_of_at_least_one_stall(), test_score_requires_capture_gates_and_observed_event(), _plans(), Tests for the area-definition and reachable-path options of scripts/trajectory_t, _rows(), test_default_area_is_the_label_and_adds_no_keys() (+42 more)

### Community 19 - "Community 19"

Cohesion: 0.07
Nodes (46): dm(), flatten(), main(), Nmea, nmea_ok(), open_reader(), qa(), Motion segments from filtered odometry speed; hysteresis + merge short stops. (+38 more)

### Community 20 - "Community 20"

Cohesion: 0.11
Nodes (36): main(), assess(), audit_bag(), digest(), finite(), live_probe(), load_config(), main() (+28 more)

### Community 21 - "Community 21"

Cohesion: 0.08
Nodes (35): main(), patch_features(), Rank correlation with average ranks for ties., Closed-form ridge on standardised features; the intercept is not penalised., ridge_fit(), spearman(), enu(), icp() (+27 more)

### Community 22 - "Community 22"

Cohesion: 0.13
Nodes (24): _blocked(), claim(), clients(), collision_survey(), collision_z(), depth_points(), destroy_all(), drone_state() (+16 more)

### Community 23 - "Community 23"

Cohesion: 0.12
Nodes (22): gate_reported_speed(), gate_speed_floor(), lane_reference(), Return (throttle to send, brake, integ) for target speed v_ref and measured spee, Chatter-free speed control for the api-brake plugin (2026-10-15). One signed com, Printed speeds at or below this are start-up/stop samples and are left out of th, Median of the printed speeds above gate_speed_floor(target_speed); None if there, Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw): (+14 more)

### Community 24 - "Community 24"

Cohesion: 0.16
Nodes (13): blob(), main(), make_spec(), place_blobs(), Regular polygon [[n, e], ...] approximating a circle of radius r centred at (n,, Random non-overlapping centres inside box (n0, n1, e0, e1), each blob fully insi, _Grid, surface_map: strip rectangles keep the bounding-box rule; field blobs use point- (+5 more)

### Community 25 - "Community 25"

Cohesion: 0.36
Nodes (14): asset_class_name(), blueprint_subobjects(), collect_report(), configure_materials(), configure_pawn_blueprint(), configure_wheel_blueprint(), import_skeletal_source(), load_or_duplicate() (+6 more)

### Community 26 - "Community 26"

Cohesion: 0.23
Nodes (11): main(), parse_nvidia_smi(), First GPU line 'util, mem_mb, temp_c, power_w' -> dict of floats; unreadable fie, read_gpu(), read_tctl(), sample(), resource_logger: nvidia-smi parsing keeps unreadable fields empty (never invents, test_parse_empty_output() (+3 more)

### Community 27 - "Community 27"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 28 - "Community 28"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 29 - "Community 29"

Cohesion: 0.36
Nodes (9): boot_diff(), boot_pairs(), fold_train_runs(), mae(), main(), fold dir -> set of TRAIN runs, from the fold's own dataset.json., Cluster-by-run bootstrap of (model - constant) RMSE/MAE. rows: list of dicts., Cluster-by-run bootstrap of RMSE(m1) - RMSE(m2) for model pairs (paired: same re (+1 more)

### Community 30 - "Community 30"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 31 - "Community 31"

Cohesion: 0.42
Nodes (8): drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot(), wait_for_port(), _write_ppm()

### Community 32 - "Community 32"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 33 - "Community 33"

Cohesion: 0.52
Nodes (6): finish(), get_progress(), ground_trace_z(), log(), on_tick(), check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U

### Community 34 - "Community 34"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 35 - "Community 35"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 36 - "Community 36"

Cohesion: 0.5
Nodes (0):

### Community 37 - "Community 37"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 38 - "Community 38"

Cohesion: 0.67
Nodes (1): Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, ga

### Community 39 - "Community 39"

Cohesion: 0.67
Nodes (0):

### Community 40 - "Community 40"

Cohesion: 0.67
Nodes (0):

### Community 41 - "Community 41"

Cohesion: 1.0
Nodes (1): Test and create procedural forest materials in Unreal Engine.

### Community 42 - "Community 42"

Cohesion: 1.0
Nodes (0):

### Community 43 - "Community 43"

Cohesion: 1.0
Nodes (0):

### Community 44 - "Community 44"

Cohesion: 1.0
Nodes (1): Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:

### Community 45 - "Community 45"

Cohesion: 1.0
Nodes (1): Build an explicitly synthetic pipeline fixture; never use as research evidence.

### Community 46 - "Community 46"

Cohesion: 1.0
Nodes (0):

### Community 47 - "Community 47"

Cohesion: 1.0
Nodes (0):

### Community 48 - "Community 48"

Cohesion: 1.0
Nodes (1): Return one canonical absolute ROS namespace.

### Community 49 - "Community 49"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 50 - "Community 50"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 51 - "Community 51"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

### Community 52 - "Community 52"

Cohesion: 1.0
Nodes (0):

### Community 53 - "Community 53"

Cohesion: 1.0
Nodes (0):

## Knowledge Gaps
- **500 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+495 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 41`** (2 nodes): `test_mat.py`, `Test and create procedural forest materials in Unreal Engine.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 42`** (2 nodes): `make_area_holdout_dataset.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 43`** (2 nodes): `main()`, `drone_follow.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 44`** (2 nodes): `Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:`, `bag_tf_dump.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 45`** (2 nodes): `run_fixture.py`, `Build an explicitly synthetic pipeline fixture; never use as research evidence.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 47`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 48`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 49`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 50`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 51`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 52`** (1 nodes): `setup.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 53`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
