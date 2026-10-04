# E5 — stabilised (gimballed) drone camera: does the drone view catch up with the front camera? (2026-10-03)

Folder: `results/20261003_gimbal_experiment/` (captures in `experiments/20261003_*_pg{A,C,D}_run*`). SIMULATION ONLY.
Follows `results/20261002_paper_completion/FINAL_REPORT.md`: the uncorrected drone view lost to the front camera
(Table I inverted); cause = body-fixed drone camera (no gimbal); post-hoc tilt registration closed part of the gap.

## Design — fixed before any gimballed capture (written ≈ 21:10 UTC)
- **Why a software gimbal:** this Cosys-AirSim build parses a `Gimbal` settings block but never applies it
  (`PIPCamera.cpp:164` sets `gimbal_stabilization_ = 0`; nothing copies the setting) — a settings change would silently
  do nothing; rebuilding the plugin is risky. Instead `drive_straight_capture.py --gimbal`: immediately before every
  drone image, read the drone attitude and set camera "3"'s RELATIVE orientation (`simSetCameraPose`) so that its WORLD
  orientation is nadir with the drone's yaw — what a 2-axis gimbal does. The camera's world pose is read back after
  each image and logged (`Drone1/camera_pose.txt`) to measure the residual tilt.
- **Captures:** Locations A, C, D, the same tracks (rebuilt from their records), lanes, speeds, drone 20 m and front
  camera 2 Hz as W1's `run_captures.sh` (8 drives each), only `--gimbal` added. GPU_HOLD during captures.
- **Datasets:** W2/W5's recipe unchanged (1.5 m patches, 0.3 m, multi-view, 2 s window), drone projection `level`
  (with a gimbal the level/nadir model is the physically correct one; the tilt model would double-correct).
- **Evaluation:** paper protocol P (pooled A/C/D, 5-fold) and strict S (leave-one-location-out), Mz and Momega,
  ResNet18 / DINOv2 / DINOv3, seeds 0 1 2, 100 epochs — identical to the 2026-10-02 runs. Drone and front from the
  SAME new captures, paired on identical patches.

## Pre-registered predictions (scored unedited, whatever happens)
- **G1 (the gimbal works):** median residual camera tilt from nadir < 0.5° and p95 < 1.5° over all drone images
  (uncorrected camera: drone tilt median ≈ 1–2°, frames > 3° common).
- **G2 (registration):** bumper check (`drone_tilt_registration_check.py`, level projection) p95 error ≤ 1.4 m at every
  location (old level ≈ 2.2–2.6 m; tilt-corrected ≈ 1.1–1.4 m), and the error no longer tracks drone tilt
  (regression slope of error on the tilt-predicted shift < 0.3; it was 0.74–1.38 without gimbal).
- **G3 (Table I):** with the gimballed drone view, UAV vs UGV moves toward the paper compared with the uncorrected
  drone of 2026-10-02: under P pooled, the ResNet18 front advantage on Mz is < 18 % (old uncorrected 26 %, post-hoc
  tilt-corrected 18 %); under S, no model has a reliable front-camera advantage on Mz or Momega.
  If G1 fails, G2/G3 are not interpreted (the gimbal did not work).

## Steps
- ≈ 21:05 UTC: pushed 17 commits (origin/main = bea70fa). Code: `scripts/gimbal.py` (+ `scripts/tests/test_gimbal.py`, 3
  pass), `drive_straight_capture.py --gimbal` (camera pose set before each image, world pose logged after it in
  `Drone1/camera_pose.txt`, camera reset to the body-fixed mount at the end, `metadata.json` `drone_camera` /
  `gimbal_tilt_deg`), `tt_capture_run.py --gimbal` pass-through. Default (no flag) unchanged.
- 21:14 UTC: simulator started (`run_australia_simulation.sh sim`, PASS); GPU_HOLD set. **Live gimbal test** (drone
  forced to 6–17° tilt by 6 m/s velocity reversals): body-fixed camera 5.7–15.7° from nadir; **gimbal 0.47–0.93°**
  (≈ 7 % of the drone tilt: attitude changes between reading it and rendering). Camera reset → 0.00° with the drone
  level. G1 expected to pass at normal capture tilts (1–3° → ≈ 0.1–0.2°).
- 21:17 UTC: Location D captures started (`run_captures.sh D`, log `run_captures_D.log`). (Times above corrected from file timestamps; local = UTC−4.)
- 21:17–21:22 UTC: **pilot (gimbal v1, unpaused)** pgD_run01/02 → renamed `experiments/20261003_*_pgD_run0{1,2}_PILOT_gimbal_v1_unpaused`,
  log `run_captures_D_PILOT_v1.log`; NOT used. Run01 PASS but camera tilt (read back after the image) median 0.48°,
  p95 4.3°, max 4.5° while the drone tilted 0.04–7.8° — larger than the drone tilt in several frames: the drone's
  attitude changes within the tens of ms between reading it and rendering (station keeping updates velocity at 20 Hz).
- **Fix (gimbal v2, before any E5 data):** pause the simulator for each photo (`simPause`): read attitude, set camera,
  render, read camera pose, resume (always resumed, `finally`). Live stress test (drone forced to 6–14°): camera
  0.00–0.13° from nadir, attitude unchanged during the pause, 0.26 s per photo. Simulator clock stops during the pause,
  so the sensor time stamps have no gap. Predictions G1–G3 unchanged.
- 21:22–21:27 UTC: **gimbal v2 (paused) REJECTED.** pgD_run01 FAILED the speed gate (0.669 vs 0.87): simulator time
  stamps keep running while `simPause` freezes physics, so every photo put a 0.26 s frozen stretch into the pose/IMU
  logs (sim-time speed 0.667 m/s; the car's own speed 0.87). My assumption "the simulator clock stops" was wrong.
  pgD_run01/02 renamed `*_PILOT_gimbal_v2_paused_INVALID`; not used. Knowledge base entry added.
- **Measurement corrected (before any E5 data):** each `ImageResponse` carries the camera pose at render time. Live
  test: body-fixed camera → response tilt = drone tilt read just before (10.37 vs 10.4°, all 8 frames); unpaused gimbal
  → **0.00–0.03°** at 8–12° drone tilt, while a readback ~250 ms later (after image encoding) showed 0.55–0.84°. So
  gimbal v1 was right; only the v1 pilot's measurement (readback after the image) was stale. Final code: v1 (no pause)
  + render-time pose from the response in `camera_pose.txt`. **G1 is measured with this render-time pose** (the
  design's "camera's world pose read back after each image" is replaced by the more direct render-time pose; threshold
  unchanged). G2 (bumper, image-based) remains the independent check.
- 21:29 UTC: gimbal v1 final, pgD_run01 PASS, render-time camera tilt median 0.009°, p95 0.22°, max 0.28° (drone up to 8.4°). D continuing; `run_all.sh` then records C and A.

## Parallel agents (started 21:38 UTC at the user's request)
Main session owns the simulator (capture script running). Agents: no simulator access, no commits, no GPU while
`results/20261002_paper_completion/GPU_HOLD` exists, each writes only in its own folder and logs its steps there.
- **E5-builder** (data-builder): datasets A/C/D + merge after the captures; G1/G2 checks → `datasets/`, `registration/`.
- **Gimbal-reviewer** (code-reviewer, read-only): gimbal code + 2026-10-02 cost-map/planner changes.
- **Blur-investigator** (evaluator): why blur helps (Fig. 4) → `results/20261003_blur_investigation/`.
- **Shadow-analyst** (general-purpose, CPU): shadow false positives on the field E maps → `results/20261002_paper_completion/e4_fig5/shadow_analysis/`.
- **Paper-outliner** (docs-writer): paper outline with claims ↔ evidence → `docs/paper/`.
- 21:38 UTC: **Location D done: 8/8 PASS** (pgD_run05 retried once: 'IMU logger did not start' before driving — same transient as W1's 2026-10-02 note; nothing driven). C started (track C rebuild identical).
- 21:5x UTC: **Code review** (Gimbal-reviewer; full text `REVIEW_gimbal.md`): nothing blocks using the gimballed
  captures/datasets; maths, frames, relative-pose semantics and render-time pose verified against the plugin source.
  **Correction to the design's "Why" (line 8 above, left unedited as pre-registered text): the plugin DOES apply a
  `Gimbal` settings block** (`PIPCamera::setupCameraFromSettings`, PIPCamera.cpp:585; my search only saw the BeginPlay
  default at :164). The software gimbal remains valid (it is measured per image) but my stated reason was wrong.
  Declared differences from W1 (finding M2): (a) pre-drive IMU-rate probe threshold 45/s instead of 55/s (observed
  E5 D drive rates 72–80/s, W1 D 59–79/s — no practical effect); (b) E5 Location D has 8 lanes incl. −290 east, which
  the 2026-10-02 D_r7 set lacks (its pcD_run03 stalled) → D results reported with and without pgD_run03.
  Finding M3: the 2026-10-02 tilt-corrected sets used the `husky_track` ground model; E5's standard build uses the flat
  plane → E5-builder also builds a level + husky_track variant for that comparison. Comparison with the UNcorrected
  2026-10-02 sets (level + plane) is clean. M1 (camera can stay in a gimbal pose after a killed capture; default-mode
  metadata does not check) → fix after the E5 recordings (no code edits to the capture script while it runs).
  Empty aborted folder renamed `20261003_173252_pgD_run05_INVALID_imu_logger_did_not_start_capture` (L5).
- 21:50 UTC: **Location C done: 8/8 PASS, no retries**; A started (track A rebuild identical).
- 22:02 UTC 2026-10-03: **Location A done: 7/8 PASS** — pgA_run03 (lane E 7 north) stuck in the rock strip
  (0.06 m in 3 s at throttle 0.85, t = 27.5 s): a real outcome (W1 had the same kind of stall), kept as FAIL, not
  retried (the script retries only when nothing was driven). **E5 captures: D 8, C 8, A 7 = 23 valid.**
- 22:0x UTC: the account's usage limit stopped E5-builder (variant script `build_datasets_htrack.sh` written; no
  dataset built), Blur-investigator and Power-validation-designer mid-task. Resumed 2026-10-04 05:45 UTC.
  GPU_HOLD removed (no recording running).
