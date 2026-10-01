# Graph Report - /home/holetown/resource_aware_exploration  (2026-10-01)

## Corpus Check
- 186 files · ~3,628,542 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1705 nodes · 3464 edges · 65 communities detected
- Extraction: 73% EXTRACTED · 27% INFERRED · 0% AMBIGUOUS · INFERRED: 952 edges (avg confidence: 0.79)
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

## God Nodes (most connected - your core abstractions)
1. `run()` - 39 edges
2. `save()` - 38 edges
3. `convert()` - 34 edges
4. `plan_astar()` - 28 edges
5. `load_dino_costmap()` - 28 edges
6. `sha256()` - 28 edges
7. `FirstMotionWatchdog` - 28 edges
8. `load()` - 26 edges
9. `write()` - 25 edges
10. `build()` - 24 edges

## Toxic Hotspots (high risk + high activity)
1. `FirstMotionWatchdog` - Risk Score: 70% (CLASS)

## Surprising Connections (you probably didn't know these)
- `_safe_number()` --calls--> `evaluate()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/traversability/baseline.py
- `read_binary_stl()` --calls--> `sha256()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/data_readiness/audit.py
- `build_gltf()` --calls--> `sha256()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/data_readiness/audit.py
- `validate_j100_document()` --calls--> `require()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py
- `main()` --calls--> `validate_gltf_files()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py → /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.03
Nodes (112): load(), sha256(), errors(), evaluate(), load_manifest(), main(), model(), normalization() (+104 more)

### Community 1 - "Community 1"

Cohesion: 0.03
Nodes (103): analyze(), main(), region_of(), main(), source_hashes(), main(), run(), _m() (+95 more)

### Community 2 - "Community 2"

Cohesion: 0.03
Nodes (72): _build_mlp_head(), costmap_to_world_coords(), load_dino_costmap(), Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the, Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability, Loads spatial patch tokens or predictions and constructs a 2D terrain costmap., Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m, kmeans() (+64 more)

### Community 3 - "Community 3"

Cohesion: 0.05
Nodes (54): Enum, main(), quat(), Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.  Only get, ReadOnlyLidar, vec(), capture_terminal_quiescence_evidence(), FirstMotionWatchdog (+46 more)

### Community 4 - "Community 4"

Cohesion: 0.04
Nodes (89): detect_fiducial(), drone_tilt_deg(), goto_lead(), grab(), laplacian_energy(), main(), measure(), project() (+81 more)

### Community 5 - "Community 5"

Cohesion: 0.05
Nodes (53): inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., timing(), Exception, Aborted, build_config(), _check_abort() (+45 more)

### Community 6 - "Community 6"

Cohesion: 0.04
Nodes (52): BaseHTTPRequestHandler, main(), drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot() (+44 more)

### Community 7 - "Community 7"

Cohesion: 0.04
Nodes (38): HerculesCameraBridge, main(), generate_launch_description(), HerculesROSBridge, main(), quat_to_rot_matrix(), main(), Teleop (+30 more)

### Community 8 - "Community 8"

Cohesion: 0.05
Nodes (62): load_frames(), main(), Predictor, Loads one trained checkpoint and predicts de-normalized labels for 64 px patches, run(), surface_map(), truth_medians(), main() (+54 more)

### Community 9 - "Community 9"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 10 - "Community 10"

Cohesion: 0.05
Nodes (62): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.  Implements 8-co, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+54 more)

### Community 11 - "Community 11"

Cohesion: 0.08
Nodes (36): main(), (height above the Husky, horizontal distance to the station point), metres., station_error(), main(), wrap_deg(), check_run(), main(), Planner (+28 more)

### Community 12 - "Community 12"

Cohesion: 0.07
Nodes (48): make_fixture(), Generate geometry/signal test fixtures, never a research dataset., main(), Copy the dataset, reassigning splits so test_run is held out., Preserve subprocess evidence; a failed fold can never become a result., Require exact test membership, finite values and unchanged targets., run_checked(), spearman() (+40 more)

### Community 13 - "Community 13"

Cohesion: 0.05
Nodes (30): Blends overlapping 2D terrain cost patches using weighted averaging into a globa, stitch_costmap_patches(), count(), Handler, Listener, main(), Poll robot recording status over SSH (read-only: tmux ls, du)., rec_status_loop() (+22 more)

### Community 14 - "Community 14"

Cohesion: 0.08
Nodes (42): band_power(), enu(), main(), style(), windows(), annotate(), ground_depth(), main() (+34 more)

### Community 15 - "Community 15"

Cohesion: 0.07
Nodes (42): Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-, band_power(), compute_momega(), compute_mz(), _default_nperseg(), gaussian_smooth_1d(), _periodic_hann(), Self-supervised terrain-cost labels (Mz vibration, Momega bumpiness).  Pure, sim (+34 more)

### Community 16 - "Community 16"

Cohesion: 0.09
Nodes (38): evaluate_stop_commands(), evaluate_stop_odometry(), Evaluate command-stop evidence without changing watchdog state.      A normal ac, Evaluate fresh, dual-odometry stationary evidence deterministically., command_evidence(), observe_stop_command(), odometry_evidence(), Replay one post-terminal command sample through production logic. (+30 more)

### Community 17 - "Community 17"

Cohesion: 0.12
Nodes (34): assess(), audit_bag(), digest(), finite(), live_probe(), load_config(), main(), Read-only SQLite decoding, including all split files. No replay, no ROS node. (+26 more)

### Community 18 - "Community 18"

Cohesion: 0.11
Nodes (28): dm(), flatten(), Nmea, nmea_ok(), open_reader(), qa(), Motion segments from filtered odometry speed; hysteresis + merge short stops., segment_passes() (+20 more)

### Community 19 - "Community 19"

Cohesion: 0.12
Nodes (33): build_experiments_index(), build_results_index(), citation_texts(), cited_in(), count_files(), date_from_name(), environment(), first_git_date() (+25 more)

### Community 20 - "Community 20"

Cohesion: 0.13
Nodes (24): _blocked(), claim(), clients(), collision_survey(), collision_z(), depth_points(), destroy_all(), drone_state() (+16 more)

### Community 21 - "Community 21"

Cohesion: 0.22
Nodes (22): build_forest(), ensure_materials(), log(), main(), mesh_actor(), Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.  Creates, require(), spawn() (+14 more)

### Community 22 - "Community 22"

Cohesion: 0.13
Nodes (19): main(), build_front_images(), camera_world_to_pixel(), ground_distance_ahead(), quat_wxyz_to_matrix(), Bird's-eye view (BEV) of the ground from the robot's front camera, for the paper, Rotation matrix (body -> world) of a unit quaternion., Homography (E, N, 1) -> (u, v, w) for ground points on the horizontal plane z = (+11 more)

### Community 23 - "Community 23"

Cohesion: 0.18
Nodes (15): collect(), main(), patch_id -> {'run','target','constant', model: pred, 'colour ridge': pred}., spearman(), main(), rmse(), boot_diff(), boot_pairs() (+7 more)

### Community 24 - "Community 24"

Cohesion: 0.21
Nodes (15): crash_report(), fmt_uptime(), main(), port_open(), port_owners(), print_report(), query_sim(), {port: 'name pid N'} from `ss -ltnp` (only this user's processes are visible). (+7 more)

### Community 25 - "Community 25"

Cohesion: 0.26
Nodes (11): finish(), get_progress(), ground_trace_z(), log(), on_tick(), check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U, finish(), get_progress() (+3 more)

### Community 26 - "Community 26"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 27 - "Community 27"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 28 - "Community 28"

Cohesion: 0.24
Nodes (9): depth_clearance(), main(), Forward clearance (m) from the Husky's depth camera, or None.      Complements t, choose_heading(), Map a desired heading offset to an AirSim steering command in [-1, 1].      Empi, Return [(center_angle_deg, clearance_m), ...] left-to-right across the FOV., Pick a steering angle (deg) and a 0..1 speed scale from one LiDAR scan.      Pre, sector_clearances() (+1 more)

### Community 29 - "Community 29"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 30 - "Community 30"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 31 - "Community 31"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 32 - "Community 32"

Cohesion: 0.47
Nodes (5): check_forest_pack(), main(), Check if Chestnuts_Pack directory exists and locate any .umap levels., Check common download locations for potential forest archive files., scan_downloads_for_pack()

### Community 33 - "Community 33"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 34 - "Community 34"

Cohesion: 0.67
Nodes (3): main(), Read a file, optionally only its head/tail, so huge logs stay affordable., read_slice()

### Community 35 - "Community 35"

Cohesion: 0.67
Nodes (3): forward_clearance(), main(), Split LiDAR points (already filtered to points ahead) into left/right     halves

### Community 36 - "Community 36"

Cohesion: 0.83
Nodes (3): clear_vehicle(), main(), roll_pitch_yaw_deg()

### Community 37 - "Community 37"

Cohesion: 0.83
Nodes (3): grid_points(), inside(), main()

### Community 38 - "Community 38"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 39 - "Community 39"

Cohesion: 1.0
Nodes (2): main(), rpy()

### Community 40 - "Community 40"

Cohesion: 0.67
Nodes (1): Read-only signal audit of a Jackal rosbag2 (sqlite3): per-topic header rates, ga

### Community 41 - "Community 41"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 42 - "Community 42"

Cohesion: 0.67
Nodes (0):

### Community 43 - "Community 43"

Cohesion: 0.67
Nodes (0):

### Community 44 - "Community 44"

Cohesion: 1.0
Nodes (1): Test and create procedural forest materials in Unreal Engine.

### Community 45 - "Community 45"

Cohesion: 1.0
Nodes (0):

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
Nodes (1): Return one canonical absolute ROS namespace.

### Community 60 - "Community 60"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 61 - "Community 61"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 62 - "Community 62"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

### Community 63 - "Community 63"

Cohesion: 1.0
Nodes (0):

### Community 64 - "Community 64"

Cohesion: 1.0
Nodes (0):

## Knowledge Gaps
- **331 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+326 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 44`** (2 nodes): `test_mat.py`, `Test and create procedural forest materials in Unreal Engine.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 45`** (2 nodes): `make_area_holdout_dataset.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (2 nodes): `main()`, `dedupe_imu.py`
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
- **Thin community `Community 54`** (1 nodes): `inspect_map.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 55`** (1 nodes): `inspect_hits.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 56`** (1 nodes): `add_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 57`** (1 nodes): `check_both_maps.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 58`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 59`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 60`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 61`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 62`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 63`** (1 nodes): `setup.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 64`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
