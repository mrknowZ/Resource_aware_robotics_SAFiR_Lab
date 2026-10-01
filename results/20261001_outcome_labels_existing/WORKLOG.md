# Work log — Step 1 of the trajectory-outcome plan: outcome labels from existing captures (2026-10-01)

Plan: `docs/plans/TRAJECTORY_OUTCOME_PLAN_2026-10-01.md` (Step 1), decision D-016. Offline only: no simulator, no robot.

## Step 1 — Inputs (fixed before computing)
- **Primary set, 22 drives:** the BEV captures of 2026-10-01 (`experiments/20261001_*_bev_tt_run*` = 14 on the
  training layout, seed 0; `experiments/20261001_*_bev_tth_run*` = 8 on the held-out layout, seed 1). Straight lanes
  N 13.5 → 44.5 (or back) on lanes E 5–11 m (corrected 2026-10-01: first written as "E 7–8 m" from two runs only), 0.9 m/s, PI throttle (kp 0.55, ki 0.3), all crossing the three 8 m strips
  (smooth, fine_gravel, coarse_rock) with 2 m gaps. All 22 passed the capture gates
  (`results/20261001_bev_vs_drone/captures_summary.txt`).
- **Drive-test set, 7 drives:** the final cost-map drive test of 2026-09-30 (`experiments/20260930_*_cmf_*`), layout
  `results/20260930_costmap_drive_test/track_rebuild2/` (seed 1 order: coarse_rock, fine_gravel, smooth): 4 straight
  (straight03 stalled in rock at t = 15.1 s, "no progress: 0.02 m in 3 s at throttle 0.85") and 3 planned detours.
- **Not used:** the earlier `cm_*` attempts of 2026-09-30 (path-following settings changed after them: margin, kp,
  look-ahead; `results/20260930_costmap_drive_test/WORKLOG.md`), and the 2026-09-26 positive-control captures (same
  track and speed; can be added later for more drives).
- **Real data:** not available locally. The session-1 battery, motor and command tables are in the private release
  `field-outdoor-s1-20260926`; `gh` is not set up. The real-energy check of Step 1 is **blocked** until it is downloaded.

## Step 2 — Definitions and decision rule (fixed before computing)
- **Windows:** consecutive 2.5 m windows of driven track distance (`check_capture.track_distance`), starting at motion
  start (track distance 0.05 m). Window times = first time the track distance reaches each boundary (linear between
  pose rows). Phases: first window `start` (from standstill), last complete window `end` (braking), others `cruise`;
  a stuck drive gets a final partial window `stall` that runs to the last pose; a finished drive's remainder ≥ 0.5 m
  is `tail`. **No speed gates**: slow and stalled windows are kept.
- **Per window:** v_real = window length / time; v_ref = metadata target speed; ΔV = v_ref − v_real; ratio = v_real /
  v_ref. Mz by `check_capture.segment_stats` (genuine IMU updates, 100 Hz, Welch, 1–15 Hz). Mω = mean of
  √(ωx² + ωy²) over the genuine IMU updates; peak of the same. Tilt: max |roll|, max |pitch| and their range
  (max − min) from the pose quaternions in the window (pose ≈ 5 Hz, so short peaks can be missed). Tracking error:
  distance of the pose to the reference (the planned lane line, or the waypoint polyline of a path drive).
  Surface: region (`analyze_drive_test.region_of`) at the window's start, middle and end; `boundary` when they differ.
- **Per drive:** driven length L, time T from motion start to the stop (to the last pose when stuck), nominal time
  L / v_ref, time lost = T − nominal; time lost in cruise windows only; completed or stuck.
- **Statistics:** per surface, mean over cruise windows; 95 % cluster bootstrap by drive (5000 resamples, seed 0);
  differences against smooth from the same resamples.
- **Decision rule for the plan's Step 1 check** (my thresholds, set before looking): speed loss "carries terrain
  signal" if the coarse_rock − smooth difference in mean speed ratio has a 95 % interval excluding 0 **and** is at
  least 0.05 (5 % of the reference speed); tilt "carries terrain signal" if the coarse_rock − smooth difference in
  roll or pitch range has an interval excluding 0 **and** is at least 1°. If neither holds, that is the finding, and
  Step 3 must add fixed-throttle drives and slopes (plan §4.3).
- **Sanity check:** window Mz must order smooth < fine_gravel < coarse_rock as in every earlier result; if not, the
  windowing or surface lookup is wrong.

## Step 3 — Code and tests
- `scripts/trajectory_outcomes.py` (new): windows, per-window and per-drive outcomes, cluster bootstrap by drive.
  Reuses `check_capture.segment_stats` / `track_distance` and `analyze_drive_test.region_of` (imported lazily, so the
  pure functions import without the AirSim module).
- `scripts/tests/test_trajectory_outcomes.py` (new): stall attributed to its window, constant-speed phases and times,
  stall window to the last pose, roll/pitch from quaternions, distance to a polyline, time lost of a slow stretch,
  bootstrap without spread on identical drives, surface labels. 8 passed (`/usr/bin/python3`, no plugins).

## Step 4 — First run (`run.sh`)
- BEV set: 22 drives, 286 windows; drive-test set: 7 drives, 95 windows. Every drive's length and time printed as expected
  (BEV 31.1–31.5 m in 33.6–36.7 s; straight03 stuck at 8.4 m after 17.7 s).
- Pooled per-surface result (`bev/OUTCOMES.md`): speed ratio smooth 1.107, gravel 0.964, rock 0.954; rock − smooth
  −0.153 [−0.209, −0.098]. Tilt: pitch range +5.40° [+4.47, +6.33], roll range +4.54° [+3.73, +5.36] (rock − smooth).
  Mz 0.012 / 0.80 / 1.76: sanity check passed.
- **By the pre-set rule both pass. But the speed contrast is "smooth faster than the reference", not "rock slower"**:
  treated as suspicious and investigated before reporting (AGENTS.md integrity rule 2).

## Step 5 — Diagnosis of the speed contrast (decided after seeing step 4)
- Odd runs (northbound) ran 1.02–1.07× the reference over the whole drive, even runs (southbound) 0.95–0.97×.
- `breakdown.py`: the overspeed is only in smooth windows after gravel on northbound drives (1.247 ± 0.086, both
  layouts); southbound smooth 0.958–0.974; gravel and rock on the same stretch northbound 0.96–0.98.
- Signed pitch per strip and direction (pose): ≈ −2° offset in both directions plus a descent of ≈ 1.4–1.8° northward
  over N 25–43, ≈ 0° over N 15–23; pose height drops ≈ 0.45 m from N 19 to N 39.
- Code: `drive_straight_capture.py` lines 273/275 clip throttle at ≥ 0 and set brake 0 while driving, so downhill on
  smooth ground the controller can only coast. Throttle is not logged, so this cause is inferred, not measured.
- `by_direction.py`: within the uphill (southbound) drives, rock − smooth speed ratio −0.022 [−0.042, −0.005]: real but
  **below the 5 % rule**; gravel −0.007 [−0.016, +0.001]. Tilt differences hold in both directions.

## Step 6 — Exploratory speed-dip labels (added after seeing the speed plot)
- `outcomes_summary.png` panel A showed short dips below 0.6 m/s in rock while window means stayed ≈ 0.96. Added per
  window `v_min_1s` and `v_sd_1s` (1 s moving-average ground speed; `moving_speed`, test added: 9 passed) and re-ran.
- Uphill: lowest 1 s speed rock 0.780 vs smooth 0.856 m/s (−0.075 [−0.119, −0.045]); sd 0.036 vs 0.009 (+0.028
  [+0.020, +0.039]). Marked exploratory in RESULTS.md.

## Step 7 — Outcome of the Step 1 check and next actions
- Tilt carries terrain signal (rule passed). Mean speed loss carries little with this controller (rule not passed once
  the artifact is removed); stalls and dips carry more. The real-energy check stays **blocked** (release download).
- Next (plan Step 2): brake in the simulated speed controller; log reference, throttle, steering, brake and collisions
  per control step; keep stalled drives; LiDAR test. Knowledge base: `docs/knowledge_base/capture.md` (overspeed entry).
