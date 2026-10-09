# Graph Report - /home/holetown/resource_aware_exploration  (2026-10-09)

## Corpus Check
- 247 files · ~3,773,268 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2454 nodes · 5414 edges · 82 communities detected
- Extraction: 65% EXTRACTED · 35% INFERRED · 0% AMBIGUOUS · INFERRED: 1877 edges (avg confidence: 0.79)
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
- [[_COMMUNITY_Community 69|Community 69]]
- [[_COMMUNITY_Community 70|Community 70]]
- [[_COMMUNITY_Community 71|Community 71]]
- [[_COMMUNITY_Community 72|Community 72]]
- [[_COMMUNITY_Community 73|Community 73]]
- [[_COMMUNITY_Community 74|Community 74]]
- [[_COMMUNITY_Community 75|Community 75]]
- [[_COMMUNITY_Community 76|Community 76]]
- [[_COMMUNITY_Community 77|Community 77]]
- [[_COMMUNITY_Community 78|Community 78]]
- [[_COMMUNITY_Community 79|Community 79]]
- [[_COMMUNITY_Community 80|Community 80]]
- [[_COMMUNITY_Community 81|Community 81]]

## God Nodes (most connected - your core abstractions)
1. `path` - 136 edges
2. `OPEN` - 106 edges
3. `save()` - 44 edges
4. `load()` - 44 edges
5. `Grid` - 44 edges
6. `convert()` - 40 edges
7. `sha256()` - 35 edges
8. `build()` - 34 edges
9. `write()` - 33 edges
10. `now()` - 30 edges

## Toxic Hotspots (high risk + high activity)
1. `main()` - Risk Score: 71% (FUNCTION)

## Surprising Connections (you probably didn't know these)
- `write_csv()` --calls--> `OPEN`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/field/drone_lane.py → /home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js
- `test_module_is_numpy_only()` --calls--> `OPEN`  [INFERRED]
  /home/holetown/resource_aware_exploration/ml/terrain_costs/test_labels.py → /home/holetown/resource_aware_exploration/docs/reports/build_detailed_report_2026-10-06.js
- `(start, end) of a straight lane along the layout's strips: northings for north/s` --uses--> `PathFollower`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/tt_capture_run.py → /home/holetown/resource_aware_exploration/scripts/path_follow.py
- `Index: smooth/rough × governor-speed/slow; NaN cost maps use baseline.` --uses--> `CostMap`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/trajectory_stall_test.py → /home/holetown/resource_aware_exploration/scripts/trajectory_test.py
- `Loads one trained checkpoint and predicts de-normalized labels for 64 px patches` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/build_costmap.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.01
Nodes (293): main(), load(), inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., sha256(), timing(), depth_clearance() (+285 more)

### Community 1 - "Community 1"

Cohesion: 0.02
Nodes (165): _inside_polygon(), main(), Even-odd ray test of grid points (gy = N, gx = E) against polygon [[n, e], ...]., run(), surface_map(), truth_medians(), combine_frames(), depth_heights() (+157 more)

### Community 2 - "Community 2"

Cohesion: 0.02
Nodes (117): Enum, HerculesCameraBridge, main(), generate_launch_description(), main(), quat(), Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.  Only get, ReadOnlyLidar (+109 more)

### Community 3 - "Community 3"

Cohesion: 0.03
Nodes (106): errors(), evaluate(), load_manifest(), main(), model(), normalization(), Patches, predictions() (+98 more)

### Community 4 - "Community 4"

Cohesion: 0.04
Nodes (101): ground_raster(), main(), make_fixture(), NadirCamera, Known motion along y=0: parked t_park s, then commanded v_cmd until t_stop, then, Write FIXTURE_drone.mp4, FIXTURE_still.png (no robot), FIXTURE_layout.csv, FIXTU, Pinhole camera at (cx_m, cy_m, altitude) in the lane frame (z up), image u along, Procedural ground in the lane frame: green 'grass' noise with a grey 'gravel' ba (+93 more)

### Community 5 - "Community 5"

Cohesion: 0.03
Nodes (67): _build_mlp_head(), costmap_to_world_coords(), load_dino_costmap(), Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the, Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability, Loads spatial patch tokens or predictions and constructs a 2D terrain costmap., Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m, Blends overlapping 2D terrain cost patches using weighted averaging into a globa (+59 more)

### Community 6 - "Community 6"

Cohesion: 0.04
Nodes (86): corr_at(), main(), scan(), video_yaw_rate(), analyze(), _inside(), Point-in-polygon (ray casting) in (N, E); same result as a bounding box for axis, region_of() (+78 more)

### Community 7 - "Community 7"

Cohesion: 0.05
Nodes (48): Exception, Aborted, build_config(), _check_abort(), classify_step(), Config, EnvError, geometric_steps() (+40 more)

### Community 8 - "Community 8"

Cohesion: 0.05
Nodes (57): Battery, BatteryParams, current_from_power(), electrical_power(), get_params(), Robot battery model: state of charge, open-circuit voltage, internal resistance,, Stateful battery. ``step(p_elec, dt)`` or ``step_mech(p_mech, dt)``; ``run(p_ele, Step through a power series. ``dt`` scalar or per-sample array (power held over (+49 more)

### Community 9 - "Community 9"

Cohesion: 0.05
Nodes (59): gate_reported_speed(), gate_speed_floor(), lane_reference(), Return (throttle to send, effective brake, integ) for target speed v_ref and mea, Printed speeds at or below this are start-up/stop samples and are left out of th, Median of the printed speeds above gate_speed_floor(target_speed); None if there, Projection of (x, y) on the line through (x0, y0) along heading (rad, NED yaw):, speed_command() (+51 more)

### Community 10 - "Community 10"

Cohesion: 0.05
Nodes (65): cumdist(), find_table(), load_passes(), main(), CSV or CSV.GZ -> {column: float array} (non-numeric columns dropped)., Integral of y over [ta, tb] (linear interpolation at the edges)., read_table(), trapz_window() (+57 more)

### Community 11 - "Community 11"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 12 - "Community 12"

Cohesion: 0.06
Nodes (43): main(), (height above the Husky, horizontal distance to the station point), metres., station_error(), main(), wrap_deg(), check_run(), main(), Planner (+35 more)

### Community 13 - "Community 13"

Cohesion: 0.05
Nodes (62): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.  Implements 8-co, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+54 more)

### Community 14 - "Community 14"

Cohesion: 0.06
Nodes (53): band_power(), enu(), main(), style(), windows(), annotate(), detect_fiducial(), drone_tilt_deg() (+45 more)

### Community 15 - "Community 15"

Cohesion: 0.06
Nodes (49): make_fixture(), Generate geometry/signal test fixtures, never a research dataset., main(), Copy the dataset, reassigning splits so test_run is held out., Preserve subprocess evidence; a failed fold can never become a result., Require exact test membership, finite values and unchanged targets., run_checked(), spearman() (+41 more)

### Community 16 - "Community 16"

Cohesion: 0.07
Nodes (46): Predictor, Loads one trained checkpoint and predicts de-normalized labels for 64 px patches, Checkpoint from scripts/paper_final_train.py (paper protocol, W6 2026-10-02): si, main(), blur_vertical(), build_parser(), dino_extractor(), errs() (+38 more)

### Community 17 - "Community 17"

Cohesion: 0.07
Nodes (47): BaseHTTPRequestHandler, parse_dji_srt(), Best-effort parser for DJI-style per-frame .SRT telemetry: cue start (video time, build_experiments_index(), build_results_index(), citation_texts(), cited_in(), count_files() (+39 more)

### Community 18 - "Community 18"

Cohesion: 0.07
Nodes (47): ci95(), classify_point(), cluster_bootstrap_rmse_mae(), compute_labels(), enu_xy_to_ne(), git_commit(), labels_from_terrain_field(), log_entry() (+39 more)

### Community 19 - "Community 19"

Cohesion: 0.07
Nodes (32): collect(), main(), patch_id -> {'run','target','constant', model: pred, 'colour ridge': pred}., spearman(), main(), rmse(), main(), rmse() (+24 more)

### Community 20 - "Community 20"

Cohesion: 0.12
Nodes (32): main(), assess(), audit_bag(), finite(), live_probe(), load_config(), main(), Read-only SQLite decoding, including all split files. No replay, no ROS node. (+24 more)

### Community 21 - "Community 21"

Cohesion: 0.07
Nodes (21): ACCENT, bullet(), caption(), children, doc, {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType,
  ShadingType, ImageRun, LevelFormat, Footer, PageNumber, BorderStyle, TableOfContents,
}, FAIL, FIG (+13 more)

### Community 22 - "Community 22"

Cohesion: 0.11
Nodes (26): dm(), flatten(), Nmea, nmea_ok(), open_reader(), qa(), Motion segments from filtered odometry speed; hysteresis + merge short stops., segment_passes() (+18 more)

### Community 23 - "Community 23"

Cohesion: 0.13
Nodes (24): _blocked(), claim(), clients(), collision_survey(), collision_z(), depth_points(), destroy_all(), drone_state() (+16 more)

### Community 24 - "Community 24"

Cohesion: 0.22
Nodes (22): build_forest(), ensure_materials(), log(), main(), mesh_actor(), Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.  Creates, require(), spawn() (+14 more)

### Community 25 - "Community 25"

Cohesion: 0.11
Nodes (10): count(), Handler, Listener, main(), Poll robot recording status over SSH (read-only: tmux ls, du)., rec_status_loop(), snapshot(), elapsed_seconds() (+2 more)

### Community 26 - "Community 26"

Cohesion: 0.16
Nodes (15): camera_world_to_pixel(), ground_distance_ahead(), Bird's-eye view (BEV) of the ground from the robot's front camera, for the paper, Homography (E, N, 1) -> (u, v, w) for ground points on the horizontal plane z =, Horizontal distance (m) from the camera to a ground point, and whether it projec, test_homography_north_up_east_right(), px(), quat_from_ypr() (+7 more)

### Community 27 - "Community 27"

Cohesion: 0.16
Nodes (13): blob(), main(), make_spec(), place_blobs(), Regular polygon [[n, e], ...] approximating a circle of radius r centred at (n,, Random non-overlapping centres inside box (n0, n1, e0, e1), each blob fully insi, _Grid, surface_map: strip rectangles keep the bounding-box rule; field blobs use point- (+5 more)

### Community 28 - "Community 28"

Cohesion: 0.22
Nodes (9): main(), Mp4, parse(), quat_euler(), (offset, size) of every sample; assumes one sample per chunk (true for DJI files, Generic protobuf walk → {dotted field path: first value}; nested messages are re, s64(), varint() (+1 more)

### Community 29 - "Community 29"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 30 - "Community 30"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 31 - "Community 31"

Cohesion: 0.25
Nodes (8): Check that the frozen risk model uses training events and combines segment risks, test_fit_uses_labeled_segments_only_and_keeps_empty_cells_finite(), test_route_risk_is_probability_of_at_least_one_stall(), cell(), cmd_fit(), fit_model(), Index: smooth/rough × governor-speed/slow; NaN cost maps use baseline., route_probability()

### Community 32 - "Community 32"

Cohesion: 0.42
Nodes (8): drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot(), wait_for_port(), _write_ppm()

### Community 33 - "Community 33"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 34 - "Community 34"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 35 - "Community 35"

Cohesion: 0.52
Nodes (6): finish(), get_progress(), ground_trace_z(), log(), on_tick(), check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U

### Community 36 - "Community 36"

Cohesion: 0.33
Nodes (6): choose_heading(), Map a desired heading offset to an AirSim steering command in [-1, 1].      Empi, Return [(center_angle_deg, clearance_m), ...] left-to-right across the FOV., Pick a steering angle (deg) and a 0..1 speed scale from one LiDAR scan.      Pre, sector_clearances(), steering_from_angle()

### Community 37 - "Community 37"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 38 - "Community 38"

Cohesion: 0.6
Nodes (5): finish(), get_progress(), log(), on_tick(), reposition_viewport_over_spawn.py  Fix for tonight's "starts from below" symptom

### Community 39 - "Community 39"

Cohesion: 0.47
Nodes (5): main(), Rank correlation with average ranks for ties., Closed-form ridge on standardised features; the intercept is not penalised., ridge_fit(), spearman()

### Community 40 - "Community 40"

Cohesion: 0.47
Nodes (5): check_forest_pack(), main(), Check if Chestnuts_Pack directory exists and locate any .umap levels., Check common download locations for potential forest archive files., scan_downloads_for_pack()

### Community 41 - "Community 41"

Cohesion: 0.6
Nodes (4): clean_segments(), main(), motion_quality(), Fraction of pose intervals inside the label window's criteria.

### Community 42 - "Community 42"

Cohesion: 0.6
Nodes (4): ground_depth(), main(), Median depth (m) in the centre of the nadir view, or None if no ground., wait_port()

### Community 43 - "Community 43"

Cohesion: 0.6
Nodes (4): ground_ahead(), main(), port_open(), Median depth (m) in the lower middle of the Husky's front camera, or None.

### Community 44 - "Community 44"

Cohesion: 0.4
Nodes (4): build_parser(), parse_coord(), Parses 'row,col' string into a tuple of ints., Builds the CLI argument parser for WP5 evaluation.

### Community 45 - "Community 45"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 46 - "Community 46"

Cohesion: 0.67
Nodes (3): main(), Read a file, optionally only its head/tail, so huge logs stay affordable., read_slice()

### Community 47 - "Community 47"

Cohesion: 0.67
Nodes (3): forward_clearance(), main(), Split LiDAR points (already filtered to points ahead) into left/right     halves

### Community 48 - "Community 48"

Cohesion: 0.83
Nodes (3): clear_vehicle(), main(), roll_pitch_yaw_deg()

### Community 49 - "Community 49"

Cohesion: 0.83
Nodes (3): grid_points(), inside(), main()

### Community 50 - "Community 50"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 51 - "Community 51"

Cohesion: 1.0
Nodes (2): main(), rpy()

### Community 52 - "Community 52"

Cohesion: 0.67
Nodes (1): Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, ga

### Community 53 - "Community 53"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 54 - "Community 54"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 55 - "Community 55"

Cohesion: 1.0
Nodes (2): main(), state()

### Community 56 - "Community 56"

Cohesion: 0.67
Nodes (0):

### Community 57 - "Community 57"

Cohesion: 0.67
Nodes (0):

### Community 58 - "Community 58"

Cohesion: 1.0
Nodes (1): Test and create procedural forest materials in Unreal Engine.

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
Nodes (1): Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:

### Community 63 - "Community 63"

Cohesion: 1.0
Nodes (0):

### Community 64 - "Community 64"

Cohesion: 1.0
Nodes (1): Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t

### Community 65 - "Community 65"

Cohesion: 1.0
Nodes (0):

### Community 66 - "Community 66"

Cohesion: 1.0
Nodes (0):

### Community 67 - "Community 67"

Cohesion: 1.0
Nodes (0):

### Community 68 - "Community 68"

Cohesion: 1.0
Nodes (0):

### Community 69 - "Community 69"

Cohesion: 1.0
Nodes (0):

### Community 70 - "Community 70"

Cohesion: 1.0
Nodes (0):

### Community 71 - "Community 71"

Cohesion: 1.0
Nodes (0):

### Community 72 - "Community 72"

Cohesion: 1.0
Nodes (0):

### Community 73 - "Community 73"

Cohesion: 1.0
Nodes (0):

### Community 74 - "Community 74"

Cohesion: 1.0
Nodes (0):

### Community 75 - "Community 75"

Cohesion: 1.0
Nodes (0):

### Community 76 - "Community 76"

Cohesion: 1.0
Nodes (1): Return one canonical absolute ROS namespace.

### Community 77 - "Community 77"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 78 - "Community 78"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 79 - "Community 79"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

### Community 80 - "Community 80"

Cohesion: 1.0
Nodes (0):

### Community 81 - "Community 81"

Cohesion: 1.0
Nodes (0):

## Knowledge Gaps
- **490 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+485 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 58`** (2 nodes): `test_mat.py`, `Test and create procedural forest materials in Unreal Engine.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 59`** (2 nodes): `make_area_holdout_dataset.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 60`** (2 nodes): `main()`, `drive_coach.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 61`** (2 nodes): `main()`, `drone_follow.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 62`** (2 nodes): `Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:`, `bag_tf_dump.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 63`** (2 nodes): `trace_ground_z()`, `create_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 64`** (2 nodes): `Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t`, `add_player_start_at.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 65`** (1 nodes): `run_fixture.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 66`** (1 nodes): `check_states.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 67`** (1 nodes): `extract_session_light.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 68`** (1 nodes): `extract_color_frames.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 69`** (1 nodes): `extract_points_npz.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 70`** (1 nodes): `inspect_map.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 71`** (1 nodes): `inspect_hits.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 72`** (1 nodes): `add_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 73`** (1 nodes): `check_both_maps.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 74`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 75`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 76`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 77`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 78`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 79`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 80`** (1 nodes): `setup.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 81`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
