# Graph Report - /home/holetown/resource_aware_exploration  (2026-09-11)

## Corpus Check
- 40 files · ~455,059 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 464 nodes · 938 edges · 26 communities detected
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 134 edges (avg confidence: 0.8)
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

## God Nodes (most connected - your core abstractions)
1. `FirstMotionWatchdog` - 28 edges
2. `Supervisor` - 18 edges
3. `StopPhaseHarness` - 18 edges
4. `GenerationError` - 17 edges
5. `build_gltf()` - 16 edges
6. `command_evidence()` - 16 edges
7. `make_monitor()` - 15 edges
8. `validate_j100_document()` - 14 edges
9. `main()` - 13 edges
10. `welch_psd()` - 13 edges

## Toxic Hotspots (high risk + high activity)
1. `FirstMotionWatchdog` - Risk Score: 94% (CLASS)

## Surprising Connections (you probably didn't know these)
- `validate_j100_document()` --calls--> `require()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py
- `validate_gltf_files()` --calls--> `main()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/generate_j100_gltf.py → /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/validate_j100_gltf.py
- `close()` --calls--> `main()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py → /home/holetown/resource_aware_exploration/experiments/20260831T182123Z_j100_warehouse_p1b_r01/one_goal_supervisor.py
- `main()` --calls--> `log()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_validate_j100.py → /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_import_j100.py
- `main()` --calls--> `log()`  [INFERRED]
  /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_create_validation_map.py → /home/holetown/resource_aware_exploration/simulation/hercules/jackal_j100/tools/unreal_import_j100.py

## Communities

### Community 0 - "Community 0"

Cohesion: 0.07
Nodes (52): _add3(), _apply(), _BufferBuilder, build_gltf(), _close_sequence(), _column_major(), _compose(), _cross() (+44 more)

### Community 1 - "Community 1"

Cohesion: 0.08
Nodes (24): Enum, capture_terminal_quiescence_evidence(), FirstMotionWatchdog, LifecycleNodeReadiness, LifecycleReadinessStatus, main(), normalize_namespace(), Return planar yaw from a geometry_msgs Quaternion. (+16 more)

### Community 2 - "Community 2"

Cohesion: 0.09
Nodes (37): evaluate_stop_commands(), evaluate_stop_odometry(), Evaluate command-stop evidence without changing watchdog state.      A normal ac, Evaluate fresh, dual-odometry stationary evidence deterministically., command_evidence(), observe_stop_command(), odometry_evidence(), Replay one post-terminal command sample through production logic. (+29 more)

### Community 3 - "Community 3"

Cohesion: 0.12
Nodes (27): format_blockers(), LifecycleReadinessMonitor, _mark_error(), Deterministically query the exact lifecycle nodes required for motion., Advance every service query without blocking the ROS executor., Use only monotonic wall time supplied by the caller., Return a JSON-safe aggregate with exact per-node blockers., clients_with_completed_active_responses() (+19 more)

### Community 4 - "Community 4"

Cohesion: 0.08
Nodes (39): Terrain-cost self-supervised labels (sim-agnostic).  Shared by the HERCULES UAV-, band_power(), compute_momega(), compute_mz(), _default_nperseg(), gaussian_smooth_1d(), _periodic_hann(), Self-supervised terrain-cost labels (Mz vibration, Momega bumpiness).  Pure, sim (+31 more)

### Community 5 - "Community 5"

Cohesion: 0.06
Nodes (20): HerculesCameraBridge, main(), generate_launch_description(), main(), Teleop, HerculesTwistToCarCmd, main(), generate_launch_description() (+12 more)

### Community 6 - "Community 6"

Cohesion: 0.08
Nodes (18): acceleration_metrics(), main(), odometry_stop_metrics(), stamp_seconds(), yaw_from_quaternion(), main(), HerculesROSBridge, main() (+10 more)

### Community 7 - "Community 7"

Cohesion: 0.19
Nodes (4): main(), spin_until(), Supervisor, yaw_from_quaternion()

### Community 8 - "Community 8"

Cohesion: 0.36
Nodes (14): asset_class_name(), blueprint_subobjects(), collect_report(), configure_materials(), configure_pawn_blueprint(), configure_wheel_blueprint(), import_skeletal_source(), load_or_duplicate() (+6 more)

### Community 9 - "Community 9"

Cohesion: 0.33
Nodes (7): corridor_is_safe(), costmap_footprint_corridor_is_clear(), main(), Selector, value_at(), world_to_cell(), yaw_from_quaternion()

### Community 10 - "Community 10"

Cohesion: 0.32
Nodes (9): finish(), get_progress(), log(), on_tick(), sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks, Set the first property/setter that exists (Cesium API name drift)., set_viewport(), shot() (+1 more)

### Community 11 - "Community 11"

Cohesion: 0.27
Nodes (4): angular_distance(), main(), Probe, yaw_of()

### Community 12 - "Community 12"

Cohesion: 0.42
Nodes (8): drive_distance_bounded(), log(), main(), Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver, HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl, snapshot(), wait_for_port(), _write_ppm()

### Community 13 - "Community 13"

Cohesion: 0.47
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), _on_tick_body(), build_sherbrooke_coexist_map.py — Step 4 (coexistence) map builder.  Builds on t

### Community 14 - "Community 14"

Cohesion: 0.56
Nodes (8): collect_report(), create_map(), main(), Create a minimal, local HERCULES-only stage for stationary J100 checks.  The map, require(), spawn(), spawn_cube(), tune_existing_map()

### Community 15 - "Community 15"

Cohesion: 0.57
Nodes (7): finish(), get_progress(), ground_trace_z(), log(), on_tick(), calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h, _tick()

### Community 16 - "Community 16"
_Unable to determine domain due to missing code entities._
Cohesion: 0.73
Nodes (5): create_map(), mesh_actor(), Create a lightweight HERCULES-only rough-terrain demonstration map.  This is a p, require(), spawn()

### Community 17 - "Community 17"
_Unable to determine domain due to missing code entities._
Cohesion: 0.5
Nodes (4): ClientMessageData, main(), XClientMessageEvent, XEvent

### Community 18 - "Community 18"

Cohesion: 0.67
Nodes (3): log(), probe_property(), Read-only Unreal API probe for the HERCULES Jackal integration.

### Community 19 - "Community 19"

Cohesion: 0.5
Nodes (1): Simulation-only Clearpath wrapper for the controlled J100 motion profile.  The i

### Community 20 - "Community 20"

Cohesion: 0.67
Nodes (0): 

### Community 21 - "Community 21"

Cohesion: 0.67
Nodes (0): 

### Community 22 - "Community 22"

Cohesion: 1.0
Nodes (1): Return one canonical absolute ROS namespace.

### Community 23 - "Community 23"

Cohesion: 1.0
Nodes (1): Require the canonical nine nodes and exclude the manager process.

### Community 24 - "Community 24"

Cohesion: 1.0
Nodes (1): Resolve a relative lifecycle node to its absolute GetState service.

### Community 25 - "Community 25"

Cohesion: 1.0
Nodes (1): Format exact lifecycle blockers for transition-only logging.

## Knowledge Gaps
- **53 isolated node(s):** `calibrate_citymap_spawn.py — Step 4 fix: correct CityMap's Cesium georeference h`, `HERCULES's own P-controller (calibration_camimu_UGV.py), with a hard     wall-cl`, `Pure-Python binary PPM (P6) writer -- herculesvenv has no cv2/Pillow.     Conver`, `sherbrooke_smoke_test.py  — Cesium for Unreal Step-3 smoke test (HERCULES/Blocks`, `Set the first property/setter that exists (Cesium API name drift).` (+48 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 22`** (1 nodes): `Return one canonical absolute ROS namespace.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 23`** (1 nodes): `Require the canonical nine nodes and exclude the manager process.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 24`** (1 nodes): `Resolve a relative lifecycle node to its absolute GetState service.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 25`** (1 nodes): `Format exact lifecycle blockers for transition-only logging.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.