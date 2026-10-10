# Graph Report - /home/holetown/resource_aware_exploration  (2026-10-10)

## Corpus Check
- 259 files · ~3,789,633 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2498 nodes · 5550 edges · 69 communities detected
- Extraction: 65% EXTRACTED · 35% INFERRED · 0% AMBIGUOUS · INFERRED: 1965 edges (avg confidence: 0.79)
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
- [[_COMMUNITY_Community 54|Community 54]]
- [[_COMMUNITY_Community 55|Community 55]]
- [[_COMMUNITY_Community 56|Community 56]]
- [[_COMMUNITY_Community 57|Community 57]]
- [[_COMMUNITY_Community 58|Community 58]]
- [[_COMMUNITY_Community 59|Community 59]]
- [[_COMMUNITY_Community 60|Community 60]]
- [[_COMMUNITY_Community 61|Community 61]]
- [[_COMMUNITY_Community 62|Community 62]]
- [[_COMMUNITY_Community 63|Community 63]]
- [[_COMMUNITY_Community 64|Community 64]]
- [[_COMMUNITY_Community 65|Community 65]]
- [[_COMMUNITY_Community 66|Community 66]]
- [[_COMMUNITY_Community 67|Community 67]]
- [[_COMMUNITY_Community 68|Community 68]]

## God Nodes (most connected - your core abstractions)
1. `path` - 147 edges
2. `OPEN` - 121 edges
3. `load()` - 55 edges
4. `save()` - 44 edges
5. `Grid` - 44 edges
6. `convert()` - 40 edges
7. `sha256()` - 37 edges
8. `write()` - 34 edges
9. `build()` - 34 edges
10. `now()` - 30 edges

## Toxic Hotspots (high risk + high activity)
1. `main()` - Risk Score: 71% (FUNCTION)

## Surprising Connections (you probably didn't know these)
- `test_module_is_numpy_only()` --calls--> `OPEN`  [INFERRED]
  /home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py → /home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js
- `(start, end) of a straight lane along the layout's strips: northings for north/s` --uses--> `PathFollower`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/tt_capture_run.py → /home/holetown/resource_aware_exploration/scripts/path_follow.py
- `test_gpu_yield_waits_for_hold_file()` --calls--> `wait_for_gpu()`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/tests/test_paper_protocol_cv.py → /home/holetown/resource_aware_exploration/scripts/paper_protocol_cv.py
- `Loads one trained checkpoint and predicts de-normalized labels for 64 px patches` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/build_costmap.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py
- `Checkpoint from scripts/paper_final_train.py (paper protocol, W6 2026-10-02): si` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/build_costmap.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.02
Nodes (150): sha256(), errors(), evaluate(), load_manifest(), main(), model(), normalization(), Patches (+142 more)

### Community 1 - "Community 1"

Cohesion: 0.02
Nodes (164): _inside_polygon(), load_frames(), main(), Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...]., run(), surface_map(), truth_medians(), combine_frames() (+156 more)

### Community 2 - "Community 2"

Cohesion: 0.02
Nodes (161): camera_info(), cmd_report(), cmd_run(), cmd_table(), focal_px(), ground_pixel_height(), main(), make_table() (+153 more)

### Community 3 - "Community 3"

Cohesion: 0.02
Nodes (155): main(), Read a file, optionally only its head/tail, so huge logs stay affordable., read_slice(), path, main(), link_tree(), main(), sha() (+147 more)

### Community 4 - "Community 4"

Cohesion: 0.02
Nodes (107): corr_at(), main(), scan(), video_yaw_rate(), band_power(), enu(), load(), main() (+99 more)

### Community 5 - "Community 5"

Cohesion: 0.03
Nodes (77): _build_mlp_head(), costmap_to_world_coords(), load_dino_costmap(), Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the, Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability, Loads spatial patch tokens or predictions and constructs a 2D terrain costmap., Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m, Blends overlapping 2D terrain cost patches using weighted averaging into a globa (+69 more)

### Community 6 - "Community 6"

Cohesion: 0.04
Nodes (95): ground_raster(), main(), make_fixture(), NadirCamera, Known motion along y=0: parked t_park s, then commanded v_cmd until t_stop, then, Write FIXTURE_drone.mp4, FIXTURE_still.png (no robot), FIXTURE_layout.csv, FIXTU, Pinhole camera at (cx_m, cy_m, altitude) in the lane frame (z up), image u along, Procedural ground in the lane frame: green 'grass' noise with a grey 'gravel' ba (+87 more)

### Community 7 - "Community 7"

Cohesion: 0.03
Nodes (89): analyze(), _inside(), main(), Point-in-polygon (ray casting) in (N, E); same result as a bounding box for axis, region_of(), _m(), main(), parse_segments() (+81 more)

### Community 8 - "Community 8"

Cohesion: 0.05
Nodes (55): inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., timing(), Exception, Aborted, build_config(), _check_abort() (+47 more)

### Community 9 - "Community 9"

Cohesion: 0.05
Nodes (51): capture_terminal_quiescence_evidence(), evaluate_stop_commands(), evaluate_stop_odometry(), FirstMotionWatchdog, main(), Return planar yaw from a geometry_msgs Quaternion., Return the signed shortest angular difference in radians., Snapshot the exact upstream zero available at the terminal epoch. (+43 more)

### Community 10 - "Community 10"

Cohesion: 0.04
Nodes (37): WARN, HerculesCameraBridge, main(), generate_launch_description(), HerculesROSBridge, main(), quat_to_rot_matrix(), main() (+29 more)

### Community 11 - "Community 11"

Cohesion: 0.05
Nodes (67): cumdist(), find_table(), load_passes(), main(), CSV or CSV.GZ -> {column: float array} (non-numeric columns dropped)., Integral of y over [ta, tb] (linear interpolation at the edges)., read_table(), trapz_window() (+59 more)

### Community 12 - "Community 12"

Cohesion: 0.05
Nodes (59): gate_reported_speed(), gate_speed_floor(), lane_reference(), Return (throttle to send, effective brake, integ) for target speed v_ref and mea, Printed speeds at or below this are start-up/stop samples and are left out of th, Median of the printed speeds above gate_speed_floor(target_speed); None if there, Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw):, speed_command() (+51 more)

### Community 13 - "Community 13"

Cohesion: 0.06
Nodes (50): Battery, BatteryParams, current_from_power(), electrical_power(), get_params(), Robot battery model: state of charge, open-circuit voltage, internal resistance,, Stateful battery. ``step(p_elec, dt)`` or ``step_mech(p_mech, dt)``; ``run(p_ele, Step through a power series. ``dt`` scalar or per-sample array (power held over (+42 more)

### Community 14 - "Community 14"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 15 - "Community 15"

Cohesion: 0.05
Nodes (62): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.  Implements 8-co, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+54 more)

### Community 16 - "Community 16"

Cohesion: 0.06
Nodes (53): annotate(), Draw a crosshair, clipped to the frame, without pulling in a draw library., _stamp(), main(), patch_features(), Rank correlation with average ranks for ties., Closed-form ridge on standardised features; the intercept is not penalised., ridge_fit() (+45 more)

### Community 17 - "Community 17"

Cohesion: 0.07
Nodes (41): main(), (height above the Husky, horizontal distance to the station point), metres., station_error(), main(), wrap_deg(), check_run(), main(), Planner (+33 more)

### Community 18 - "Community 18"

Cohesion: 0.06
Nodes (55): make_fixture(), Generate geometry/signal test fixtures, never a research dataset., main(), Copy the dataset, reassigning splits so test_run is held out., Preserve subprocess evidence; a failed fold can never become a result., Require exact test membership, finite values and unchanged targets., run_checked(), spearman() (+47 more)

### Community 19 - "Community 19"

Cohesion: 0.06
Nodes (49): Check that the frozen risk model uses training events and combines segment risks, test_fit_uses_labeled_segments_only_and_keeps_empty_cells_finite(), test_route_risk_is_probability_of_at_least_one_stall(), test_score_requires_capture_gates_and_observed_event(), _plans(), Tests for the area-definition and reachable-path options of scripts/trajectory_t, _rows(), test_default_area_is_the_label_and_adds_no_keys() (+41 more)

### Community 20 - "Community 20"

Cohesion: 0.1
Nodes (32): main(), quat(), Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.  Only get, ReadOnlyLidar, vec(), format_blockers(), LifecycleReadinessMonitor, _mark_error() (+24 more)

### Community 21 - "Community 21"

Cohesion: 0.11
Nodes (34): main(), assess(), audit_bag(), digest(), finite(), live_probe(), load_config(), main() (+26 more)

### Community 22 - "Community 22"

Cohesion: 0.1
Nodes (39): parse_dji_srt(), Best-effort parser for DJI-style per-frame .SRT telemetry: cue start (video time, build_experiments_index(), build_results_index(), citation_texts(), cited_in(), count_files(), date_from_name() (+31 more)

### Community 23 - "Community 23"

Cohesion: 0.07
Nodes (17): BaseHTTPRequestHandler, count(), Handler, Listener, main(), Poll robot recording status over SSH (read-only: tmux ls, du)., rec_status_loop(), snapshot() (+9 more)

### Community 24 - "Community 24"

Cohesion: 0.11
Nodes (28): dm(), flatten(), Nmea, nmea_ok(), open_reader(), qa(), Motion segments from filtered odometry speed; hysteresis + merge short stops., segment_passes() (+20 more)

### Community 25 - "Community 25"

Cohesion: 0.13
Nodes (24): _blocked(), claim(), clients(), collision_survey(), collision_z(), depth_points(), destroy_all(), drone_state() (+16 more)

### Community 26 - "Community 26"

Cohesion: 0.22
Nodes (22): build_forest(), ensure_materials(), log(), main(), mesh_actor(), Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.  Creates, require(), spawn() (+14 more)

### Community 27 - "Community 27"

Cohesion: 0.1
Nodes (18): ACCENT, bullet(), caption(), children, doc, {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, ImageRun, LevelFormat, Footer, PageNumber, BorderStyle, TableOfContents,
}, FAIL, FIG (+10 more)

### Community 28 - "Community 28"

Cohesion: 0.16
Nodes (13): blob(), main(), make_spec(), place_blobs(), Regular polygon [[n, e], ...] approximating a circle of radius r centred at (n,, Random non-overlapping centres inside box (n0, n1, e0, e1), each blob fully insi, _Grid, surface_map: strip rectangles keep the bounding-box rule; field blobs use point- (+5 more)

### Community 29 - "Community 29"

Cohesion: 0.22
Nodes (9): main(), Mp4, parse(), quat_euler(), (offset, size) of every sample; assumes one sample per chunk (true for DJI files, Generic protobuf walk → {dotted field path: first value}; nested messages are re, s64(), varint() (+1 more)

### Community 30 - "Community 30"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 31 - "Community 31"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 32 - "Community 32"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 33 - "Community 33"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 34 - "Community 34"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 35 - "Community 35"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 36 - "Community 36"

Cohesion: 0.67
Nodes (3): forward_clearance(), main(), Split LiDAR points (already filtered to points ahead) into left/right     halves

### Community 37 - "Community 37"

Cohesion: 0.83
Nodes (3): clear_vehicle(), main(), roll_pitch_yaw_deg()

### Community 38 - "Community 38"

Cohesion: 0.83
Nodes (3): grid_points(), inside(), main()

### Community 39 - "Community 39"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 40 - "Community 40"

Cohesion: 1.0
Nodes (2): main(), rpy()

### Community 41 - "Community 41"

Cohesion: 0.67
Nodes (1): Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, ga

### Community 42 - "Community 42"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 43 - "Community 43"

Cohesion: 0.67
Nodes (0):

### Community 44 - "Community 44"

Cohesion: 0.67
Nodes (0):

### Community 45 - "Community 45"

Cohesion: 1.0
Nodes (1): Test and create procedural forest materials in Unreal Engine.

### Community 46 - "Community 46"

Cohesion: 1.0
Nodes (0):

### Community 47 - "Community 47"

Cohesion: 1.0
Nodes (0):

### Community 48 - "Community 48"

Cohesion: 1.0
Nodes (0):

### Community 49 - "Community 49"

Cohesion: 1.0
Nodes (1): Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:

### Community 50 - "Community 50"

Cohesion: 1.0
Nodes (0):

### Community 51 - "Community 51"

Cohesion: 1.0
Nodes (1): Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t

### Community 52 - "Community 52"

Cohesion: 1.0
Nodes (0):

### Community 53 - "Community 53"

Cohesion: 1.0
Nodes (0):

### Community 54 - "Community 54"

Cohesion: 1.0
Nodes (0):

### Community 55 - "Community 55"

Cohesion: 1.0
Nodes (0):

### Community 56 - "Community 56"

Cohesion: 1.0
Nodes (0):

### Community 57 - "Community 57"

Cohesion: 1.0
Nodes (0):

### Community 58 - "Community 58"

Cohesion: 1.0
Nodes (0):

### Community 59 - "Community 59"

Cohesion: 1.0
Nodes (0):

### Community 60 - "Community 60"

Cohesion: 1.0
Nodes (0):

### Community 61 - "Community 61"

Cohesion: 1.0
Nodes (0):

### Community 62 - "Community 62"

Cohesion: 1.0
Nodes (0):

### Community 63 - "Community 63"

Cohesion: 1.0
Nodes (1): Return one canonical absolute ROS namespace.

### Community 64 - "Community 64"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 65 - "Community 65"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 66 - "Community 66"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

### Community 67 - "Community 67"

Cohesion: 1.0
Nodes (0):

### Community 68 - "Community 68"

Cohesion: 1.0
Nodes (0):

## Knowledge Gaps
- **493 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+488 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 45`** (2 nodes): `test_mat.py`, `Test and create procedural forest materials in Unreal Engine.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (2 nodes): `make_area_holdout_dataset.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 47`** (2 nodes): `main()`, `drive_coach.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 48`** (2 nodes): `main()`, `drone_follow.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 49`** (2 nodes): `Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:`, `bag_tf_dump.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 50`** (2 nodes): `trace_ground_z()`, `create_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 51`** (2 nodes): `Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t`, `add_player_start_at.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 52`** (1 nodes): `run_fixture.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 53`** (1 nodes): `check_states.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 54`** (1 nodes): `extract_session_light.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 55`** (1 nodes): `extract_color_frames.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 56`** (1 nodes): `extract_points_npz.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 57`** (1 nodes): `inspect_map.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 58`** (1 nodes): `inspect_hits.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 59`** (1 nodes): `add_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 60`** (1 nodes): `check_both_maps.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 61`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 62`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 63`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 64`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 65`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 66`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 67`** (1 nodes): `setup.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 68`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
