# Graph Report - /home/holetown/resource_aware_exploration  (2026-09-30)

## Corpus Check
- 181 files · ~3,623,961 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1675 nodes · 3386 edges · 67 communities detected
- Extraction: 73% EXTRACTED · 27% INFERRED · 0% AMBIGUOUS · INFERRED: 912 edges (avg confidence: 0.79)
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

## God Nodes (most connected - your core abstractions)
1. `run()` - 38 edges
2. `save()` - 38 edges
3. `convert()` - 34 edges
4. `plan_astar()` - 28 edges
5. `load_dino_costmap()` - 28 edges
6. `sha256()` - 28 edges
7. `FirstMotionWatchdog` - 28 edges
8. `load()` - 26 edges
9. `build()` - 24 edges
10. `Parameters` - 23 edges

## Toxic Hotspots (high risk + high activity)
1. `FirstMotionWatchdog` - Risk Score: 72% (CLASS)

## Surprising Connections (you probably didn't know these)
- `Loads one trained checkpoint and predicts de-normalized labels for 64 px patches` --uses--> `Grid`  [INFERRED]
  /home/holetown/resource_aware_exploration/scripts/build_costmap.py → /home/holetown/resource_aware_exploration/ml/costmap/costmap.py
- `_safe_number()` --calls--> `evaluate()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/traversability/baseline.py
- `read_binary_stl()` --calls--> `sha256()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/data_readiness/audit.py
- `build_gltf()` --calls--> `sha256()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/ml/data_readiness/audit.py
- `validate_j100_document()` --calls--> `require()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.03
Nodes (111): sha256(), errors(), evaluate(), load_manifest(), main(), model(), normalization(), Patches (+103 more)

### Community 1 - "Community 1"

Cohesion: 0.03
Nodes (104): analyze(), main(), region_of(), main(), source_hashes(), main(), run(), finish() (+96 more)

### Community 2 - "Community 2"

Cohesion: 0.03
Nodes (60): estimate(), Parameters, ROS-independent, conservative 2.5D surface estimates from gravity-aligned XYZ., Quaternion xyzw -> rotation; normalize and reject invalid transforms., rotation(), transform(), HerculesCameraBridge, main() (+52 more)

### Community 3 - "Community 3"

Cohesion: 0.03
Nodes (72): _build_mlp_head(), costmap_to_world_coords(), load_dino_costmap(), Terrain cost maps from aerial patch predictions, and a Dijkstra planner over the, Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability, Loads spatial patch tokens or predictions and constructs a 2D terrain costmap., Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m, kmeans() (+64 more)

### Community 4 - "Community 4"

Cohesion: 0.03
Nodes (93): detect_fiducial(), drone_tilt_deg(), goto_lead(), grab(), laplacian_energy(), main(), measure(), project() (+85 more)

### Community 5 - "Community 5"

Cohesion: 0.05
Nodes (53): inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., timing(), Exception, Aborted, build_config(), _check_abort() (+45 more)

### Community 6 - "Community 6"

Cohesion: 0.06
Nodes (39): main(), quat(), Read-only adapter for this HERCULES fork's sensor-local LiDAR returns.  Only get, ReadOnlyLidar, vec(), FirstMotionWatchdog, LifecycleReadinessMonitor, main() (+31 more)

### Community 7 - "Community 7"

Cohesion: 0.04
Nodes (45): band_power(), enu(), load(), main(), style(), windows(), depth_clearance(), main() (+37 more)

### Community 8 - "Community 8"

Cohesion: 0.04
Nodes (67): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.  Implements 8-co, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+59 more)

### Community 9 - "Community 9"

Cohesion: 0.05
Nodes (56): load_frames(), main(), run(), surface_map(), truth_medians(), main(), place(), Put the Husky at a start pose and let it settle before the run begins.      simS (+48 more)

### Community 10 - "Community 10"

Cohesion: 0.05
Nodes (53): annotate(), ground_depth(), main(), Median depth (m) in the centre of the nadir view, or None if no ground., wait_port(), Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-, fig1(), fig2() (+45 more)

### Community 11 - "Community 11"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 12 - "Community 12"

Cohesion: 0.08
Nodes (43): capture_terminal_quiescence_evidence(), evaluate_stop_commands(), evaluate_stop_odometry(), Snapshot the exact upstream zero available at the terminal epoch., Advance one command stage's stop-convergence evidence.      The upstream control, Evaluate command-stop evidence without changing watchdog state.      A normal ac, Evaluate fresh, dual-odometry stationary evidence deterministically., update_stop_command_evidence() (+35 more)

### Community 13 - "Community 13"

Cohesion: 0.09
Nodes (28): main(), (height above the Husky, horizontal distance to the station point), metres., station_error(), main(), wrap_deg(), check_run(), main(), Planner (+20 more)

### Community 14 - "Community 14"

Cohesion: 0.09
Nodes (38): band_power(), compute_momega(), compute_mz(), _default_nperseg(), gaussian_smooth_1d(), _periodic_hann(), Self-supervised terrain-cost labels (Mz vibration, Momega bumpiness).  Pure, sim, Integrate a PSD density over [f_lo, f_hi] (trapezoid rule). (+30 more)

### Community 15 - "Community 15"

Cohesion: 0.12
Nodes (34): assess(), audit_bag(), digest(), finite(), live_probe(), load_config(), main(), Read-only SQLite decoding, including all split files. No replay, no ROS node. (+26 more)

### Community 16 - "Community 16"

Cohesion: 0.1
Nodes (28): dm(), flatten(), Nmea, nmea_ok(), open_reader(), qa(), Motion segments from filtered odometry speed; hysteresis + merge short stops., segment_passes() (+20 more)

### Community 17 - "Community 17"

Cohesion: 0.1
Nodes (30): grid_size(), load_backbone(), patch_tokens(), pooled_features(), preprocess(), Frozen DINOv2 (ViT-S/14) feature extraction. No fine-tuning; loads from a local, DINOv3 tiles the input into non-overlapping 16x16 patches; reject sizes that, rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.     App (+22 more)

### Community 18 - "Community 18"

Cohesion: 0.12
Nodes (33): build_experiments_index(), build_results_index(), citation_texts(), cited_in(), count_files(), date_from_name(), environment(), first_git_date() (+25 more)

### Community 19 - "Community 19"

Cohesion: 0.13
Nodes (24): _blocked(), claim(), clients(), collision_survey(), collision_z(), depth_points(), destroy_all(), drone_state() (+16 more)

### Community 20 - "Community 20"

Cohesion: 0.22
Nodes (22): build_forest(), ensure_materials(), log(), main(), mesh_actor(), Procedural Forest & Off-Road Terrain Environment Builder for HERCULES.  Creates, require(), spawn() (+14 more)

### Community 21 - "Community 21"

Cohesion: 0.14
Nodes (14): main(), yaw_of(), PathFollower, Pure-pursuit path following for drive_straight_capture.py --waypoints (simulatio, Closest point on segments seg..seg+search; returns (segment index, arc length, c, Point on the path at arc length s (clamped)., Heading (rad, NED) from the start toward the lookahead point: what to face befor, Returns (desired heading rad, cross-track m, arc length m, done). (+6 more)

### Community 22 - "Community 22"

Cohesion: 0.11
Nodes (14): BaseHTTPRequestHandler, band_power(), Handler, poller(), Husky-local -> Drone-local translation (NED m) from settings.json.      simGetVe, log1p band power of vertical acceleration -- the Mz proxy.      Mirrors the labe, _spawn_off(), H (+6 more)

### Community 23 - "Community 23"

Cohesion: 0.18
Nodes (15): collect(), main(), patch_id -> {'run','target','constant', model: pred, 'colour ridge': pred}., spearman(), main(), rmse(), boot_diff(), boot_pairs() (+7 more)

### Community 24 - "Community 24"

Cohesion: 0.16
Nodes (11): Blends overlapping 2D terrain cost patches using weighted averaging into a globa, stitch_costmap_patches(), Stress tests for multi-patch stitching across complex geometries., Disjoint patches separated by a spatial gap: unobserved cells must be inf., Adjacent abutting patches without overlap must stitch cleanly without index erro, Patches located in negative world coordinates must be handled seamlessly., Verify exact arithmetic mean in regions covered by 1, 2, and 3 overlapping patch, Stitching must reject empty lists, length mismatches, and non-finite patches. (+3 more)

### Community 25 - "Community 25"

Cohesion: 0.21
Nodes (15): crash_report(), fmt_uptime(), main(), port_open(), port_owners(), print_report(), query_sim(), {port: 'name pid N'} from `ss -ltnp` (only this user's processes are visible). (+7 more)

### Community 26 - "Community 26"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 27 - "Community 27"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 28 - "Community 28"

Cohesion: 0.42
Nodes (8): drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot(), wait_for_port(), _write_ppm()

### Community 29 - "Community 29"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 30 - "Community 30"

Cohesion: 0.56
Nodes (8): collect_report(), create_map(), main(), Create a minimal, local HERCULES-only stage for stationary J100 checks.  The map, require(), spawn(), spawn_cube(), tune_existing_map()

### Community 31 - "Community 31"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 32 - "Community 32"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 33 - "Community 33"

Cohesion: 0.47
Nodes (5): check_forest_pack(), main(), Check if Chestnuts_Pack directory exists and locate any .umap levels., Check common download locations for potential forest archive files., scan_downloads_for_pack()

### Community 34 - "Community 34"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 35 - "Community 35"

Cohesion: 0.67
Nodes (3): main(), Read a file, optionally only its head/tail, so huge logs stay affordable., read_slice()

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
Nodes (0):

### Community 50 - "Community 50"

Cohesion: 1.0
Nodes (0):

### Community 51 - "Community 51"

Cohesion: 1.0
Nodes (1): Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:

### Community 52 - "Community 52"

Cohesion: 1.0
Nodes (0):

### Community 53 - "Community 53"

Cohesion: 1.0
Nodes (1): Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t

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
Nodes (1): Return one canonical absolute ROS namespace.

### Community 62 - "Community 62"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 63 - "Community 63"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 64 - "Community 64"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

### Community 65 - "Community 65"

Cohesion: 1.0
Nodes (0):

### Community 66 - "Community 66"

Cohesion: 1.0
Nodes (0):

## Knowledge Gaps
- **323 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+318 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 45`** (2 nodes): `test_mat.py`, `Test and create procedural forest materials in Unreal Engine.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (2 nodes): `make_area_holdout_dataset.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 47`** (2 nodes): `main()`, `capture_recorder.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 48`** (2 nodes): `main()`, `dedupe_imu.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 49`** (2 nodes): `main()`, `drive_coach.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 50`** (2 nodes): `main()`, `drone_follow.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 51`** (2 nodes): `Read-only dump of every distinct TF edge (tf and tf_static) in a rosbag2. Usage:`, `bag_tf_dump.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 52`** (2 nodes): `trace_ground_z()`, `create_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 53`** (2 nodes): `Unreal Editor Python: put ONE PlayerStart into a map at a given place and save t`, `add_player_start_at.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 54`** (1 nodes): `run_fixture.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 55`** (1 nodes): `check_states.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 56`** (1 nodes): `inspect_map.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 57`** (1 nodes): `inspect_hits.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 58`** (1 nodes): `add_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 59`** (1 nodes): `check_both_maps.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 60`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 61`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 62`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 63`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 64`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 65`** (1 nodes): `setup.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 66`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
