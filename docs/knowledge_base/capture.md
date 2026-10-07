# Capture (drone, driving, placement, logging)

### Drone orbits at 35–45° tilt under station-keeping
- **Cause:** a stream of per-tick velocity commands (20 Hz) destabilises SimpleFlight here.
- **Fix:** glide mode — one smooth `moveToPositionAsync` every 2 s (`--drone-update-s 2.0 --drone-vmax 2.0` in `scripts/drive_straight_capture.py`). Tilt p95 now 3–8°.
- **Also:** never run two followers at once (check the real python PID, not the launcher's).

### `takeoffAsync` does nothing on this map
- **Fix:** lift with a move command; `Rig.ensure_airborne()` retries, then places the drone at altitude and hovers.

### Drone on the ground at capture start (SW2, SW4) passed the gates
- **Cause:** "Husky in frame" checks horizontal distance only.
- **Fix:** gate "drone at 7–13 m AGL in ≥ 90% of frames" (`check_run` in `scripts/run_route_session.py`); importer skips frames outside 7–13 m (`--drone-height-band`).
- **SW4:** climbing drone passed ~1 m from the Husky; Husky IMU 46 m/s² jolt → run excluded.

### Circling between runs
- **Cause:** driven transfers — throttle arcs on a ~6 m radius; pivots were checked for "stuck" by distance only; pivot while rolling left runs 54–62° off heading.
- **Fix:** `--placement teleport` (simulation only) — no transfers at all. If driving is ever needed: pivot at zero throttle from standstill (~7°/s), count yaw as progress, verify heading before capturing.

### IMU logger exits before the run
- **Cause 1:** its pose self-check (two RPC reads, 1e-6 m tolerance) fails on a moving vehicle.
- **Cause 2:** its "ready" line block-buffered through the pipe.
- **Fix:** driver waits for the logger's ready line before moving; logger run with `python -u`.

### Speed wanders ±20%
- **Fix:** integral term `--throttle-ki 0.3`; 6 m run-up before the route line.

### Median-strip berm traps the Husky
- Depth shows it < 0.4 m, but the Husky high-centres (roll 15°, pitch 12°). No routes along it; berm is a no-go zone for transfers.

### Planner treats slopes as obstacles
- **Fix:** `--ground local` (morphological opening) in `scripts/plan_routes_from_topview.py`.

### Hand-placed routes clip obstacles
- **Fix:** `scripts/search_routes.py` — samples 30,000 lines, keeps the clearest, non-overlapping ones.

### Route tools (in order)
`scripts/survey_topview.py` → `scripts/plan_routes_from_topview.py --ground local` →
`scripts/search_routes.py` → `scripts/run_route_session.py --placement teleport`.

### IMU logger aborted on UE 5.4: "pose source mismatch … 0.000002 m" (2026-09-24)
- **Cause:** the startup check compares `getCarState().kinematics_estimated` with `simGetVehiclePose` in two sequential calls; a physics tick between them moved the settling Husky 2e-6 m, above the old 1e-6 m tolerance.
- **Fix:** `scripts/imu_logger.py --pose-tolerance-m` default 1e-3 m. Corrupted kinematics are metres off, so they are still caught.

### Ground-speed gate read 0.25 m/s for a 0.9 m/s drive on UE 5.4 (2026-09-24)
- **Cause:** `check_run` treated any pose change as motion; on 5.4 a parked Husky shifts ~1e-6 m per sample, so parked rows after the drive entered the speed average.
- **Fix:** only steps > 1 mm count as motion (`scripts/run_route_session.py`). Evidence: 0.251 → 0.91 m/s against 0.88 reported.

### Drone now goes on station automatically at capture start (2026-09-24)
- **Request:** tests should start with the drone already following; no separate drone step.
- **Change:** `drive_straight_capture.py` flies the drone to its station (lead along the route heading, commanded AGL, camera yaw = route heading) and waits until it is within 1 m, < 0.2 m/s and < 3° tilt for 2 s before logging anything; aborts with nothing captured after `--settle-timeout` (60 s).
- **Evidence:** Rural Australia at 20 m AGL: on station in 4.0 s (0.56 m, tilt 0.2°); Husky in 12/12 frames with a ±11.55 m footprint.
- **Higher drone ("bigger perspective"):** `--hover-agl 20` doubles the footprint (±11.5 m) at 18 mm/px (a 5 m patch is still ~277 px). The drone-height gate in `check_run` and the importer band in `build_route_dataset.py` now follow each capture's `hover_agl_m` (±30 %; unchanged 7–13 m at 10 m).

### IMU logger lost a whole run when Play was stopped (2026-09-24)
- **What:** `imu_rows=0` although the drive completed; the logger was still running 75 s later.
- **Why:** the logger kept everything in memory, wrote only after the full `--duration` (44 s for a 14 s drive), and its RPC client used the default 3600 s timeout — when the user stopped Play during the parked tail, a call hung and the write was never reached.
- **Fix:** `imu_logger.py`: 5 s RPC timeout; stop after 3 s without a reply; always write what was recorded (`try/finally`); stop cleanly on SIGTERM. `drive_straight_capture.py` sends SIGTERM 2 s after the drive ends.
- **Evidence:** offline fake-client test — normal 1421 rows; simulator dying → stops after 3 s and writes 950; SIGTERM → stops at once and writes 950. Live re-test pending. Failed run kept as `experiments/20260924_165818_ra03_test02_agl20_INVALID_no_imu_capture/`.
- **Settle rule tuned (2026-09-24):** hover drift at 20 m AGL sat at 0.21 m/s, just above the first 0.2 m/s limit, so a run aborted after 60 s. Limit is now 0.35 m/s (then on station in 1.5 s). An aborted start removes its own empty capture folders.
- **`survey_topview.py` does not take off:** with the drone on the ground it "surveys" from 0.2 m. Run `Rig.ensure_airborne` first (bad 0.2 m survey output was deleted, it held only a ground-level image).

### Test-track pitfalls (2026-09-26, positive control)
- **IMU `time_stamp` changes on every RPC read:** counting distinct time stamps gave 387 "updates"/s for a parked
  Husky. Count genuine updates as reads where any acceleration/gyro value changed (as `check_capture.py` does): 78.6/s.
  Fixed in `scripts/build_test_track.py` (`imu_rate`) before any result used it.
- **Drone ignored a 2.7 m move** (`tt_probe.py photo` from E 8.3 to E 11 at 20 m): the photos duplicated the
  previous position. Always read the drone position from the photo's JSON; 3 duplicate frames were excluded
  (`results/20260926_test_track/frames/_excluded_drone_did_not_move/`).
- **Lateral drift in rock strips:** the capture holds heading, not the lane; rocks push the Husky ~1 m sideways over
  31 m (run01: E 8.0 -> 9.0). `route.json` records actual start/end; strips are 12 m wide so runs stay inside.
- **`rae check` printed the wrong Welch setting:** the segment table header said "Welch Hann 128" while
  `check_capture.py` computes with the label default (`welch_psd`, periodic Hann, nperseg = min(256, n), 50 %),
  as its own `segments_method` in check JSON records. Fixed the printed text only (2026-09-26); numbers unchanged.

### The speed gate measured straight-line distance; curved path drives would always fail it (2026-10-01)
- **What happened:** adding path following (`drive_straight_capture.py --waypoints`) for the cost-map drive test.
- **Why:** `run_route_session.check_run` computed ground speed as the chord (first to last pose) over time. For the
  planned path (42 m long, 33.5 m start-to-end) that reads ~0.71 m/s against 0.9 reported, beyond the 10 % gate.
- **How found:** reading `check_run` before the first path drive.
- **Fix:** path drives (`drive_mode` `waypoints_pure_pursuit_no_lidar`) use the distance along the driven track;
  straight drives keep the chord, so earlier gate values are unchanged (`tth_run01` still 0.931 m/s).
- **Evidence:** `results/20260930_costmap_drive_test/WORKLOG.md` step 7. **Still to verify on the first real path drive.**

### `Rig.place` fails for a start heading of 90° on the held-out track; drone stalls 2.7 m short (2026-10-01)
- **What happened:** every placement for the planned path (start E 9.1 / N 11.6, heading 90°) failed with "no stable ground
  under the drone at the destination"; the same start with heading 0° worked every time.
- **Why (observed, root cause unknown):** `Rig.place` sends the drone to a station 4 m ahead of the start in the heading
  direction and needs it within 1.5 m. Printed every second: the drone passes the station, then **settles 2.71 m short**
  and stays, so the ground is never read. Possibly the move controller with the 90° yaw.
- **Workaround (2026-10-01 drive test):** place with heading 0°, then `rae husky turn 90`, then `tt_capture_run.py --no-place`.
- **Fixed 2026-10-01:** `Rig.place` re-sends the drone move (with yaw 0) every 8 s while the drone is not within 1.5 m of
  its station. Re-sending at the same yaw did not help; the stall also happened once at heading 0 (2.0 m short). Tested:
  heading 90° ×3 and 0° ×2 all placed (`results/20261001_bev_vs_drone/WORKLOG.md` step 2).
- **Evidence:** `results/20260930_costmap_drive_test/WORKLOG.md` step 14; `drives.log`.

### Path following: steering gain 0.9 is too weak for bends at 0.9 m/s (2026-10-01)
- **What happened:** with the straight-drive gain (0.9) and a 2 m look-ahead the Husky swung up to 2.4 m (once 18.7 m) off
  a curved path and once got stuck on fallen logs beside it. An offline unicycle model had predicted 0.28 m.
- **Why:** the Husky turns more slowly than the model; heading errors reached 57°.
- **Fix:** `--steer-kp 3.0 --lookahead 3.0` (tuning drives: kp 2.0 → mean 0.56 m off the line, kp 3.0 → 0.32 m, max 0.98 m),
  plus a 2.5 m obstacle margin in planning. Use the same settings for every path in a comparison.
- **Evidence:** `results/20260930_costmap_drive_test/WORKLOG.md` steps 15–16, `tune.log`.

### Simulated drive overspeeds on smooth downhill ground: the speed controller never brakes (2026-10-01, partly fixed)
- **What happened:** in the 22 BEV drives, smooth-ground windows on northbound drives ran at 1.10–1.25× the 0.9 m/s
  reference, while gravel and rock on the same stretch, and smooth ground southbound, ran at 0.95–0.98×. Pooled, this
  looked like "rock is 15 % slower than smooth", a terrain effect it is not.
- **Why:** the RA01 test-track lane descends ≈ 1.5° northward over N 25–43, and `scripts/drive_straight_capture.py`
  clips throttle at ≥ 0 (line 273) and holds the brake at 0 while driving (line 275), so downhill it can only coast; on
  low-resistance smooth ground gravity wins. Throttle is not logged, so the cause is inferred, not measured.
- **How found:** per-surface speed outcomes (`scripts/trajectory_outcomes.py`) split by direction and by the preceding
  surface (`breakdown.py`), and the robot's signed pitch per strip.
- **Measured in Step 2 (T1):** throttle 0.05 on the smooth downhill while the robot ran at 1.08 m/s (peak 1.30): the
  diagnosis holds. A small positive throttle keeps the drive engaged; exact-zero ticks cause the hard dips.
- **Partial fix:** `--brake-kp 4` (negative throttle; `drive_control.speed_command`) holds the mean speed (smooth 1.035×
  instead of 1.224× the reference) but through jolts, because the HERCULES Husky has no gradual brake (`simulator.md`).
  Default (`--brake-kp 0`) is unchanged. Until a real brake exists, split speed and time results by direction and flag
  downhill windows. Vibration labels are unaffected except that northbound smooth samples were driven faster.
- **Logging added:** `Husky1/control.txt` per control tick (reference, throttle, brake, steering, speed, collisions).
- **Evidence:** `results/20261001_outcome_labels_existing/RESULTS.md` (diagnosis section), `BREAKDOWN.md`,
  `by_direction.json`, `outcomes_summary.png` panels A–B; `results/20261001_step2_brake_logging/RESULTS.md`.

### Speed gate: a fixed 0.5 m/s floor biased the reference at a 0.5 m/s target (2026-10-02)
- **What happened:** Step 3 drive t04 (0.5 m/s) failed "speed 0.467 vs 0.6".
- **Why:** `check_run` (`scripts/run_route_session.py`) kept only printed speeds `> 0.5` (written for 0.9 m/s drives to drop
  start-up samples); at a 0.5 m/s target it dropped the lower half (median of all 0.54, of those above 0.5: 0.60).
- **Fix:** floor = `min(0.5, 0.6 × target)` (`scripts/drive_control.py` `gate_reported_speed`, tested). Identical results
  on F1–F3 (0.9 m/s); t04 still fails (0.467 vs 0.55) — correctly, because of the next entry.

### Brake mode at low target speed: a limit cycle of hard stops (2026-10-02)
- **What happened:** in t04 (0.5 m/s, `--brake-kp 4`) the throttle was negative on 46 % of driving ticks and the speed
  < 0.2 m/s on 17 %; on uphill rock the Husky sat at throttle 0.85, 0 m/s for ≈ 3.5 s.
- **Why:** the PI's feed-forward (0.35) alone drives the Husky above 0.55 m/s on smooth/flat ground → brake (negative
  throttle) → back to positive throttle = hard stop (`simulator.md`, no gradual brake) → full throttle from rest. At
  0.9 m/s the brake never engages (top speed 0.87–0.89), so 0.9 m/s drives are clean.
- **Fix (code; not yet verified in the simulator):** for uphill/flat drives, brake off with a throttle floor:
  `drive_straight_capture.py --min-throttle 0.02` (never exactly 0, never negative). Whether the Husky can hold
  0.5/0.7 m/s that way must be measured before the 0.5/0.7 m/s drives are run.
- **Evidence:** `results/20261001_step3_outcome_drives/WORKLOG.md` Step 6; `experiments/20261001_143705_s3_t04_capture/Husky1/control.txt`.

### A second test location loses more dataset windows to the motion gates (2026-10-02)
- On Track C (steeper 3°, bumpier σ 0.35 m ground) the same builder settings as the Region A held-out set gave 84
  samples from 7 runs (6–16 per run; acceptance FAILED: one run < 10) vs 142 (17–22 per run). Rejections "speed
  variation exceeds window assumption" 34 vs 2, "invalid motion inside label window" 47 vs 31. The gates were not
  relaxed; the medians per strip were still usable for scoring. Expect this on rough or sloped real ground too.
- Evidence: `datasets/20261002_second_location_trackC_wingates/dataset/dataset.json` (`rejected`),
  `results/20261002_second_location/WORKLOG.md` Step 4.

### Captures refused to start: "drone did not settle on station" (2026-10-02, fixed)
- **What happened:** 5 captures at the second test location captured nothing: the drone stopped 1.0–1.2 m from its
  station and stayed there for the 60 s settle window (all three planned drives' first attempts, two truth drives).
- **Why:** `drive_straight_capture.py` sent one `moveToPositionAsync` to the station and only watched; the drone often
  stops just short and `moveToPositionAsync` ignores short moves (the same behaviour `Rig.place` already handled).
- **Fix:** after 6 s, while ≥ 0.5 m off and not calm, 1 s velocity commands toward the station.
- **Evidence:** the failing case passed at once (`experiments/20261002_014523_cmc_verify07_capture`, on station in
  9.5 s); at the third location **0 retries in 14 captures** (8 truth + 6 drive-test) vs 5 in 14 before the fix
  (`results/20261002_third_location/WORKLOG.md`).

### Captures fail "imu genuine updates 28/s" when another job trains on the GPU (2026-10-02)
- **What happened:** paper-completion W1, Track D: runs 1–5 drove at 70–79 genuine IMU updates/s; runs 6–8 drove the
  full lane but failed the gate at 27.5–29.6/s. Parked rate later fell to 0.8–33/s.
- **Why:** the Husky IMU updates once per rendered frame (`WHAT_WHY_HOW_2026-09-24.md`), so anything that slows Unreal's
  rendering lowers the IMU rate. Another agent's ResNet18 training (`pilot.py`, then `paper_protocol_cv.py` and
  `blur_ablation.py`, ~12.6 GB each, GPU 98–99 %) started at 07:20:15 UTC; run 6 started at 07:20:07.
- **How found:** gate output in `results/20261002_paper_completion/captures/run_captures_D.log`; `nvidia-smi` compute
  apps and start times; parked rate measured with getter calls only: 34.4/s contended, 82.6/s once the pilot ended.
- **Fix (operational):** never drive while GPU training runs. The W1 loop
  (`results/20261002_paper_completion/captures/run_captures.sh`) checks the parked rate with
  `captures/imu_rate_probe.py` (>= 55/s) before each drive and waits otherwise. Runs that already drove under
  contention are kept with their gate FAIL, not retried. Multi-agent sessions: schedule GPU training and simulator
  captures so they do not overlap (`docs/agents/MULTI_AGENT_PLAYBOOK.md`: one simulator driver is not enough; the GPU
  is shared too).
- **Evidence:** `experiments/20261002_032037_pcD_run06_capture`, `..._032152_pcD_run07_...`, `..._032307_pcD_run08_...`
  (check.json, FAIL imu 28.6/27.5/29.6 /s) vs `..._031921_pcD_run05_capture` (PASS 73.1/s);
  `results/20261002_paper_completion/WORKLOG.md` section W1.

### A render-rate wait can never pass when the frame rate is capped below it (2026-10-06)

- **What happened:** power-validation session 2 sat for 26 minutes in "waiting for render rate" at the T7 step.
  Nothing was driven.
- **Why:** the wrappers wait for ≥ 45 genuine IMU updates/s before each drive. T7 sets `t.MaxFPS 40`, which caps the
  IMU near 40/s, so the condition can never be true.
- **How it was found:** the session log showed the probe at 40.2/s every 6 minutes, and no capture process.
- **Fix:** the wait threshold is `RENDER_MIN` (default 45) in `results/20261003_power_model/validation/common.sh`;
  the T7 block sets 35. Any wait gate must be reachable under every condition the session sets.

### Wheel-energy log written in the control loop misses the 20 Hz gate; log it from its own process (2026-10-06)

- **What happened:** all 55 power-validation captures failed the pre-registered gate: 16.5 genuine rows/s (< 20) and
  0.3 s gaps (> 0.25 s).
- **Why:** `drive_straight_capture.py` wrote one wheel-energy row per control tick, and each drone image request
  (`simGetImages`) blocks that loop for about 0.3 s.
- **How it was found:** the analysis exclusion list, then `wheel_energy.txt` time steps (median 0.051 s, max 0.309 s).
- **Fix:** `scripts/wheel_energy_logger.py` runs as its own process, like `imu_logger.py`. It polls `getCarState` at
  40 Hz, writes new plugin samples only, and uses the same row writer and clock origin. `drive_straight_capture.py
  --log-wheel-energy` starts it. Live test `experiments/20261006_042204_pv_logtest_01_capture`: 40.0 rows/s, max gap
  0.033 s, gate passed.

### "logger did not start" at random: select() + readline() loses lines that arrive together (2026-10-06)

- **What happened:** 7 of 58 re-run captures failed twice with "wheel-energy logger did not start: Connected!", and
  earlier the same happened with the IMU logger. The logger had clearly connected.
- **Why:** `drive_straight_capture.py` waited for the ready line with `select()` on the pipe, then `readline()`.
  When "Connected!", the version line and the ready line arrive in one burst, `readline()` returns only the first
  and keeps the rest in Python's buffer. `select()` then waits on the file descriptor for data that never comes, and
  the wait times out after 20 s. Whether it happens depends on timing, so it is random; more logger processes make it
  more frequent.
- **How it was found:** the failure messages showed the logger's own "Connected!" lines. An offline fake logger that
  prints three lines at once reproduces the timeout every time.
- **Fix:** `wait_ready()` in `drive_straight_capture.py` reads the pipe with `os.read()` (unbuffered) and waits for the
  marker. The offline test gives ready in 0.01 s; the old code timed out.

### Fresh seed-4 slow routes trip the legacy speed-consistency gate (2026-10-07)

- **What happened:** the first two real simulator captures of the frozen seed-4 time/area set were retained, but
  `check.json` flagged `speed 0.586 vs 0.71` and `speed 0.635 vs 0.83` respectively. Both had 39–43 camera frames,
  50.8–51.2 genuine IMU updates/s, and recorded LiDAR scans. These gate failures prevent a strict PASS under
  `results/20261007_time_area_gate/PREREGISTRATION.md` even though the drives completed.
- **Why:** `check_run()` compares whole-route displacement/time with the median of printed instantaneous speeds after
  discarding readings at or below `0.6 × target` (0.3 and 0.36 m/s here). Rough terrain makes the drives stop and go,
  so that filtered median is higher than the route average. The unfiltered printed means were 0.626 and 0.651 m/s,
  much closer to the measured ground speeds. This explains the diagnostic mismatch; it does not retroactively pass
  the registered gate or prove there is no other timing error.
- **How found:** inspected the two capture `check.json` files, `capture_stdout.txt` speed series, and
  `scripts/run_route_session.py:check_run` with `scripts/drive_control.py:gate_reported_speed` while the remaining
  frozen drives were still running.
- **Fix/status:** preserved the captures and the unchanged capture checker. The completed 30-drive set has eight
  capture-gate failures, and its strict verdict is FAIL (`results/20261007_time_area_gate/RESULTS.md`). Any revised
  consistency statistic needs a separately registered experiment.
- **Evidence:** `experiments/20261006_222129_ta_s4_l01_v05_01_capture/check.json`,
  `experiments/20261006_222312_ta_s4_l02_v06_01_capture/check.json`,
  `results/20261007_time_area_gate/drive_set_go.log`.
