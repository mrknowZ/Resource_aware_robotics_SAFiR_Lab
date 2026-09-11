# HERCULES Synchronized UAV–UGV Data-Collection Pilot

Status: **PLAN — awaiting user sign-off before any code (Step 1 of 5).**

This is a **scoped stretch-goal pilot**, not a pivot. It does not change the
official phase status (Phase 1 active), does not touch the frozen Gazebo/Nav2
baseline, does not touch `/opt/ros/humble`, `/etc/clearpath`, `/dev/sda`, or the
NVIDIA/CUDA stack, and produces only clearly-labelled **synthetic** data kept
separate from real-Jackal `datasets/`. It follows D-011 (visible Unreal + RViz2
for any sim motion) and D-012 (HERCULES only; Gazebo frozen).

Base paper: J.-M. Fortin et al., *UAV-Assisted Self-Supervised Terrain Awareness
for Off-Road Navigation*, ICRA 2025 (arXiv:2409.18253). Method recap and the
full reimplementation roadmap already live in
[`reimpl_uav_terrain_awareness_PLAN.md`](reimpl_uav_terrain_awareness_PLAN.md);
this document only covers the **data-collection pilot** (paper steps 1–2:
synchronized capture + 30 cm patch extraction + self-supervised labels), driven
by HERCULES's own trajectory/clock/export machinery instead of hand-driving.

---

## 1. Goal of the pilot

Turn the current *manual* HERCULES demo (WASD teleop + live bridge + octomap)
into an *automated, synchronized, repeatable* UAV–UGV capture that mirrors the
paper's data pipeline:

| Paper (Fortin et al.) | This pilot |
|---|---|
| Warthog drives straight ~1.5 m/s, ArUco marker on roof | CPHusky replays a fixed ~50–100 m waypoint path via HERCULES's waypoint controller (no WASD); georeferenced from exact sim pose (no marker) |
| DJI Mavic 3E hovers ~10 m directly overhead, nadir 4K | Drone1 replays the **same XY polyline at a locked −10 m NED offset** (leader–follower), nadir camera |
| PTP clock sync, drone synced by hand | One global sim clock: `simPause` + `simContinueForTime(dt)` stepping — every stream sampled on the same tick |
| POI every 30 cm along RTK path, turning segments dropped | 30 cm path-distance resampling of the dense per-tick logs, yaw-rate turn rejection |
| Labels Mz, Mω, Mp per 1.5 m patch | Mz, Mω only (see §7); **Mp explicitly out of scope** |
| KITTI layout + ROS 2 bags | `data/hercules_pilot/<seq>/` KITTI-style + optional `rosbag2` via HERCULES's packer |

---

## 2. What HERCULES actually ships (docs + source read)

### 2.1 Leader–follower trajectory mode

- **Concept** (`docs/heterogeneous_autonomy.md`, `docs/dataset.md`): HERCULES's
  end-to-end pipeline does "offline trajectory generation … including
  complementary **coverage** and **leader–follower** trajectory patterns for
  dataset collection", executed by a "unified waypoint-level command interface"
  and an "autonomous waypoint-tracking UGV controller".
- **What is in the public tree:** the *executors*, not a leader–follower
  *generator*:
  - `PythonClient/hero/record_ugv_waypoints_teleop.py`,
    `PythonClient/hero/record_waypoints.py` — record a `<Name>_trajectory.txt`
    (`X Y Z T`, NED, 6 dp) while a human drives once.
  - `UGVWaypointControl/main.cpp` → `client.moveOnPath(waypoints, speed,
    timeout, lookahead=4 m, name, control_hz)` — the autonomous UGV
    waypoint-tracking controller. **Built** at
    `~/hercules_ws/HERCULES/build_release/output/bin/UGVWaypointControl`.
  - `DroneWaypointControl/main.cpp` → `takeoff → moveToZAsync(alt) →
    moveOnPathAsync(path, speed, ForwardOnly, …)`; flags `--use-waypoint-z`
    (use each waypoint's own Z, clamped ≥1 m up) and `--no-return-home`.
    **Built** at `.../bin/DroneWaypointControl`.
  - `dataset_pipeline/generate_dataset.py` — orchestrator: replays every
    vehicle's `<Name>_trajectory.txt` concurrently through those two C++
    controllers while the synchronized collector runs
    (`configs/smalltown.yaml` is the reference config).
  - Real-time alternatives (not used here): `PythonClient/hero/drone_follow_husky.py`
    (`moveToPositionAsync` to Husky XY each 0.1 s) and the repo bridge's
    `auto_follow` / `/drone/set_follow_husky`.

- **How this pilot does "leader–follower":** we generate the follower trajectory
  ourselves — the drone file is the **Husky XY polyline with Z set to −10 m
  (NED) and identical timestamps** — then replay both files concurrently at
  matched ground speed. The drone is therefore locked to a fixed overhead
  offset over the exact UGV route, which is the DJI-over-Warthog geometry. A
  small generator script (`scripts/data/make_follower_trajectory.py`, Step 2)
  does `husky_traj → drone_traj` with a configurable offset `(dx, dy, alt)`.

### 2.2 The data-collection tool's global clock

`PythonClient/hero/data_collection/hercules_multi_vehicle_data_collector.py`:

1. Opens **one `MultirotorClient` (drone, port 41451)** and **one `CarClient`
   (Husky, port 41452)**; `enableApiControl(True)` per vehicle.
2. `pause_client.simPause(True)` — **freezes the whole sim** (one global clock,
   driven through the drone client).
3. Loop for `duration / dt` steps (`dt = 1 / imu_rate`, default 200 Hz):
   - `simContinueForTime(dt)` — advance the global clock exactly one step;
   - `t = step * dt` (sim-time, t=0 at first sample);
   - for **every** vehicle, on that same tick: `getImuData` (every step),
     `getCarState`/`getMultirotorState` for odom (every `imu_rate/odom_hz`
     steps), `simGetImages` (Scene+Depth+Seg) and stereo (every
     `imu_rate/cam_hz`), `getLidarData` (every `imu_rate/lidar_hz`). Image/LiDAR
     getters retry until non-empty.
4. On SIGINT/SIGTERM: finish the current step, `simPause(False)`, close files —
   so an orchestrator can stop it the moment trajectory replay ends.

`generate_dataset.py` wraps this as the `collect` stage: start collector →
`warmup_s` wall seconds → spawn the C++ replay controllers → wait until every
controller exits → `post_replay_grace_s` → SIGTERM the collector.
Sample config note: **"keep 0.29–0.35 m/s for simpause-stepped physics"** for
the Husky, and *"sim-time runs slower than wall-time under stepping"*.

`ClockType` must be `SteppableClock` in `settings.json` for `simPause` /
`simContinueForTime` to behave (the current working `settings.json` does not set
it — see §6).

### 2.3 KITTI-style / ROS 2 bag export

- **KITTI-style layout** (collector + `post` stage), per sequence:
  ```
  data/hercules_pilot/<seq>/
    Drone1/  Husky1/   imu.txt  odom.txt  pose_world_frame.txt
                       synthetic_imu_<rate>Hz.txt
                       rgb_stereo_left/ rgb_stereo_right/ depth/ seg/ lidar/
    calibration/<vehicle>/   (optional cam–IMU maneuvers)
    settings.json            (copy actually used)
    trajectory_data/          (copy of replayed trajectories)
    logs/
  ```
  - `imu.txt`: `t ax ay az gx gy gz` (NED, m/s², rad/s) → `sensor_msgs/Imu`.
  - `odom.txt`: `t px py pz qw qx qy qz` (NED) → `nav_msgs/Odometry`.
  - images named `<t>.png`, LiDAR `<t>.npy` (N×3 float32, NED).
  - `post` also writes `pose_world_frame.txt` (world-NED) and
    `synthetic_imu_<rate>Hz.txt` — **finite-differenced from GT odometry, so it
    has NO real vibration content**; the pilot's Mz uses the *real sensor*
    `imu.txt`, never the synthetic file (see §7 / §8).
- **ROS 2 bag: intentionally NOT part of the pipeline.** Separate tool
  `PythonClient/hero/data_collection/pack_data_to_ros2bag_multi_vehicle.py
  <dataset> <bag_out>` builds a `rosbag2` (SQLite3) with `/imu`, `/odom`,
  `/camera/{color,depth,seg}/image_raw`, `/lidar` (`PointCloud2`), `/tf`, all on
  the recorded sim-time stamps. Optional for this pilot (nice for RViz replay);
  the KITTI layout is the primary artifact.

---

## 3. Pilot environment

CityMap / Cesium **must not** be used: Google Photorealistic 3D Tiles run
far below real-time under stepping and trap the CPHusky (documented, and it
previously crashed the editor). Non-Cesium options:

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| **A. Rough-terrain stand-in** — `simulation/hercules/uav_husky/tools/unreal_create_rough_demo.py` builds `/JackalJ100/Maps/HerculesHillyTerrainDemoV2` (hills, scattered boulders, a buried depression) from engine meshes | terrain variation → non-trivial Mz/Mω labels; already in-repo; matches the paper's intent | procedural, low-fidelity; needs the editor to run the builder once; drive/step stability unverified | **Preferred** if it loads and the Husky drives the path under stepping |
| **B. `/Engine/Maps/Entry`** | proven: `20260907…hercules_entry_smoke_r01` confirmed CPHusky + ROS + odom; memory note confirms the Husky *drives* and the drone flies here | flat, featureless → labels will be near-constant; poor pilot for label sanity | **Fallback** for plumbing validation only |

Recommendation: **A**, fall back to **B** if A won't drive cleanly under the
stepped collector.

---

## 4. The fixed Husky path (Leader-Follower, not WASD)

- **Length / shape:** ~60–80 m, mostly straight with 1–2 gentle (>8 m radius)
  bends; **no turning in place** (the paper drops turning segments; skid-steer
  yaw-in-place under Chaos also produces a spurious forward creep — documented).
  Stays on drivable ground, clear of boulders/depression edges by ≥2 m.
- **Authoring:** either (a) hand-author `Husky1_trajectory.txt` as ~15–25
  waypoints (`X Y Z T`, NED, Z=0) from the map layout, or (b) drive it **once**
  with `record_ugv_waypoints_teleop.py` (D-011: visible viewport) and reuse the
  file forever after. Prefer (a) for exact reproducibility; (b) if the map
  geometry is hard to eyeball.
- **Execution:** `UGVWaypointControl Husky1 <speed> Husky1_trajectory.txt <ctrl_hz>`
  — `moveOnPath`, lookahead 4 m. This **replaces WASD**. Speed: start at
  **0.3 m/s** (the documented stable band for stepped physics); the pilot report
  (Step 5) notes whether 0.5–1.0 m/s stays stable. A 70 m path at 0.3 m/s ≈
  233 s sim-time.
- **Turn rejection metadata:** the 30 cm resampler (Step 2) flags any capture
  point whose windowed yaw-rate exceeds a threshold so labels/patches over
  bends can be excluded, exactly as the paper does with wheel odometry.

---

## 5. Drone overhead lock (the "follower")

- `Drone1_trajectory.txt` = `Husky1_trajectory.txt` XY, **Z = −10.0 (NED)**,
  same T column. Generated by `scripts/data/make_follower_trajectory.py`
  (offset `(dx=0, dy=0, alt=10)` configurable).
- **Execution:** `DroneWaypointControl Drone1 Drone1_trajectory.txt <speed>
  -10.0 --use-waypoint-z --no-return-home` at the **same ground speed** as the
  Husky, so it stays directly above. `--no-return-home` keeps it over the last
  waypoint instead of flying home mid-capture.
- **Overhead-lock quality gate:** the capture script logs, every capture point,
  the horizontal drone-vs-Husky offset `‖(x_d−x_h, y_d−y_h)‖` and the altitude.
  Target < 0.5 m horizontal error; Step 5 reports the distribution (this is the
  pilot's main "sync drift" number alongside clock-tick alignment).
- Nadir framing: downward camera pitched −90°, FOV chosen so a ~1.5 m ground
  patch is well-resolved from 10 m (≈ 8–12 px/cm at 256² over a 3–4 m window).

---

## Progress log

- **2026-09-10 — Step 1 (plan):** approved with 7 locked decisions (see the
  approval message; superseded the §11 open questions).
- **2026-09-10 — Step A:** `ml/terrain_costs/labels.py` built (numpy-only Welch,
  `compute_mz`, `compute_momega`, `alpha` always a parameter, injectable
  `psd_fn`). 23/23 synthetic unit tests pass.
- **2026-09-10 — Step B (config):** `simulation/hercules/uav_husky/config/pilot_leader_follower.json`
  created and copied to `~/Documents/AirSim/settings.json`; the 3 launch
  wrappers (`start_hercules.sh`, `run_uav_husky_simulation.sh` + its `scripts/`
  target) now `cp` that one versioned file instead of each carrying a divergent
  inline heredoc. **`ClockType: SteppableClock` is a documentation no-op** —
  `SimMode: Hero` already defaults to SteppableClock in AirSim
  (`AirSimSettings.hpp:1642`), so runtime clock behaviour is unchanged. Real
  changes: Husky1 gains an IMU sensor (SensorType 2) + an explicit `front_center`
  RGB camera; Drone1 camera `"3"` is pinned nadir (`Pitch: -90`, 1280², FOV 60).
  All additive. WASD teleop smoke test: **pending user run** (needs the visible
  viewport, >few minutes, GPU).

## 6. `settings.json` changes (Step B — implemented)

Edits go to `~/Documents/AirSim/settings.json` **and** a versioned copy under
`simulation/hercules/uav_husky/config/` (new: `pilot_leader_follower.json`).
These are AirSim config, not protected system config.

| Change | Why |
|---|---|
| `"ClockType": "SteppableClock"` | required for `simPause` / `simContinueForTime` global-clock stepping |
| Husky1 `Sensors.imu` = `{ "SensorType": 2, "Enabled": true }` | **currently missing** — needed for real accel+gyro (Mz/Mω). AngularRandomWalk / noise params left at AirSim defaults unless Step 5 shows the signal is unusable |
| Husky1 `Cameras.front_center` (Scene, e.g. 1280×720, MotionBlur 0) | paper's ZED-X-equivalent forward view; currently only referenced in `SubWindows`, not defined |
| Drone1 `Cameras.down` (Scene, `Pitch: -90`, nadir) | the aerial nadir view; currently the bridge reads camera id `"3"` with no explicit definition |
| keep Husky1 `IsFpvVehicle` | harmless; API control from the controller overrides viewport keys during replay |
| LiDAR stays on Husky1 (16-ch, 50 m) | reused for Step 4 traversability, captured on a separate slow pass |

Drone spawn stays at the current floor-level offset; no `simSetVehiclePose` /
`reset` on Husky1 ever (documented editor-crash trigger).

---

## 7. Step 3 preview — label computation (REUSE, don't duplicate)

**Blocker to resolve at sign-off:** the task says import the formulas "already
implemented in `ml/terrain_costs/` for the real Jackal". **`ml/terrain_costs/`
does not exist.** `ml/` contains only empty package dirs (`.gitkeep`);
`datasets/` does not exist; there is no Welch/vibration/`Mω` code anywhere in
the repo; `CURRENT_STATUS.md` confirms "ML … work has not started". So there is
nothing to import yet.

Proposed resolution (needs your OK): **create `ml/terrain_costs/` now as the
single canonical implementation** of the paper's exact math, with **no
sim-specific assumptions**, so the future real-Jackal pipeline imports the *same*
module. This honours "don't duplicate" — the math is written once, in the shared
location, and this pilot is its first caller.

- `Mz(window) = ln(1 + B)`, `B` = band power of IMU z-accel over **1–30 Hz**
  from a **Welch PSD** over `W = [t−α, t+α]`, `2α` = time to travel one robot
  length (CPHusky ≈ 1.0 m; at 0.3 m/s → `2α ≈ 3.3 s`).
- `Mω(window) = ‖[ωx, ωy]‖` (roll/pitch rates), same window.
- Both smoothed with a discrete Gaussian `N(0, 0.5²)` along the path.
- Input is the **real** `Husky1/imu.txt` stream (200 Hz), never
  `synthetic_imu_*Hz.txt`.
- SciPy note: `scipy.signal.welch` is **not cleanly available** (system SciPy
  1.8 vs NumPy 2.2 mismatch; `herculesvenv` has no SciPy). Decision at sign-off:
  (a) implement Welch with `numpy` FFT only inside `ml/terrain_costs/` (no new
  dependency, fully controlled), or (b) add `scipy` to `herculesvenv`
  (needs approval). **Recommend (a).**

### Mp (energy) is OUT OF SCOPE for this sim pilot

The paper's third label `Mp = ∫ I_b(t)·V_b(t) dt` over one robot length is the
electrical energy from the main-battery current/voltage sensors. **AirSim /
HERCULES simulates no battery, motor-current, or power model for the CPHusky.**
There is no measured electrical quantity to integrate, and the project already
forbids inventing energy labels from undocumented proxies (D-001's
interpretability rationale; `reimpl_…PLAN.md` §8.2; PHASES.md Phase 5 depends on
real voltage/current). Fabricating an `Mp` from throttle, speed, or slope here
would be an undocumented proxy mislabelled as a measured energy cost. Therefore
the pilot ships **Mz and Mω only**. A terrain-dependent energy model remains
future Phase-5 work, to be built from real Jackal/Husky battery telemetry, not
from this simulation.

---

## 8. Step 4 preview — ground-truth traversability reference

**Caveat to resolve at sign-off:** HERCULES ships **tile → binvox → `.bt`
octree**, not a finished elevation/slope map. `docs/voxel_grid.md` +
`PythonClient/hero/`:

- `client.simCreateVoxelGrid(center, nx, ny, nz, res, out.binvox)` — occupancy
  voxels (`get_voxel_grid.py`, `voxel_binvox_tesselation.py`).
- `combine_binvox_to_bt_*.sh` → `binvox2bt` → combined `.bt`. These reference a
  **modified** `binvox2bt_unique_offsets` under `~/octomap/bin/` (not present);
  stock `binvox2bt` **is** available at `/opt/ros/humble/bin/binvox2bt` (call
  only — never modify). For one ~80 m corridor a **single tile** avoids the
  multi-tile offset tool entirely.

Proposed Step 4 (small, non-HERCULES-invasive):

1. One `simCreateVoxelGrid` over a bounding box around the path (e.g. 120×120×20
   m at 0.20 m) → `env.binvox`.
2. `binvox2bt` → `env.bt` (or keep the binvox and read it directly in Python).
3. Derive a **2.5-D elevation raster** (per XY column: highest occupied voxel =
   ground height) and a **slope raster** (gradient magnitude of the elevation
   raster, degrees) — a ~40-line `scripts/data/voxel_to_elevation_slope.py`.
4. Save `elevation.npy`, `slope.npy`, `env.bt`, and a PNG preview under
   `data/hercules_pilot/<seq>/ground_truth/`, plus a small `meta.json`
   (origin, resolution, frame = world-NED).

This gives a geometric ground-truth surface to compare learned Mz/Mω costs
against later. It is a **geometry** reference (slope/roughness), not a
vibration ground truth.

---

## 9. Step 5 preview — small-scale validation only

One end-to-end run of the ~70 m path. Report:

- sample count (capture points at 30 cm; expect ~230 for 70 m, minus turn
  rejections);
- **sync evidence:** max |Δt| between the stored tick and each stream's stamp
  (expect 0 — same tick by construction); drone overhead offset distribution
  (§5); any collector "reached duration before replay finished" warning;
- **label sanity:** Mz / Mω ranges and histograms vs. the paper's reported
  behaviour (Mz ≈ `ln(1+B)`, low over smooth ground, higher over the boulder
  field / depression rim). **No real-Jackal numbers are on file yet** (ml/
  empty), so "compare to real-Jackal ranges" becomes "compare to the paper's
  published ranges + internal consistency (smooth < rough)". If/when real-Jackal
  Mz/Mω exist, rerun the comparison.
- RPC stability: any `SIGSEGV` / reconnect during the stepped run.

**No scale-up, no training.** Those are separate, explicitly-approved steps.

---

## 10. File inventory

**Created by this pilot (all new, none of it edits existing pipeline files):**

| Path | Step | Purpose |
|---|---|---|
| `docs/HERCULES_PILOT_PLAN.md` | 1 | this document |
| `simulation/hercules/uav_husky/config/pilot_leader_follower.json` | 2 | versioned `settings.json` (SteppableClock, Husky IMU + front cam, drone nadir cam) |
| `simulation/hercules/uav_husky/trajectories/Husky1_trajectory.txt` | 2 | fixed ~70 m ground path |
| `scripts/data/make_follower_trajectory.py` | 2 | Husky traj → drone overhead-offset traj |
| `scripts/data/hercules_capture.py` | 2 | synchronized stepped capture (Husky RGB, aerial RGB, Husky IMU, both GT poses) + 30 cm resampling + metadata |
| `scripts/data/voxel_to_elevation_slope.py` | 4 | binvox/`.bt` → elevation + slope rasters |
| `ml/terrain_costs/__init__.py`, `ml/terrain_costs/labels.py` | 3 | **canonical** Mz (Welch band-power) + Mω math, shared with future real-Jackal work |
| `ml/terrain_costs/README.md` | 3 | formula provenance (paper eqs), unit tests |
| `data/hercules_pilot/<seq>/…` | 2,4 | synthetic KITTI-style capture + `ground_truth/` — **not** under `datasets/` |
| `experiments/<ts>_hercules_pilot_r01/` | 5 | run record per AGENTS.md experiment rules |

**Called, never modified:** `~/hercules_ws/HERCULES/**` (waypoint controller
binaries, `hercules_multi_vehicle_data_collector.py`, `generate_dataset.py`,
`pack_data_to_ros2bag_multi_vehicle.py`), `/opt/ros/humble/bin/binvox2bt`,
`ros2_ws/src/resource_aware_bringup/**` (bridge, launch, RViz — used for visible
supervision), the frozen Gazebo/Nav2 tree, and (once they exist) real-Jackal
`ml/` pipeline modules.

**Reuse strategy for the capture script:** `hercules_capture.py` follows the
exact global-clock pattern of `hercules_multi_vehicle_data_collector.py`
(`simPause` → `simContinueForTime(dt)` loop, dual RPC clients) but trims the
per-tick work to only the four streams the task asks for (Husky RGB, aerial RGB,
Husky IMU, both poses) to cut RPC load — the documented `SIGSEGV under bursty
load` risk. Depth/seg/stereo/LiDAR are **not** collected on the capture pass;
LiDAR for Step 4 is a separate slow pass. If the trimmed script proves fragile,
fall back to calling `generate_dataset.py --stages collect` unmodified with a
pilot config.

---

## 11. Open decisions for sign-off

1. **`ml/terrain_costs/` does not exist.** OK to create it now as the shared
   canonical Mz/Mω module (§7), first-caller = this pilot? (Alternative: block
   the pilot until the real-Jackal ML pipeline is written.)
2. **Welch implementation:** numpy-FFT-only inside `ml/terrain_costs/`
   (recommended, no new dep) vs. add `scipy` to `herculesvenv` (needs approval)?
3. **Environment:** rough-terrain stand-in `HerculesHillyTerrainDemoV2`
   (recommended) vs. `/Engine/Maps/Entry` (flat, plumbing-only)?
4. **Husky speed under stepping:** 0.3 m/s (documented-stable, ~4 min sim-time
   for 70 m) — accept, or want an attempt at 0.5–1.0 m/s closer to the paper's
   1.5 m/s?
5. **Path authoring:** hand-authored waypoint file (recommended, exact) vs. one
   recorded teleop drive?
6. **ROS 2 bag:** also produce a `rosbag2` via HERCULES's packer for RViz
   replay, or KITTI layout only for the pilot?
7. **Overhead offset:** exactly 10.0 m as stated, and directly overhead
   (`dx=dy=0`)? The paper's drone is nadir and centred.
8. **Editor step to build the map:** Step 2 needs the Unreal editor opened once
   to run `unreal_create_rough_demo.py` (if option 3A) and to Play. Confirm
   that's acceptable within "visible viewport" (it is interactive, supervised).

---

## 12. Guardrail checklist

- [x] No GPU/CUDA/driver changes; no `/opt/ros/humble`, `/etc/clearpath`,
      `/dev/sda` changes (binvox2bt is called, not modified).
- [x] Frozen Gazebo/Nav2 Phase 1 tree untouched; real-Jackal `ml/` modules
      only called, never edited (and none exist yet).
- [x] All sim motion under visible Unreal viewport + RViz2 (D-011).
- [x] Synthetic data isolated in `data/hercules_pilot/`, never `datasets/`,
      labelled synthetic in every `meta.json`.
- [x] Stop for review after each numbered step; stop and ask before any run
      >few minutes or >pilot-sized data.
- [x] Commit + one-line `CURRENT_STATUS.md` update after each approved step.
- [x] No official phase status change.
