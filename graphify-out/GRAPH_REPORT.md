# Graph Report - /home/holetown/resource_aware_exploration  (2026-09-21)

## Corpus Check
- 109 files · ~945,793 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1112 nodes · 2208 edges · 52 communities detected
- Extraction: 77% EXTRACTED · 23% INFERRED · 0% AMBIGUOUS · INFERRED: 516 edges (avg confidence: 0.8)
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

## God Nodes (most connected - your core abstractions)
1. `save()` - 30 edges
2. `plan_astar()` - 28 edges
3. `FirstMotionWatchdog` - 28 edges
4. `load_dino_costmap()` - 27 edges
5. `convert()` - 26 edges
6. `build()` - 23 edges
7. `SpawnGuard` - 22 edges
8. `sha256()` - 19 edges
9. `StopPhaseHarness` - 18 edges
10. `GenerationError` - 17 edges

## Toxic Hotspots (high risk + high activity)
1. `FirstMotionWatchdog` - Risk Score: 87% (CLASS)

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

Cohesion: 0.04
Nodes (68): Enum, capture_terminal_quiescence_evidence(), evaluate_stop_commands(), evaluate_stop_odometry(), FirstMotionWatchdog, format_blockers(), LifecycleNodeReadiness, LifecycleReadinessStatus (+60 more)

### Community 1 - "Community 1"

Cohesion: 0.05
Nodes (71): sha256(), errors(), evaluate(), load_manifest(), main(), model(), normalization(), Patches (+63 more)

### Community 2 - "Community 2"

Cohesion: 0.05
Nodes (53): inspect_bag(), main(), Read-only SQLite rosbag inventory; never creates a ROS node or replays data., timing(), Exception, Aborted, build_config(), _check_abort() (+45 more)

### Community 3 - "Community 3"

Cohesion: 0.04
Nodes (61): main(), source_hashes(), Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-, main(), Copy the dataset, reassigning splits so test_run is held out., spearman(), write_fold(), tick() (+53 more)

### Community 4 - "Community 4"

Cohesion: 0.03
Nodes (60): _build_mlp_head(), costmap_to_world_coords(), load_dino_costmap(), WP5 Costmap Ingestion, Projection, Stitching, and Integrity Validation.  Parses, Constructs the standard MLP regression head used in DINOv2/DINOv3 traversability, Loads spatial patch tokens or predictions and constructs a 2D terrain costmap., Converts discrete grid cell (r, c) to continuous ENU world coordinates (x_m, y_m, Blends overlapping 2D terrain cost patches using weighted averaging into a globa (+52 more)

### Community 5 - "Community 5"

Cohesion: 0.04
Nodes (75): detect_fiducial(), drone_tilt_deg(), goto_lead(), grab(), laplacian_energy(), main(), measure(), project() (+67 more)

### Community 6 - "Community 6"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 7 - "Community 7"

Cohesion: 0.05
Nodes (62): euclidean_distance(), _is_obstacle_cell(), manhattan_distance(), octile_distance(), plan_astar(), WP5 A* Path Planner for Uniform vs. DINO-Aware Terrain Routing.  Implements 8-co, Calculates admissible Octile metric distance for an 8-connected grid., Calculates admissible Manhattan metric distance for a 4-connected grid. (+54 more)

### Community 8 - "Community 8"

Cohesion: 0.05
Nodes (15): HerculesCameraBridge, main(), generate_launch_description(), HerculesROSBridge, main(), quat_to_rot_matrix(), main(), Teleop (+7 more)

### Community 9 - "Community 9"

Cohesion: 0.07
Nodes (35): depth_clearance(), main(), Forward clearance (m) from the Husky's depth camera, or None.      Complements t, annotate(), kmeans(), main(), make_grid(), pca_rgb() (+27 more)

### Community 10 - "Community 10"

Cohesion: 0.09
Nodes (38): band_power(), compute_momega(), compute_mz(), _default_nperseg(), gaussian_smooth_1d(), _periodic_hann(), Self-supervised terrain-cost labels (Mz vibration, Momega bumpiness).  Pure, sim, Integrate a PSD density over [f_lo, f_hi] (trapezoid rule). (+30 more)

### Community 11 - "Community 11"

Cohesion: 0.14
Nodes (26): LifecycleReadinessMonitor, _mark_error(), Deterministically query the exact lifecycle nodes required for motion., Advance every service query without blocking the ROS executor., Use only monotonic wall time supplied by the caller., Return a JSON-safe aggregate with exact per-node blockers., clients_with_completed_active_responses(), completed_response() (+18 more)

### Community 12 - "Community 12"

Cohesion: 0.12
Nodes (34): assess(), audit_bag(), digest(), finite(), live_probe(), load_config(), main(), Read-only SQLite decoding, including all split files. No replay, no ROS node. (+26 more)

### Community 13 - "Community 13"

Cohesion: 0.11
Nodes (25): grid_size(), load_backbone(), patch_tokens(), pooled_features(), preprocess(), Frozen DINOv2 (ViT-S/14) feature extraction. No fine-tuning; loads from a local, DINOv3 tiles the input into non-overlapping 16x16 patches; reject sizes that, rgb_uint8: (pixels,pixels,3) uint8 array, already resized by the caller.     App (+17 more)

### Community 14 - "Community 14"

Cohesion: 0.21
Nodes (17): get_pose_and_state(), log(), main(), wait_for_port(), create_map(), mesh_actor(), Create a lightweight HERCULES-only rough-terrain demonstration map.  This is a p, require() (+9 more)

### Community 15 - "Community 15"

Cohesion: 0.17
Nodes (13): decode_rgb(), main(), astar(), cluster(), font(), main(), pca_rgb(), test_astar_avoids_expensive_shortcut() (+5 more)

### Community 16 - "Community 16"

Cohesion: 0.36
Nodes (14): asset_class_name(), blueprint_subobjects(), collect_report(), configure_materials(), configure_pawn_blueprint(), configure_wheel_blueprint(), import_skeletal_source(), load_or_duplicate() (+6 more)

### Community 17 - "Community 17"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 18 - "Community 18"

Cohesion: 0.38
Nodes (10): apply_tuning(), get_progress(), ground_trace_z(), log(), measure(), on_tick(), tune_tileset_streaming.py — make Cesium put COLLISION under the spawn point befo, ECC_Visibility (TraceTypeQuery1) downward trace -- same method as     calibrate_ (+2 more)

### Community 19 - "Community 19"

Cohesion: 0.2
Nodes (7): BaseHTTPRequestHandler, band_power(), Handler, poller(), Husky-local -> Drone-local translation (NED m) from settings.json.      simGetVe, log1p band power of vertical acceleration -- the Mz proxy.      Mirrors the labe, _spawn_off()

### Community 20 - "Community 20"

Cohesion: 0.42
Nodes (8): drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot(), wait_for_port(), _write_ppm()

### Community 21 - "Community 21"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 22 - "Community 22"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 23 - "Community 23"

Cohesion: 0.52
Nodes (6): finish(), get_progress(), ground_trace_z(), log(), on_tick(), check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U

### Community 24 - "Community 24"

Cohesion: 0.67
Nodes (5): finish(), log(), Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn., tick(), trace()

### Community 25 - "Community 25"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 26 - "Community 26"

Cohesion: 0.67
Nodes (3): forward_clearance(), main(), Split LiDAR points (already filtered to points ahead) into left/right     halves

### Community 27 - "Community 27"

Cohesion: 0.83
Nodes (3): clear_vehicle(), main(), roll_pitch_yaw_deg()

### Community 28 - "Community 28"

Cohesion: 0.83
Nodes (3): read_active_settings(), tick(), trace_ground_z()

### Community 29 - "Community 29"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 30 - "Community 30"

Cohesion: 1.0
Nodes (2): main(), rpy()

### Community 31 - "Community 31"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 32 - "Community 32"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 33 - "Community 33"

Cohesion: 1.0
Nodes (2): tick(), trace()

### Community 34 - "Community 34"

Cohesion: 0.67
Nodes (0):

### Community 35 - "Community 35"

Cohesion: 0.67
Nodes (0):

### Community 36 - "Community 36"

Cohesion: 1.0
Nodes (0):

### Community 37 - "Community 37"

Cohesion: 1.0
Nodes (0):

### Community 38 - "Community 38"

Cohesion: 1.0
Nodes (0):

### Community 39 - "Community 39"

Cohesion: 1.0
Nodes (0):

### Community 40 - "Community 40"

Cohesion: 1.0
Nodes (0):

### Community 41 - "Community 41"

Cohesion: 1.0
Nodes (0):

### Community 42 - "Community 42"

Cohesion: 1.0
Nodes (0):

### Community 43 - "Community 43"

Cohesion: 1.0
Nodes (0):

### Community 44 - "Community 44"

Cohesion: 1.0
Nodes (0):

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

## Knowledge Gaps
- **238 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `Iteratively correct CityMap's Cesium georeference until ground ~= z=0 at spawn.`, `check_and_fix_tileset_collision.py  Diagnoses why Husky1's LiDAR (Cosys-AirSim U`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver` (+233 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 36`** (2 nodes): `main()`, `capture_recorder.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 37`** (2 nodes): `main()`, `dedupe_imu.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 38`** (2 nodes): `main()`, `drive_coach.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 39`** (2 nodes): `imu_logger.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 40`** (2 nodes): `main()`, `drone_follow.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 41`** (2 nodes): `trace_ground_z()`, `create_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 42`** (1 nodes): `run_fixture.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 43`** (1 nodes): `check_states.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 44`** (1 nodes): `inspect_map.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 45`** (1 nodes): `inspect_hits.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (1 nodes): `add_player_start.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 47`** (1 nodes): `check_both_maps.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 48`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 49`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 50`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 51`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
