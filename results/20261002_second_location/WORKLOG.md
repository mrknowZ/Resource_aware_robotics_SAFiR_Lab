# Work log — replication at a second location on RA01 (2026-10-02)

**Why (user, 2026-10-02):** every simulated test so far used one place: the Region A test track (strips N 15–43,
E 2–14, beside the road and fence). Seed 0 and seed 1 were the same three positions with the surfaces permuted.
A result that holds only there could be an artefact of that ground, slope, lighting or background. Repeat the main
results at a different location before calling them good. Simulation only; nothing here is evidence about real terrain.

**Results to replicate (fixed before driving):**
- **R1 map:** the checkpoints trained ONLY on the seed-0 Region A runs (`results/20260926_positive_control_eval/
  T_transfer_seed0_to_heldout/fold_0_seed0_to_heldout/{resnet18,dinov2,dinov3}_s{0,1,2}_tr/best.pt`, not retrained)
  rank the three strips correctly (smooth < fine gravel < coarse rock) from 20 m nadir frames of Location B, and the
  map error vs the measured strip Mz beats the constant. At Region A: 9/9 correct order, RMSE 0.19–0.27 vs 0.55.
- **R2 drive test:** the planned path (cost map + depth-survey obstacle layer, 2.5 m margin) gives much less measured
  vibration than the straight line through the strips. At Region A: 1.22 vs 24.07 Mz × m (−95 %), 3 drives each.
- **R3 vehicle (supporting):** the speed of the Husky at throttle 0.02 vs 0.55 on smooth ground (Region A: 0.82 vs 0.86).

**Second-location design:** same three strip fills and object parameters as Region A (`build_test_track.py`
SURFACE_FILLS), a NEW order and a new seed (2), on open ground found by a fresh drone survey (no trees/fence within
3 m of the lanes; slope from the build's collision ground survey reported before driving). The site and the lane
direction are recorded in Step 2 (the first candidate, "B", was rejected there).
**Pass criteria:** R1 order correct in ≥ 8/9 checkpoints and RMSE < constant in ≥ 8/9; R2 planned < 50 % of straight
in every pair; all capture gates PASS. Any failure is reported as the finding.

## Step 1 — 2026-10-02 ≈ 04:45–04:55 UTC: new start script for Rural Australia (user request)
- **Problem:** the user starts the simulation with `scripts/run_uav_husky_simulation.sh` (bash history: modes `ros`,
  `teleop`), which opens the UE 5.2 editor on the **Cesium** city map and copies an old template over
  `~/Documents/AirSim/settings.json`. The user asked for a separate script for the Australian area.
- **New:** `scripts/run_australia_simulation.sh` (modes in its header). Uses `rae sim australia`, `rae drone up`,
  `drone_follow.py`, `rae rviz`; never changes `settings.json` (only checks Husky1 + Drone1 exist); exact-PID stops.
- **Bridge test (for the `bridge`/`teleop` modes):** follower and RViz stopped first; `hercules_multi_robot.launch.py
  husky_api_control:=true` started headless: `/cmd_vel` 0.4 m/s for 4 s moved the Husky 4.6 m (works); odometry and
  LiDAR ≈ 1.6 Hz; camera topics empty (knowledge base `simulator.md`). Stopped by SIGINT, nothing left.
- **Verification (live, before committing):** `stop` → simulator stopped in 3 s; `all` → READY
  (`experiments/20261002_005123_sim_start/`), drone lifted, check PASS (Husky at rest, drone 9.9 m above), follower PID
  3647179, RViz PIDs 3647343–3647403, final check PASS (drone 10.0 m), rc 0 (`log/australia_script_test_*.log`).
  `drivecheck` → Husky drove 3.18 m (N 0.01 → 3.19), at rest after, drone back at 10.1 m: PASS.
  `check` / `status` / `--help` run. Two bugs found while testing and fixed before the commit: wrong JSON field names in
  the check (`sim.husky`, `height_above_husky_m`), and the status line.

## Step 2 — 2026-10-02 ≈ 05:00–05:20 UTC: choosing the second location
- **Candidate B** (E ≈ 78–90, N ≈ 22–50, from the 2026-09-26 120 m photo): `rae survey locB --alt 60 --point B:36:84` →
  `experiments/20261002_locB_survey/B/`. **Rejected:** open band only N ≈ 25–48 between two tree belts, deadwood at
  E 76–86 / N 40–46, rocks and logs to the SE, a bush at E 65–72.
- The 250 m photo (`experiments/20260926_tt_survey/WIDE_250m.png`) shows that the big open patch NE of the road IS
  Region A. Wider search: `rae survey locsearch --alt 120` at 6 points 100–150 m out → `experiments/20261002_locsearch_survey/`.
- **Bug found:** the survey stopped short of far points (asked N150 E0 → photographed at N 87; asked N −89 E 121 → N −52
  E 74). **Cause:** `survey_topview.py` waited with `moveToPositionAsync(...).join()`, which returns when the 20 s RPC
  timeout expires (≈ 100 m at 5 m/s). The metadata always held the true centre, so no earlier survey is mislabelled.
  **Fix:** re-issue the move until within 1 m (or `--move-timeout`, 240 s); metadata `requested_centre`, `reached`,
  `miss_m`; prints NOT REACHED otherwise. **Evidence:** re-run reached (−89.2, 121.3), miss 0.29 m
  (`experiments/20261002_locC_survey/C/top_meta.json`); the short one kept as `experiments/20261002_locC_survey_SHORT_not_reached/`.
- **Chosen: Location C**, ≈ 140 m SE of Region A, on the far side of the road (survey SE photo, centre N −67 E 118, and
  `experiments/20261002_locC_survey/C/top_scene.png`, 60 m, 0.053 m/px). Open bare ground with trails. Constraints read
  from the photo: wire fence E–W at N ≈ −71…−73 (branch north at E ≈ 118); roadside fence diagonal (E ≈ 95 at N −85,
  E ≈ 102 at N −97); two boulders at E 120–121, N −95 and −100; trees and deadwood from E ≈ 142.
- **Track C:** the free area is ≈ 35 m E–W but only ≈ 26 m N–S, so the lanes run **east–west** (same strip size
  8 × 12 m, 2 m gaps). Strips N −91…−79; W→E: S1 smooth E 106.5–114.5, S2 coarse_rock 116.5–124.5, S3 fine_gravel
  126.5–134.5 (order differs from seed 0 and seed 1). Lanes E 105 ↔ 136. Margins: north fence ≥ 6 m, boulders ≥ 4 m,
  trees ≥ 6 m, roadside fence ≥ 6 m at the west end.
  Note: the robot crosses the strips E–W here (N–S in training). The cost-map patches are cut north/south-facing as in
  training, so this changes only the driving direction for the measured labels, not the patch orientation.
- `scripts/tt_capture_run.py`: lane ends derived from the layout (strip extent ± 1.5 m; Region A tracks give exactly
  N 13.5/44.5 as before, checked); `--direction east|west` with `--lane-n`; route.json `lane_n_m`.

## Step 3 — Track C built, slope measured; ground-truth drives (design fixed before driving)
- Built: `build_test_track.py --spec track_C_spec.json --seed 2 --out track_C` (`track_C_build.txt`): collision ground
  survey 31 × 63 points, NaN 0; S1 smooth 0, S2 coarse_rock 384, S3 fine_gravel 1728 objects (= Region A counts);
  parked IMU 98.8 updates/s.
- **Ground (`ground_slope.json`, plane fit before spawning):** Region A tilt 0.94° (rises 0.91° toward the south;
  bumps σ 0.15 m); **Track C tilt 2.98° (rises 2.59° toward the north, 1.47° toward the west; bumps σ 0.35 m, range
  1.69 m)** — steeper and bumpier than Region A, so it is a real change of ground. (First fit had the north sign
  flipped: the grid rows run north → south from `sample_origin`; checked against F1 poses, z_NED 0.661 at N 43 vs 0.266
  at N 25 = southbound uphill.)
- **Truth drives (`run_truth.sh`, log `run_truth.log`):** 8 runs `ttc_run01–08`, lanes N −81, −83, −85, −87, −89, −82,
  −86, −88, alternating east/west, `tt_capture_run.py` defaults (0.9 m/s, PI ki 0.3, no brake, drone 20 m) = the
  held-out protocol. Retry only if nothing was driven. RViz and the follower stopped during the drives.
- **Dataset (after the drives), same recipe as `datasets/20260926_positive_control_heldout_wingates{,_clean}`:**
  `positive_control_pipeline.py <name> --layout track_C/layout.json --settings simulation/hercules/uav_husky/config/
  pilot_leader_follower.json --gate-override max_yaw_rate_rad_s=1.0 --gate-override max_speed_variation_fraction=0.35
  --steps dataset,labels`, then the robot-in-patch removal (`pc_exclude_samples.py`) as for the held-out set.
- **Bug found at the first drive:** `PLACE FAILED: no stable ground under the drone at the destination` (ttc_run01
  attempt 1). **Cause:** `Rig.place` (`run_route_session.py`) switches to slow velocity closing (≤ 1.5 m/s) after 6 s and
  gives up after 60 s, so a start ≈ 140 m away (Husky parked at spawn) cannot be reached. **Fix:** beyond 10 m from the
  station keep re-sending the move (every 15 s) and add distance/3 s to the wait; closing behaviour within 10 m
  unchanged. Attempt 2 (old code, drone already near) placed fine; runs 02+ use the fix.
- ttc_run01 (`experiments/20261002_010850_ttc_run01_capture`, N −81 east): gates PASS (ground 0.908 / reported 0.87,
  IMU 85.6/s, in-frame 100 %, tilt p95 6.6°); crossed smooth 1.6–9.5 m, coarse 11.6–19.5, fine 21.8–29.5;
  Mz smooth 0.007, coarse rock 1.79, fine gravel 1.16.

## Step 4 — 2026-10-02 05:07–05:21 UTC: truth drives done; dataset
- `run_truth.log`, summary `track_C/captures.md` + `track_C/h2_runs.json` (`tt_summarize_runs.py --out track_C --glob
  "20261002_*_ttc_run*_capture*"`; its "lane E" column is empty for E–W lanes, cosmetic).
- **7 valid, 1 invalid.** ttc_run07 (N −86 east) **stuck in the coarse rock** at E 122.6 after 18 m (throttle 0.85, no
  progress) — kept and flagged, not retried (a Region A held-out run stalled the same way, tth_run05).
  ttc_run04 and ttc_run08 needed their one allowed retry: attempt 1 captured nothing because the drone stayed
  1.19 / 1.02 m from its station for 60 s (both westbound, heading −90°; the known "drone settles short" behaviour).
- Per-run strip Mz (rae check segments): smooth < fine < coarse in **7/7 valid runs**; smooth 0.007–0.170, fine
  0.905–1.225, coarse 1.297–2.196. The smooth strip is less smooth than at Region A (0.003–0.008) — the bare ground here
  is bumpier (σ 0.35 vs 0.15 m).
- **Dataset** `datasets/20261002_second_location_trackC_wingates` (identical builder settings and gate overrides to the
  Region A held-out set; log `dataset_build.log`, `pipeline/pipeline_log.md`): 84 samples, **acceptance FAILED: run 06
  has 6 samples (< 10 per run)**. Fewer samples per run than at Region A (6–16 vs 17–22) because more windows fail the
  motion gates here: "speed variation exceeds window assumption" 34 vs 2, "invalid motion inside label window" 47 vs
  31. A property of the steeper, bumpier ground; the gates were NOT relaxed.
- Registration (`registration/`): frame error median 0.49 m, p95 3.17 m (Region A held-out 0.37 / 2.38); 9 Husky-in-patch
  → removed label-blind (`pc_exclude_samples.py`) → `datasets/20261002_second_location_trackC_wingates_clean`:
  75 samples; smooth 15, fine 18, coarse 9, boundary 33.
- **Truth medians (clean):** smooth **0.025**, fine gravel **0.944**, coarse rock **1.938** (Region A held-out: 0.004,
  0.718, 1.292). Same order; all higher here. Used for R1 scoring as medians with their n; the dataset is not used
  for training.

## Step 5 — R1 (map) at Location C: PASS
- Frames (`take_frames.sh`, `take_frames.log`, `track_C/frames/`): Husky parked at E 101, N −85 (facing east);
  6 frames N −83/−87 × E 110.5/120.5/130.5, 20.2–21.2 m above ground (`--agl-from-depth`), 18.2–19.1 mm/px, tilt ≤ 0.1°.
  Visible: the three strips, plus natural sticks, grass tufts and the two boulders (not present at Region A).
- `run_costmap.sh` (= `results/20260930_costmap_heldout/run.sh` with Track C frames/layout/truth) → `costmap/seed*/`;
  summary `costmap/r1_summary.json`:

| Model | Predicted smooth / fine / coarse (seeds 0,1,2 range) | Map RMSE vs measured (constant 0.908) | Order | Region A RMSE (constant 0.552) |
|---|---|---|---|---|
| ResNet18 | 0.24–0.26 / 0.65–0.69 / 1.01–1.05 | 0.583–0.598 | 3/3 | 0.219–0.273 |
| DINOv2 | 0.20–0.22 / 0.54 / 1.14–1.19 | 0.537–0.557 | 3/3 | 0.188–0.199 |
| DINOv3 | 0.24–0.25 / 0.64 / 1.06–1.08 | 0.566–0.577 | 3/3 | 0.217–0.223 |

- **R1 PASS (criteria fixed in advance):** order correct **9/9**, map beats the constant **9/9**.
- **But weaker than at Region A:** error / constant 0.59–0.66 here vs 0.34–0.49 there. The ranking transfers to new
  ground; the **calibration does not**: truth here is higher (rock 1.94, fine 0.94, smooth 0.025) than anything the
  models were trained on at Region A, and they predict in Region A's range (rock ≈ 1.0–1.2). DINOv2 again closest.

## Step 6 — R2 plan (`run_plan.sh` → `plan_dinov2_s0/`)
- `scripts/plan_drive_paths.py`: new repeatable `--no-go N0 SLOPE E0 SIDE` and `--no-fence` (the old `--fence` default
  is unchanged for Region A). Fences from the 60 m photo: north fence N = −72.7 + 0.031 (E − 88), north side blocked;
  roadside fence through (E 95.2, N −85) and (E 101.6, N −97), west side blocked; margin 2.5 m. Inflation 2.5 m (the
  final Region A value); driven area = the track box.
- First try: start (E 102, N −85) blocked — the Husky parked there for the frames shows as an obstacle and the map
  has no data within ~5 m of it (patch clearance). Start moved to E 105 (the truth drives' lane end). Goal E 138, N −85.
- **Straight 33.0 m** (8 m each of smooth, coarse rock, fine gravel). **Planned 41.2 m**, south of the strips:
  outside 32.7 m, smooth 7.8 m, fine gravel 0.7 m, 0 blocked cells crossed (`plan_dinov2_s0/drive_plan.png`).
- Drive test `run_drive_test.sh`: 3 straight + 3 planned alternating, Region A controller. Criterion fixed in
  advance: planned < 50 % of straight measured Mz × m in every pair.

## Step 7 — R2 drive test at Location C: PASS (05:31–05:44 UTC; `run_drive_test.log`, `drive_test_analysis/DRIVES.md`)
`analyze_drive_test.py` (same as Region A: Mz in 3 m windows along the driven track, first/last window excluded;
prediction from the DINOv2 seed-0 map along the driven route).

| Drive | Capture | Driven (m) | Measured Mz × m | Predicted Mz × m | Mean Mz | Path error max (m) | Gates |
|---|---|---|---|---|---|---|---|
| straight 1 | `experiments/20261002_013153_cmc_straight01_capture` | 32.7 | 26.93 | 19.42 | 1.122 | 0.24 | PASS |
| planned 2 | `experiments/20261002_013438_cmc_planned02_capture` | 39.7 | **2.27** | 8.50 | 0.069 | 0.69 | PASS |
| straight 3 | `experiments/20261002_013625_cmc_straight03_capture` | 32.7 | 24.00 | 19.42 | 1.000 | 0.16 | PASS |
| planned 4 | `experiments/20261002_013910_cmc_planned04_capture` | 39.6 | **1.44** | 8.50 | 0.044 | 0.68 | PASS |
| straight 5 | `experiments/20261002_014037_cmc_straight05_capture` | 32.6 | 23.28 | 19.42 | 0.970 | 0.15 | PASS |
| planned 6 | `experiments/20261002_014321_cmc_planned06_capture` | 39.7 | **2.33** | 8.50 | 0.071 | 0.76 | PASS |

- **Straight 24.74 vs planned 2.01 Mz × m on average: −92 %** for a 21 % longer drive (Region A: −95 %, 24.07 vs 1.22).
  Every pair planned/straight 0.06–0.10 < 0.5 → **R2 PASS** (criterion fixed in advance). No stalls, all gates PASS.
- Measured per region (straight): coarse rock 2.26–2.28 (map 1.41), fine gravel 0.85–1.14 (0.69), smooth 0.015–0.020
  (0.20). Planned: off-track ground 0.025–0.038 (map 0.28), its 2 smooth-strip windows 0.13–0.22.
- As at Region A the map ranks the paths correctly but is not calibrated: it predicted −56 %, measured −92 %.
- **Recurring failure (no data lost):** every planned drive failed attempt 1 because the drone stopped 1.0–1.2 m from its
  station for 60 s (path start heading 119°: a long sideways move); attempt 2 always passed. Same cause as ttc_run04/08.

## Step 8 — drone station fix (verified) and R3 design
- **Fix:** `drive_straight_capture.py` station wait: after 6 s, if the drone is ≥ 0.5 m off and not calm, 1 s velocity
  commands toward the station (as `Rig.place`). **Verified:** `experiments/20261002_014523_cmc_verify07_capture`
  (planned path, fresh placement — the case that failed 4/4 first attempts): "drone on station: yes (error 0.38 m,
  9.5 s)", gates PASS. One run; kept outside the R2 set (tag cmc_verify).
- **R3 (supporting, design fixed before driving):** lane N −85 westbound (uphill ≈ 1.5°, like Region A's southbound
  calibration drives), `--fixed-throttle 0.02` and `0.55`, LiDAR off. Compare smooth / coarse / fine strip median speed with
  Region A (smooth 0.82 at 0.02, 0.86 at 0.55).

## Step 9 — R3 at Location C: does NOT replicate Region A (supporting result)
- `experiments/20261002_014713_cmc_throttle08_capture` (fixed 0.02): the Husky **did not move** (0.1 m; gate "no
  ground speed"). `experiments/20261002_014908_cmc_throttle09_capture` (fixed 0.55, PASS): median speed smooth **1.33**,
  coarse 0.83, fine 0.88 m/s.
- Lane profile westbound from the drive's poses: fine strip −1.3°, coarse strip **+5.9°**, smooth strip −1.6°. Region A's
  smooth strip was ≈ 0.9° uphill (0.86 m/s at 0.55, 0.82 at 0.02 once moving).
- **Finding:** Region A's "top speed ≈ 0.88 m/s; throttle hardly matters below 0.8" is location-specific (slope, and
  whether the robot is already moving). Knowledge base corrected (`simulator.md`), Step 3 WORKLOG Step 11 added.
  This is exactly the kind of one-place artefact the second location was meant to catch.
