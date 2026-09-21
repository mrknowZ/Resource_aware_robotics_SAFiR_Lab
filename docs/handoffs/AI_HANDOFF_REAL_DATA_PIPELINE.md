# AI Handoff: Real-Data Pipeline Work Items

Self-contained briefing for another AI session. Copy this whole file as the prompt, or point the AI at this path.

---

## PROJECT CONTEXT

Repo: `/home/holetown/resource_aware_exploration`. SAFiR Lab research project reproducing Fortin et al., **"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation"** (arXiv:2409.18253, ICRA 2025) inside the HERCULES simulator (Unreal Engine 5.2.1 + Cosys-AirSim, source at `/home/holetown/hercules_ws/HERCULES`), extended with a DINOv2/DINOv3 frozen-feature comparison against the paper's ResNet18 baseline. Read `../plans/RESEARCH_SCOPE.md`, `../plans/PROJECT_PLAN.md`, and `AGENTS.md` before making any change — this project has a strict evidence-based culture (no overclaiming, no fixture results presented as research results, documented decisions in `../status/DECISIONS.md`).

Full literature notes: `literature/README.md`, `literature/fortin2025_uav_terrain_awareness.md`, `literature/jeon2024_follow_the_footprints.md`, `literature/dinov2_dinov3.md`.

**Robots:** `Husky1` (Clearpath Husky UGV, CPHusky) and `Drone1` (custom quadrotor, SimpleFlight), simulated concurrently in HERCULES on `/Game/CityMapCalibrated` — a Cesium-georeferenced real-world map of Université de Sherbrooke's 3IT campus (Google Photorealistic 3D Tiles). ROS 2 Humble bridge: `ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py`.

## CURRENT STATE (verified, not assumed)

Every piece of the ML pipeline is implemented and tested, but **only ever run against synthetic fixture data**:

- `ml/aerial_features/pipeline.py` — patch alignment + Mz/Momega label computation (Welch PSD vibration + roll/pitch bumpiness). Implemented, fixture-tested, never run on real data.
- `ml/aerial_features/hercules_import.py` — converts a raw HERCULES capture into `pipeline.py`'s manifest format. Implemented, fixture-tested. Its own docstring states: **"No real HERCULES capture has been recorded yet."**
- `ml/traversability/baseline.py` — ResNet18 regression baseline, `train`/`evaluate` CLI, hard `--allow-fixture` gate. Fixture-tested only.
- `ml/dinov2/features.py` + `ml/dinov2/regressor.py` — frozen DINOv2 ViT-S/14 + matching regression head, same CLI pattern as the baseline. Fixture-tested only.
- `ml/dinov3/` — **only a README** saying "planned." The actual working DINOv3 code exists solely as `scripts/dinov3_demo/extract_features.py`, a standalone presentation demo (spatial tokens, PCA, k-means) — NOT the `train`/`evaluate` regressor pattern the other two modules use.
- `ros2_ws/src/resource_aware_bringup/scripts/hercules_ros_bridge.py` publishes NO raw IMU data anywhere (confirmed: no `Imu`/`twist`/`angular_velocity` references in the file). Cosys-AirSim's own Python client exposes `getImuData(vehicle_name=...)` directly (`~/hercules_ws/HERCULES/PythonClient/hercules_cosysairsim/client.py:1247`), and Husky1's IMU sensor is already enabled in `simulation/hercules/uav_husky/config/pilot_leader_follower.json`.

**The real bottleneck: no real HERCULES capture has ever been recorded.** Everything downstream is code-ready, waiting on data.

## THE WORK ITEMS

Do these independently unless a dependency is listed. Only WI-3 needs a human physically driving the robot — do not attempt to automate that one.

### WI-1 — IMU-source design (already resolved, just honor it)
Any new recorder must call AirSim's `getImuData()` directly for real accelerometer/gyro data. Do **not** derive IMU by differencing ROS odometry — the ROS bridge doesn't publish odometry angular/linear-acceleration fields either, and even if it did, differenced odometry is a worse approximation of real sensor noise than the actual IMU sensor already enabled in the sim.

### WI-2 — Build the capture recorder
Goal: a new script that, while a human drives Husky (and Drone1 follows), writes capture data to disk in exactly the layout `ml/aerial_features/hercules_import.py` expects: `<capture>/<vehicle>/imu.txt`, `pose_world_frame.txt`, plus nadir RGB frames for Drone1. Read `hercules_import.py`'s docstring and `~/hercules_ws/HERCULES/PythonClient/hero/DATA_COLLECTOR_README.txt` for the exact expected column/file format before writing anything.
Suggested location: a standalone script using the AirSim Python client directly (matching the pattern of other direct-API scripts already in `simulation/hercules/`), pulling Husky1 pose+IMU and Drone1 pose+nadir images at a fixed rate for a bounded duration — simpler than round-tripping through ROS. Alternatively a new ROS 2 node in `ros2_ws/src/resource_aware_bringup/scripts/` if that fits the package's conventions better; look at `hercules_ros_bridge.py`'s structure first and pick whichever is more consistent.
Verify: run it ~10 seconds against the (currently idle) sim, confirm `imu.txt`/`pose_world_frame.txt` exist with correct format and sane row counts, then run `python -m ml.aerial_features.hercules_import <that dir> /tmp/import_smoke_test ...` and confirm it parses without a schema error (patches getting rejected for being stationary is fine and expected for this smoke test).

### WI-3 — Record one real bounded capture (HUMAN REQUIRED — do not automate)
One real 60–90 second Husky-drives / Drone1-follows run on `/Game/CityMapCalibrated`, recorded by WI-2. Save under `experiments/<date>_hercules_bounded_capture_pilot/`, matching this project's existing `experiments/<date>_<description>/` naming convention. **Stop and ask a human to do this step — do not drive the robot yourself.**
Verify: non-degenerate, varied `imu.txt` values (apply the same "is this a single repeated constant" check that caught a real self-collision bug in this project's LiDAR sensor two nights ago — never assume non-zero means non-degenerate) and a plausible frame count for the capture duration.

### WI-4 — Run the real import + label pipeline
`python -m ml.aerial_features.hercules_import` then `python -m ml.aerial_features.pipeline` on WI-3's capture. Before trusting the output: verify the accelerometer `gravity_sign` convention (a stationary segment's mean |az| should be ≈ 9.81 m/s²) and flag the flat z=0-plane homography approximation's likely error on this map's actual relief — don't silently accept either.
Verify: `run_manifest.json` shows plausible, non-degenerate homographies; visually spot-check a couple of aligned patches against the recorded frames.

### WI-5 — Run the real WP3/WP4 comparison
`ml/traversability/baseline.py` and `ml/dinov2/regressor.py` (and, once WI-6 exists, `ml/dinov3/regressor.py`) in `train`/`evaluate` mode against WI-4's real dataset, **without** `--allow-fixture`.
Verify: both complete and emit a real metrics report (MAE/RMSE), not a fixture placeholder.

### WI-6 — Build the `ml/dinov3/` production module (no dependency on real data — do this anytime, in parallel with the above)
Mirror `ml/dinov2/`'s exact structure file-for-file: `ml/dinov3/features.py`, `ml/dinov3/regressor.py`, `ml/dinov3/tests/{stub_backbone.py, test_features.py, test_regressor.py}`, same `train`/`evaluate` CLI pattern, same `--allow-fixture` gate. Reuse the patch/register-token extraction logic from `scripts/dinov3_demo/extract_features.py` (correctly reads `model.config.num_register_tokens` rather than hardcoding it — keep that). Leave that demo script's PCA/k-means/figure-generation code out of the production module; that's presentation tooling, not training infrastructure.
Verify: `pytest ml/dinov3/tests/` passes the same way `ml/dinov2/tests/` does; `train`/`evaluate --allow-fixture` run end-to-end.

### WI-7 — Fix a real overclaim in `literature/README.md`
It currently calls DINOv2/DINOv3 extraction "already implemented" without the fixture-only caveat. Fix that line now; once WI-6 lands, add a line noting DINOv3 now structurally mirrors DINOv2 but is still fixture-only until WI-5's DINOv3 leg actually runs on real data.

### WI-8 — Document the footprint-diffusion dependency (docs only)
In `literature/README.md`, make explicit that the Jeon et al.-style footprint-diffusion idea (propagating labels to aerial patches Husky hasn't driven under — see `literature/jeon2024_follow_the_footprints.md`) needs WI-4's real dataset schema to exist before it can be designed concretely. Do not implement the diffusion mechanism itself yet — this item is documentation only.

## DEPENDENCY ORDER

```
WI-1 → WI-2 → WI-3 (HUMAN) → WI-4 → WI-5
                                       ↑
WI-6 (independent) ────────────────────┘
WI-7, WI-8 — independent, anytime
```

## RULES

- Never claim a fixture-tested result is a real research result.
- Never automate physical/simulation robot motion (WI-3) — that's explicitly a human-only step per this project's safety rules (`AGENTS.md`).
- Don't touch `ml/traversability/`, `ml/aerial_features/pipeline.py`'s core label math, or anything Gazebo/Nav2-related (frozen per D-012 in `../status/DECISIONS.md`) unless a work item explicitly says to.
- Read the actual current file before editing it — this project's state has moved fast across several sessions; don't assume a file matches what's described here without checking first.
