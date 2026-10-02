# Work log — Step 3 of the trajectory-outcome plan: outcome drives, option (b) uphill and flat only (2026-10-01)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (Step 3), decision D-016. User's choice (2026-10-01): **option (b)**
— drive only uphill (southbound) and flat, because the simulated Husky cannot brake gradually
(`results/20261001_step2_brake_logging/RESULTS.md`). Front camera on (user agreed BEV data is useful). Simulation only.

## Step 1 — Code for Step 3 (before driving)
- `scripts/tt_capture_run.py`: `--speed` (passed to `rae capture --speed`, which also sets the time limit; recorded in
  route.json instead of the fixed 0.9) and `--fixed-throttle` (passed through).
- `scripts/drive_straight_capture.py`: `--fixed-throttle T` = open loop, constant throttle for the whole drive (no PI, no
  brake), so terrain resistance shows as lost speed; metadata `speed_control` (`pi` / `fixed_throttle`), `fixed_throttle`.
- `make_paths.py` → `paths.json`: two S-curves southbound around lane E 8, N 44.5 → 13.5: `s_a15_l16` (amplitude 1.5 m,
  wavelength 16 m, peak curvature 0.231 /m) and `s_a25_l20` (2.5 m, 20 m, 0.247 /m); inside the track box (E 2–14).

## Step 2 — Design (fixed before any drive)
- **Direction:** every drive southbound (N 44.5 → 13.5): uphill ≈ 1.5° over N 43–25, flat over N 23–15.
- **All drives:** drone at 20 m (glide), front camera 2 Hz, LiDAR 10 Hz, `--brake-kp 4` (neutral uphill in Step 2 T4;
  it also stops the PI sending exactly 0 throttle, a hard stop on this vehicle), `--stuck-s 5` (a stalled robot gets 5 s
  to free itself; a stall is kept as an outcome, not retried). Path drives: `--steer-kp 3 --lookahead 3` (drive-test values).
- **Retry rule:** retry once only if nothing was driven (placement failed, IMU logger did not start, no capture folder).
  A drive that ran but failed a gate or stalled is kept and flagged.
- **Pre-flight (on seed 0; kept as data if they pass):** F1 lane E 8, 1.3 m/s (can it reach 1.3 uphill? IMU update
  rate with both loggers ≥ 33/s?); F2 lane E 8, fixed throttle 0.55 (calibrates the fixed-throttle values); F3 path
  `s_a15_l16` at 0.9 (path following uphill).
- **Training layout (seed 0):** speed 0.5 on E 6, 9; 0.9 on E 5, 10; 1.3 on E 7, 11; fixed throttle (two values chosen
  from F2) on E 6 and E 10; paths `s_a15_l16` @ 0.9, `s_a25_l20` @ 0.9 and @ 1.3; lane E 15.5 @ 0.9 (beside the trees at
  E 18–22, exploratory: closest-obstacle variety).
- **Held-out layout (seed 1, rebuilt and verified against the 2026-09-26 record):** 0.5 on E 7; 0.9 on E 9, 11; 1.3 on
  E 6; the two fixed throttles on E 8 and E 10; paths `s_a15_l16` @ 0.9 and `s_a25_l20` @ 0.9; lane E 15.5 @ 0.9.
- About 26 drives. Outputs: captures `experiments/<stamp>_s3_*_capture`, logs and analysis here.

## Step 3 — Simulator up, seed-0 track, pre-flight
- `rae sim start` → `experiments/20261001_142804_sim_start/` (READY, Husky rested); `rae drone up --agl 20` READY;
  `build_test_track.py --seed 0 --out results/20261001_step3_outcome_drives/track_seed0 …`: 2112 objects, identical.
- **F1** `experiments/20261001_143020_s3_f01_capture` (E 8 south, 1.3 m/s): gates PASS; IMU **42.2** genuine updates/s
  with both loggers (≥ 33 gate; ≈ 60 without them). **1.3 m/s is unreachable:** the throttle sat at the 0.85 cap
  97–100 % of the time and the robot ran 0.728 m/s on uphill rock (N 35–43), 0.859 on uphill smooth, 0.886 on flat gravel.
  Kept as data (a saturated-throttle drive; rock is the slowest). **Design change (after F1, reason above):** speed levels
  0.5 / 0.7 / 0.9 m/s instead of 0.5 / 0.9 / 1.3; the 1.3 drives become 0.7.
- **F2** `experiments/20261001_143204_s3_f02_capture` (E 8, fixed throttle 0.55): PASS. Rock (uphill) 0.770 m/s (min −0.03,
  nearly stalled once), smooth (uphill) 0.861, gravel (flat) 0.871. With F1 (0.85 → 0.73 / 0.86 / 0.89): **the simulated
  Husky tops out near 0.87–0.89 m/s**, so above ≈ 0.5 throttle more throttle adds speed only on rock, and 0.9 m/s is
  effectively its maximum. Fixed-throttle values chosen: **0.45 and 0.55**.
- **F3** `experiments/20261001_143337_s3_f03_capture` (path `s_a15_l16`, 0.9): PASS, reached the path end (33.0 of 33.5 m).
- **User request during F2/F3: also drive on the road.** RA01 road from the spawn point north-west (heading −48.2°, the
  2026-09-24 `ra01_test03` stretch, 22 m): start N −0.88, E −0.64; rise −0.08° over 0–7 m and +0.57° over 9–21 m
  (from that run's pose), i.e. flat then gently uphill → allowed under option (b). The invisible fence is ≈ 11 m from the
  centreline (`simulator.md`), clear of the road. Road drives: 0.5, 0.7, 0.9, 0.9 offset 1.5 m right, fixed 0.55.
  `make_road_layout.py` → `road_layout.json` (two sections, `road_se` 0–8 m and `road_nw` 8–24 m, ± 3 m) so the outcome
  script can label road windows like track strips (the 2026-09-26 knowledge base notes the "gravel" there is asphalt).

## Step 4 — Main batch (`run_batch.py`, detached; log `batch_log.txt`)
Order: seed 0 (12 drives), road (5), held-out seed 1 rebuilt and verified (9). Speeds 0.5 / 0.7 / 0.9; fixed 0.45 / 0.55.
- `scripts/analyze_drive_test.py` `region_of`: point-in-polygon instead of bounding boxes (the road sections are
  rotated); identical labels on 20 000 random track points; road points label correctly.
- Launched 18:36 UTC: `setsid nohup … run_batch.py` (PID 3245504), log `batch_log.txt`, summary `batch_summary.json`.
- `scripts/trajectory_outcomes.py` now also gives LiDAR labels per window (`d_min`, `area_new_m2`) and per drive
  (`d_min_m`, `area_m2`, `lidar_scans`), plus `speed_control` / `fixed_throttle`; `ground_height` test added (10 pass).
  Cross-check on Step 2 T1: d_min 3.497 m (prototype 3.5), area 1329 m² (prototype 1264 m² used every 2nd scan).

## Step 5 — Batch stopped at the user's request; RViz opened (2026-10-01 ≈ 18:40 UTC)
- **t04** `experiments/20261001_143705_s3_t04_capture` (E 6, 0.5 m/s): drove, **gate FAIL: ground speed 0.467 vs reported
  0.6 m/s** (ratio outside ±10 %); IMU 40.6/s. Kept; the low-speed mismatch needs a look before more 0.5 m/s drives.
- The user asked for RViz and **not to run the remaining batch** ("do not do the 70 run more. for now open the rviz").
  Stopped `run_batch.py` (PID 3245504, SIGTERM by PID); **t05** (E 9, 0.5 m/s) had just started: interrupted (SIGINT)
  before its driving loop, so `experiments/20261001_143903_s3_t05_capture` is a partial folder without metadata
  (aborted, not data). Its three loggers were stopped by PID; Husky at rest (N 41.5, E 8.9), API control released.
- Done so far in Step 3: F1–F3 (all PASS) and t04 (gate FAIL). Remaining drives (seed 0 ×11, road ×5, seed 1 ×9) not run.
- RViz: `ros2 launch terrain_geometry terrain.launch.py simulator:=true` (read-only adapter: `getLidarData` and
  `simGetVehiclePose` at 5 Hz; never controls the vehicles), started detached, log `log/rviz_terrain_20261001.log`;
  PIDs rviz2 3249092, adapter 3249088, mapper 3249090. Simulator still running.

## Step 6 — 2026-10-02: why t04 (0.5 m/s) failed its speed gate (offline, no simulator)
Two separate causes, both measured on `experiments/20261001_143705_s3_t04_capture`:
1. **Gate bug (the "0.6 reported").** `scripts/run_route_session.py` `check_run` keeps only reported speeds `> 0.5` m/s
   (written 2026-09-24 for 0.9 m/s drives, to drop start-up samples). At a 0.5 m/s target this throws away the lower
   half: median of all 51 printed speeds 0.54, of the 28 above 0.5 → **0.60** (the number in the gate). Ground speed by
   pose chord 0.467, along the track 0.482; `control.txt` speed column mean on the driving rows **0.484**. So the robot's
   speed is measured consistently; the gate's reference was biased.
2. **Real control problem: brake-mode limit cycle at low target speed.** With `--brake-kp 4` the PI (feed-forward 0.35)
   already drives the Husky above 0.55 m/s on smooth/flat ground → brake (negative throttle) → back to positive throttle,
   which is a **hard stop** on this vehicle (`docs/knowledge_base/simulator.md`). In t04 the throttle was negative on
   **46 %** of driving ticks, speed < 0.2 m/s on **17 %**; at N 37.5 (uphill rock) the Husky sat at throttle 0.85,
   0 m/s, rpm ≈ 260 for ≈ 3.5 s (t 33–37 s) before breaking free. At 0.9 m/s the brake never engages (the Husky tops out
   at 0.87–0.89), which is why F1–F3 and Step 2 T4 were clean.
   **Consequence:** 0.5 (and probably 0.7) m/s drives in brake mode measure controller stops, not terrain. t04 is kept
   but flagged `controller_limit_cycle`; it must not be used as a speed-loss label.

## Step 7 — 2026-10-02: simulator found hung
- `rae status`: PID 3237836 (standalone, RA01, up 10 h) alive but RPC 41451/41452 **closed**.
- Cause (`experiments/20261001_142804_sim_start/unreal.log` lines 4158–4243): at 18:51:44 UTC on 2026-10-01 the game window
  was destroyed (`RequestExit(0, UGameEngine::Tick.ViewportClosed)`), the engine logged "Exiting." but the process never
  terminated (state S, 3.9 GB RSS). The RViz launch (PID 3249072: `hercules_readonly` adapter + `terrain_mapper`; rviz2
  itself had closed) kept polling: 5782 "Request timed out" in `log/rviz_terrain_20261001.log`.

## Step 8 — 2026-10-02 ≈ 00:30 UTC: one command for Rural Australia + RViz (user request)
- Stopped the leftovers of Step 7: RViz launch PID 3249072 (SIGINT; adapter and mapper ended with it), hung simulator
  PID 3237836 (`rae sim stop`, SIGTERM, ended in 2 s).
- `tools/rae`: `rae sim australia [--no-rviz]` (= `rae sim start --ue 54 --map ra01 --rviz`), `--map ra01` shorthand,
  `--rviz` on `sim start`, and `rae rviz start|stop|status` (detached `ros2 launch terrain_geometry terrain.launch.py
  simulator:=true`, log `log/rviz_terrain_<stamp>.log`, stop by exact PID). `rae sim stop` also stops RViz.
  Docs: `docs/USER_GUIDE.md`, `tools/README.md`, `rae help`.
- **Verified:** `rae sim australia` → READY (`experiments/20261002_003214_sim_start/`, Husky resting at spawn; drone on the
  ground, −0.17 m AGL, the known RA01 take-off issue — captures lift it themselves) → RViz launch PID 3629441
  (`log/rviz_terrain_20261002_003328.log`); `/terrain/input_points` 5.0 Hz, `/terrain/costmap` 2.0 Hz, 0 timeouts.

## Step 9 — 2026-10-02: code fixes for Step 6 (offline, tested)
- `scripts/drive_control.py`: `gate_speed_floor` / `gate_reported_speed` (floor `min(0.5, 0.6 × target)`);
  `speed_command(min_throttle=None)`: brake mode keeps its 0.02 floor; brake off keeps 0 unless a floor is given.
- `scripts/run_route_session.py` `check_run` uses `gate_reported_speed` with the metadata's `target_speed_m_s`.
- `scripts/drive_straight_capture.py`: `--min-throttle`; metadata `min_throttle` and the floor in `brake_mode`.
  `scripts/tt_capture_run.py` passes `--min-throttle` through.
- Tests: `scripts/tests` **49 pass** (2 new: floor without brake; gate floor scaling).
- Re-check with the new gate: F1/F2/F3 **unchanged** (0.825/0.87, 0.826/0.86, 0.872/0.87, PASS); t04 0.467 vs **0.55**
  (was 0.6) → still FAIL, correctly (limit cycle). t04 stays flagged; its stored `check.json` is not rewritten.
- **Not yet verified:** that brake-off + floor 0.02 holds 0.5 / 0.7 m/s on this track. Needs two short calibration drives.

## Step 10 — 2026-10-02: low-speed calibration drives (user approved; RViz closed during the drives)
- **Question:** with the brake off and a throttle floor of 0.02, does the Husky hold 0.5 and 0.7 m/s on the uphill/flat
  lane without the stop-and-go of t04?
- **Design (fixed before driving):** seed-0 track rebuilt into `track_seed0_20261002/` and checked identical to
  `results/20260926_test_track/layout_objects.json` (else no drives). Two drives, lane E 8 south (as F1/F2):
  `s3_cal01` 0.5 m/s, `s3_cal02` 0.7 m/s; `--brake-kp 0 --min-throttle 0.02 --stuck-s 5 --front-hz 2 --lidar-hz 10`.
  Pass criteria: no tick with negative or exactly-zero throttle; < 2 % of driving ticks below 0.2 m/s; no stall; the gate
  speed check within ±10 %; mean speed per strip reported against the target (overspeed on smooth ground is possible
  without a brake and is recorded, not hidden).
- Script `calib.sh`, log `calib.log`.
- **Step 8 addendum (bug in the new command, fixed):** the first `rae rviz stop` left the adapter, mapper and rviz2
  running (`&` jobs ignore SIGINT; SIGTERM killed only the launch). Orphans stopped by exact PID (3629459/61/63).
  Fixed in `tools/rae` (`setsid -f`, orphan matching, INT → TERM → KILL); re-test: started, then stopped by SIGINT in
  1 s, nothing left. Knowledge base `tooling.md`.
- **Ran 2026-10-02 04:38–04:41 UTC** (`calib.sh`, `calib.log`): track rebuilt (2112 objects in 4 groups, identical to the
  record); `experiments/20261002_003856_s3_cal01_capture` (0.5) and `experiments/20261002_004032_s3_cal02_capture` (0.7),
  both gates PASS (ground/reported 0.617/0.63 and 0.734/0.78). Analysis `calib_analyze.py` → `calib_summary.json`
  (strip medians of the per-tick `control.txt` speed, N 14–43.5; t04, F1, F2 for comparison).

| Drive | Control | Throttle mean | Throttle < 0 | Speed < 0.2 | Mean speed | Rock / smooth / gravel median speed | Throttle median (rock / smooth / gravel) |
|---|---|---|---|---|---|---|---|
| t04 | PI 0.5, brake kp 4 | 0.21 | **45 %** | **17 %** | 0.48 | 0.46 / 0.58 / 0.55 | 0.74 / −0.11 / −0.01 |
| **cal01** | PI 0.5, brake off, floor 0.02 | 0.03 | 0 | 2.0 % | **0.62** | 0.60 / **0.82** / 0.48 | **0.02 / 0.02 / 0.02** |
| **cal02** | PI 0.7, brake off, floor 0.02 | 0.06 | 0 | 0.9 % | 0.75 | 0.86 / 0.83 / 0.66 | 0.10 / 0.02 / 0.02 |
| F2 | fixed throttle 0.55 | 0.55 | 0 | 3.2 % | 0.84 | 0.86 / 0.86 / 0.87 | 0.55 |
| F1 | PI 1.3 (saturated 0.85) | 0.85 | 0 | 3.7 % | 0.83 | 0.86 / 0.86 / 0.88 | 0.85 |

  (Speed < 0.2 includes the start acceleration; F1/F2 have 3–4 % from that alone. Medians here differ from the means
  quoted for F1/F2 in Step 3 because dips pull the means down.)
- **Finding 1 (fix works):** brake off + floor removes the stop-and-go: no negative or zero throttle, no stall, gate PASS.
- **Finding 2 (new, important): the target speed is NOT held at 0.5.** In cal01 the throttle sat on the 0.02 floor on
  every strip and the Husky still ran 0.82 m/s on the smooth uphill strip, 0.60 on rock, 0.48 on flat gravel. On smooth
  ground the speed is nearly independent of throttle: 0.82 (0.02) · 0.86 (0.55) · 0.86 (0.85). Throttle matters more on
  gravel (0.48 at 0.02 vs 0.87 at 0.55). So below ≈ 0.8 m/s the speed is set by the terrain, not by the controller: a
  "0.5 m/s drive" is really a minimum-throttle drive, and 0.5 vs 0.7 are not two clean speed levels.
- **Cause: not located.** `SkidVehiclePawn.cpp` sets a 400–500 N·m torque curve, MaxRPM 5700, automatic gears; the
  CPHusky Blueprint may override these and was not inspected. Recorded as a measured vehicle property.
- **Pass criteria (fixed beforehand):** cal01 PASS (2.0 % < 0.2 m/s, just under 2 %), cal02 PASS; but the criteria did not
  test speed tracking, and tracking fails at 0.5 (mean 0.62, smooth 0.82). Reported, not hidden.
- **Consequence for the Step 3 design (user decision):** (a) replace the 0.5/0.7 PI targets with fixed-throttle levels
  (e.g. 0.02, 0.1, 0.3, 0.55) and use the measured speed as the outcome; (b) keep PI targets and record them as
  "minimum throttle" drives; (c) brake mode (stop-and-go, rejected). Recommendation: (a).
- After the drives: drone follower restarted (`drone_follow.py --agl 10 --lead 4 --vmax 5 --duration 0`, PID 3638045,
  `log/drone_follow_*.log`), RViz reopened (`rae rviz start`, `log/rviz_terrain_20261002_004202.log`).

## Step 11 — 2026-10-02: correction to Step 10 (found at a second location)
Step 10's "below ≈ 0.8 m/s the speed is set by the terrain, not the throttle" and F1/F2's "top speed ≈ 0.87–0.89 m/s"
hold only for Region A's ≈ 0.9° uphill smooth strip with the Husky already moving. At the second location
(`results/20261002_second_location/WORKLOG.md` Step 9) throttle 0.55 gave 1.33 m/s on a 1.6° downhill smooth strip, and
throttle 0.02 from rest did not move the Husky. The Step 3 speed design must account for slope and for starting from rest.
