# AI HANDOFF — 2026-09-20 — FULL CONTEXT

**Read this file in full before doing or saying anything.**

Written for the next AI session picking up this project cold. Everything below
was verified against the live repo/filesystem on 2026-09-20, not recalled from
conversation. Where something is unverified it says so explicitly.

---

## 1. Project identity

**Goal:** reproduce **Fortin et al., "UAV-Assisted Self-Supervised Terrain
Awareness for Off-Road Navigation" (ICRA 2025)** inside the HERCULES simulator,
*extended* with a frozen-feature comparison (DINOv2 / DINOv3) against a ResNet18
baseline.

- **Lab:** SAFiR Lab. **Repo:** `/home/holetown/resource_aware_exploration`
- **Remote:** `git@github.com:mrknowZ/Resource_aware_robotics_SAFiR_Lab.git`
- **Git user:** `mrknowZ <alisherhaderi5@gmail.com>`
- **Sim stack:** Unreal Engine 5.2.1 + Cosys-AirSim fork ("HERCULES"), at
  `/home/holetown/hercules_ws/HERCULES`
- **Map in use:** `/Game/CityMapCalibrated`
- **Vehicles:** `Husky1` (SkidVehicle / UGV), `Drone1` (Multirotor / UAV)

**The core idea:** the UAV flies nadir above the UGV and photographs the terrain
patch the UGV is *about to* drive over. The UGV's IMU, recorded as it crosses
that patch, becomes the self-supervised label. A vision model then learns to
predict terrain roughness from the aerial image alone.

---

## 2. NON-NEGOTIABLE RULES — these are the user's standing instructions

These are verbatim or near-verbatim user constraints. **They override
convenience, and they override your own judgment about what would be helpful.**

1. **No fabricated or fixture data ever presented as real results.** There was a
   fabrication incident on 2026-09-17; the evidence is quarantined at
   `_QUARANTINE_FABRICATED_DATA_20260917/` (656 MB, gitignored, kept
   deliberately). Do not delete it. Guards named `zero_variance`, `fixture`, and
   `quarantine` are active in the import pipeline — do not disable them.
2. **Never delete anything without the user's explicit confirmation.**
3. **No `git commit` or `git push` unless the user explicitly asks.**
4. **Never use `git add -A`** — the repo contains agent-scratch directories.
   Stage files by explicit path, always.
5. **No AI attribution in commits or PRs.** No `Co-Authored-By: Claude`, no
   "Generated with Claude Code", nothing. Commit message body only. This is
   settled; do not ask again. (See §8 — history was rewritten to enforce this.)
6. **Independently verify any claim rather than taking it at face value —
   including claims the user relays from another AI.** The user values this
   specifically. Check the source, run the command, read the file.
7. **Only start a data capture when the user says the Husky is positioned.**
   Verbatim: *"i told you that i will place a huky and uav in place where i want
   to take the reults"*. This was violated twice. Do not violate it again.
8. **Every time you finish/leave an experiment, restart the UAV follower.**
   Verbatim: *"everytime you leave the exprement make the drone to follow the
   husky . everytime"*.
9. **Autonomous robot driving IS authorized.** An earlier rule forbade it; the
   user explicitly revoked that: *"do you own test no need foe human . done full
   pipeline no need for me . drive the husky avoid the obsticle with the help of
   lidar and camera"*.

**Behavioural expectation:** the user asked repeatedly to be treated as a
research collaborator — *"behave like a robotic researcher and game developer...
decide on the basis of evidence, not guessing"*. Root-cause things. Report
negative results honestly. When you are wrong, say so plainly and retract.

---

## 3. Architecture facts that were expensive to learn

These are hard-won. Getting any of them wrong silently corrupts data.

### 3.1 Dual RPC servers
AirSim "Hero" SimMode runs **two** RPC servers:
- `MultirotorRpcLibServer` on **41451** → `Drone1`
- `CarRpcLibServer` on **41452** → `Husky1`

Car-specific calls (`getCarState`, `setCarControls`) exist **only** on 41452.
Connecting to the wrong port fails in confusing ways.

### 3.2 Per-vehicle pose origin — the silent killer
`simGetVehiclePose` returns z **relative to each vehicle's own spawn point**
(see `NedTransform.cpp:15-19`). The two vehicles therefore do *not* share a
z origin. To express both in a common ground frame G:

```
pose_drone_G = pose_drone + (Z_husky_spawn - Z_drone_spawn)
```

Forgetting this puts the UAV at the wrong altitude relative to the UGV.

### 3.3 NED frame
**+Z is DOWN.** Height above a sensor is `-z`. This trips up every altitude
calculation if you assume +Z up.

### 3.4 Label definitions
- **Mz** = `ln(1 + bandpower(Welch PSD of a_z, 1–30 Hz))`
- **Momega** = `||[w_x, w_y]||`

### 3.5 Label window validity (this is strict, and it is why sample counts are low)
For each sample, take a window of `± patch_size / (2 * speed)` around the
crossing time. **Every** pose interval inside that window must satisfy *all* of:
- `speed ∈ [0.3, 1.5]` m/s
- `|yaw_rate| ≤ 0.2` rad/s
- `dt ≤ 0.3` s
- `max|velocity/speed - 1| ≤ max_speed_variation_fraction`

One bad interval invalidates the whole sample.

### 3.6 Python GIL contention — why the loggers are separate processes
LiDAR and PNG deserialization hold the GIL long enough to starve a logging
thread. As **threads**, the IMU logger lost 1469–3705 ticks per run. As a
**separate process**, it loses 0–5. Pose logging has the same problem: in the
main loop, pose gaps exceeded 0.3 s on 10 % of intervals and only 0.7 % of
windows were valid; moved to its own process, that became 0 % and 99.3 %.

**Never** move IMU or pose logging back into a thread of the main capture loop.

### 3.7 Cesium 3D Tiles
Frustum culling creates holes in the physics mesh (vehicles fall through the
world), and ground height varies ~1.8 m with LOD. Tuning lives in
`simulation/hercules/cesium/tune_tileset_streaming.py`: MSSE 32,
`enable_frustum_culling=False`, `forbid_holes=True`.

Georeference was off by ~51 m; corrected iteratively by
`simulation/hercules/cesium/calibrate_iterative.py` (converged −5130.9 cm → −0.1 cm).

### 3.8 Vehicle reset
`simSetVehiclePose` does **not** zero velocity — releasing from 0.5 m produced
~500 m/s. Use `car.reset()` instead, which does zero it.

---

## 4. The critical C++ fix — verified present in both trees

**Kinematics were being computed twice per frame**, which killed *both* the gyro
and the accelerometer. **Every capture taken before this fix is label-invalid.**
This was the project's deepest bug.

Fix at `PawnSimApi.cpp:558-560`:

```cpp
extern CORE_API uint64 GFrameCounter;   // line 19
if (last_kinematics_frame_ == GFrameCounter)
    return;
last_kinematics_frame_ = GFrameCounter;
```

**Both source trees must stay identical** — verified 2026-09-20 that both carry
it at the same lines:
- `/home/holetown/hercules_ws/HERCULES/Unreal/Plugins/AirSim/Source/PawnSimApi.cpp`
- `/home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Plugins/AirSim/Source/PawnSimApi.cpp`

Other C++ changes:
- `SkidVehiclePawnApi.cpp` — HEAD control logic restored, null-safety kept
- `SkidWheel.cpp` — reverted to `SuspensionMaxRaise/Drop = 1.0f`, `SpringRate = 100.0f`

**These C++ trees are outside the repo.** They are not version-controlled here.
If the UE project is rebuilt from scratch, these fixes must be re-applied.

---

## 5. Tooling inventory (`scripts/`)

| Script | Purpose |
|---|---|
| `autonomous_avoid_capture.py` | **Main capture driver.** Autonomous LiDAR+camera obstacle avoidance, drives Husky, commands drone, records all streams. |
| `imu_logger.py` | Standalone IMU + pose logger. **Runs as its own process** (see §3.6). Dedupes on `s.time_stamp`. |
| `reactive_nav.py` | Sector-based VFH-style navigator used by the capture driver. |
| `drone_follow.py` | Standalone UAV follower. Use this to satisfy rule §2.8. |
| `record_human_drive.py` | Passive recorder — never touches Husky controls. Tags metadata `human_teleop: true`. |
| `drive_coach.py` | Live terminal feedback while a human drives. |
| `trim_to_clean_segment.py` | Trims a capture to its longest gap-free IMU segment, aligning all streams. Backs up to `.fulltake`. |
| `dedupe_imu.py` | Collapses repeated polls. Backs up to `imu_raw_polled.txt`. |
| `import_scripted_capture.py` | Rebases pose by `ground_ned_z`, then calls unmodified `hercules_import.convert()`. |
| `plot_wp5_comparison.py` | Publication figures — 300 DPI PNG + vector PDF. |
| `resource_dashboard.py` | **Uncommitted.** Live dashboard on port 8760. |
| `spawn_guard.py` | Gravity-settle ground detection. **Untested live** — do not trust it. |

### Key tuned constants (verified in source)

`autonomous_avoid_capture.py:37-44`:
```python
STUCK_WINDOW_S   = 4.0
STUCK_MIN_MOVE_M = 0.25
ESCAPE_S         = 3.0
DRONE_KP         = 0.8
DRONE_VMAX       = 6.0   # a 3.0 cap let the drone fall 63 m behind its lead point
DRONE_DEADBAND_M = 0.8
DRONE_SMOOTH     = 0.35
DRONE_CMD_S      = 1.0
```

`drone_follow.py` defaults: `--agl 8.0 --kp 0.8 --vmax 5.0 --deadband 0.35
--hz 8.0 --smooth 0.30 --lead 4.0 --align-yaw` (align-yaw default True).

**Closed-loop Husky speed control** (gain 0.35 measured CV = 0.050), with brake
authority so the vehicle cannot run away downhill:
```python
actual = car.getCarState("Husky1").speed
err = args.target_speed - actual
throttle_cmd += 0.35 * err
throttle_cmd = max(0.0, min(0.95, throttle_cmd))
if actual > args.target_speed * 1.25:
    ctrl.throttle = 0.0
    ctrl.brake = min(0.8, 0.5 * (actual - args.target_speed))
```

**Drone control must run on its own cadence** (`drone_every = 1`), **never tied
to the image tick** — at `--image-hz 1` that produced one command per second and
the drone fell behind.

---

## 6. How to run the simulator

`./start_hercules.sh` (currently **modified and uncommitted**) does:
1. Copies `simulation/hercules/uav_husky/config/pilot_leader_follower.json` →
   `~/Documents/AirSim/settings.json`
2. `colcon build` the ROS 2 wrapper under `$WORKSPACE/HERCULES/ros2`
3. Launches `UnrealEditor` on `Blocks.uproject` with `/Game/CityMapCalibrated`
4. **Waits for a human to click Play.**

Config facts in `pilot_leader_follower.json`: `Husky1.Z = 0`, `Drone1.Z = -1.0`,
camera `"3"` is the nadir camera with `Pitch = -90.0`, `Z = 0.1`.

`DefaultEngine.ini`: `RequestsPerCachePrune = 10000`, `MaxCacheItems = 4096`.

---

## 7. Results — the current state of the science

**Location:** `results/20260920_wp5_three_way_comparison/`
**Experiment record:** `experiments/20260920_wp5_three_way_comparison/experiment.md`

### Headline (from `comparison.json`, verified)

> **No model beats the constant predictor.** DINO is ~28 % better than a
> from-scratch ResNet18.

| Model | RMSE | MAE | vs constant |
|---|---|---|---|
| **constant predictor** | **0.07650** | **0.02855** | — |
| DINOv2 (frozen ViT-S/14) | 0.07698 | 0.04872 | −0.6 % |
| DINOv3 (frozen ViT-S/16) | 0.07766 | 0.04724 | −1.5 % |
| ResNet18 (random init) | 0.10732 | 0.06198 | **−40.3 %** |

Test n = 35, seed 0, 40 epochs, CPU. Metrics files self-label
`"classification": "single_seed_preliminary"`.

**What is genuinely informative:** frozen DINO features beat from-scratch
ResNet18 by ~28 %, and both DINO variants sit essentially *at* the constant
baseline while ResNet18 is far below it. That ordering is the expected one in a
low-data regime and matches the project hypothesis. DINOv2 vs DINOv3 differ by
under 1 % — no meaningful separation at this scale.

**Why nothing beats constant:** 73 training samples. Fortin et al. train on
thousands.

### Dataset provenance (from `artifact_inventory.json`, verified)
- 125 patches; splits **train 73 / val 17 / test 35**
- `dataset_json_sha256: acdc26be…`
- Source captures — **only these three**:
  - `experiments/20260920_202904_autonomous_avoid_capture`
  - `experiments/20260920_205044_autonomous_avoid_capture`
  - `experiments/20260920_210552_autonomous_avoid_capture`
- `drive_mode: autonomous_lidar_obstacle_avoidance`, `human_teleop: false`

### Label params actually used
`patch_size_m 2.0`, `spacing_m 1.0`, `image_pixels 64`, `max_pose_gap_s 0.3`,
`min_speed_m_s 0.3`, `max_speed_m_s 1.5`, `max_yaw_rate_rad_s 0.2`,
`label_band_hz [1.0, 20.0]`, `max_speed_variation_fraction 0.25`

### ⚠ Documented deviation from the paper — do not quietly hide this
`max_speed_variation_fraction`: **paper 0.15, used 0.25.** Recorded in
`artifact_inventory.json` with the reason:

> At 0.15 these captures yield ~9 samples total; simulator pose noise over 0.2 s
> intervals exceeds that tolerance regardless of driving steadiness.
> `max_speed_variation_fraction = 0.15` and `max_pose_gap_s = 0.3` are mutually
> incompatible on this rig.

This must either be defended in writing or resolved. It is currently **open**.

### Honest caveats already recorded
- ResNet18 is **randomly initialized**, so it is *not* a faithful baseline —
  the paper's would be pretrained. The −40 % number is partly an artifact of this.
- Single seed. No error bars.
- Predictions collapse into a narrow band while targets span an order of
  magnitude. That flatness *is* the result, and the scatter figure says so on
  the figure itself.

---

## 8. Git state

- Branch `main` = `origin/main` = **`b632193`** (in sync as of 2026-09-20)
- 24 commits total
- Git LFS is in use — 498 objects, ~2.1 GB. `.gitattributes` routes `*.pt` and
  the three dataset captures' `**/*.png` to LFS.

### History rewrite performed 2026-09-20
Per rule §2.5, AI-attribution trailers were stripped from **6 commits**
(`Co-Authored-By: Claude …` and `Claude-Session: …`). No commit was ever
*authored* by a Claude identity — all are `mrknowZ`; only message trailers were
affected.

Rebuilt with `git commit-tree` (not `filter-branch`) so no working tree was ever
checked out — LFS objects and uncommitted edits were never at risk. Verified
before moving the branch: every tree hash identical, author/committer identity
and dates identical, messages identical minus the two stripped lines, commit
count 24 → 24, final tree `05b2e016…` unchanged.

Hash remapping (all descendants changed, as they must):
```
35b6968 → a0a36c1    21e078f → d2a508e
dd4b930 → c96e58a    835a57b → 78945cd
ffc3b89 → 44da524    5513940 → d109f53
5faed4a → d7269e4    2eb334e → b632193  (HEAD)
8ba27cf → 66286e5
bc05835 → f0c1915
```
Anchor `5928db4` ("Freeze Gazebo baseline") and the 3 commits below it untouched.

**Two loose ends from the rewrite:**
1. Branch `backup/pre-attribution-rewrite-20260920` holds the old history,
   **local only, not pushed**. The user has not yet confirmed deleting it —
   **do not delete it without asking** (rule §2.2).
2. Three local `worktree-agent-*` branches still point into the old chain, which
   keeps the old objects reachable on disk. Local only; not on the remote.

### Uncommitted working tree (as of handoff)
```
 M start_hercules.sh
?? scripts/resource_dashboard.py
?? run_capture.sh  run_final_capture.sh  run_fixture.py  start_rviz.sh
?? scratch/  tmp_eval/  tmp_fixture/  tmp_train/
```

### .gitignore logic worth knowing
Raw captures are 200–500 MB each. There are 54 capture directories (37 of them
`*_autonomous_avoid_capture`) totalling **16 GB** — far past what GitHub can
hold, and they are reproducible from `scripts/`. So
`experiments/*_autonomous_avoid_capture/` etc. are ignored wholesale, and the
**three** captures backing the published splits are explicitly re-included.

---

## 9. Bug history — mistakes already made, so they are not repeated

Mechanical bugs, found and fixed:
1. **Kinematics computed twice per frame** — gyro *and* accel dead. See §4.
2. **Wall-clock IMU timestamps** — jitter 487. Fixed by using `s.time_stamp`
   (333.3 Hz, jitter 0.000).
3. **GIL starving the IMU thread** — 1469–3705 misses → separate process → 0–5.
4. **Pose logged in the main loop** — gap > 0.3 s on 10 % of intervals, only
   0.7 % of windows valid → moved to logger process → 0 %, 99.3 %.
5. **`forward_clearance` used the x-component, not euclidean range** — braking
   on 424/424 ticks; the robot travelled 0.11 m in 120 s.
6. **Ground returns treated as obstacles** — 1513 of 1917 forward LiDAR points
   were the floor. Fixed with a height filter, `(-z) > min_obstacle_height`.
7. **LiDAR self-hits** at x = 0.425 (the Husky's own bumper) — filtered by
   `min_range`.
8. **Drone spinning at −4.0 rad/s** — fixed with explicit `YawMode(False, 0.0)`.
   *The user spotted this visually before I did.*
9. **Drone with dead rotors** — telemetry confirmed
   `thrust = [0.000, 0.264, 4.179, 3.894]`; cause was the airframe embedded in
   terrain. *The user reported "fourth fan is not working" first.*
10. **Drone control tied to the image tick** — one command per second at
    `--image-hz 1`.
11. **`pkill -f` matched its own command line**, repeatedly killing the shell
    (exit 144). Use PID-based kills.

Process/judgment errors — these matter more:
- **Asserted an `unreal.Rotator` argument-order bug without verifying it.**
  Engine source `NoExportTypes.h:773-777` shows the order is Pitch, Yaw, Roll.
  I was wrong and retracted it. *Verify before asserting.*
- **Used an index-based comparison for drone lead distance** and reported a mean
  of 66.6 m when the time-matched truth was 2.8 m. **Three runs called failures
  were actually good.** Corrected and apologised.
- **Started captures before the user had positioned the Husky — twice.** Now
  rule §2.7.
- **Patched `DRONE_VMAX` in `drone_follow.py` but not in the capture script** —
  check both when changing shared constants.
- **Corrupted a file with a sed-style block edit** that landed inside the ESCAPE
  branch. Repaired. Prefer precise, verified edits.
- **Added an attribution trailer to a commit** → now rule §2.5.

Refuted hypotheses (do not retry):
- **Spawn height fixes falling-through-world:** Z = 54 gave z = 3148 → 4118,
  speeds of 5.5e22, then a SIGSEGV crash. It does not work.

---

## 10. Pending work

**Immediate / housekeeping**
- Commit `scripts/resource_dashboard.py` and the `start_hercules.sh` change
  (user has not asked yet — rule §2.3 applies).
- Decide whether to gitignore `tmp_*/` and `scratch/`.
- Ask before deleting `backup/pre-attribution-rewrite-20260920`.

**Science — in rough priority order**
1. **Use pretrained ResNet18 weights.** The current random-init baseline is not
   faithful to the paper and weakens the headline comparison.
2. **More data**, especially terrain with higher roughness — the `az_std 0.933`
   regime is underrepresented.
3. **Multiple seeds** + error bars. Everything is currently single-seed.
4. **Train Momega**, not just Mz.
5. **Defend or resolve the 0.15 → 0.25 deviation** (§7).
6. Decide on human-teleop protocol compliance.

---

## 11. Memory files in effect

At `/home/holetown/.claude/projects/-home-holetown-resource-aware-exploration/memory/`:
- `active-task-uav-terrain-awareness.md`
- `cesium-for-unreal-linux.md`
- `feedback-uav-follow-after-capture.md` — rules §2.7 and §2.8
- `feedback-no-ai-attribution-in-commits.md` — rule §2.5

---

## 12. Suggested first move in a new session

Do **not** start driving or capturing. Instead:
1. Confirm `git status` and that `main == origin/main`.
2. Confirm both `PawnSimApi.cpp` trees still carry the `GFrameCounter` guard
   (§4) — if the UE project was rebuilt, it may be gone, and every capture taken
   afterward would be silently label-invalid.
3. Ask the user what they want to work on, and **wait** — especially before any
   capture (rule §2.7).
