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

## E5-builder (data-builder agent), 2026-10-03 21:40 UTC – 2026-10-04 ≈ 06:30 UTC
No simulator access, no GPU, no commits. Outputs: `datasets/` (README.md = per-dataset table), `registration/`.
1. Read AGENTS.md, CODEBASE_MAP, data_pipeline KB, this design. Wrote read-only analysis scripts before any data:
   `registration/g1_camera_tilt.py` (G1, same capture selector as build_datasets.sh), `registration/g2_registration.py`
   (G2; same detector-failure rule and slope definition as 2026-10-02 `aggregate_tiltcheck.py`; it reproduces the
   2026-10-02 validation_table.md level numbers and slopes exactly), `datasets/dataset_stats.py` (profiles),
   `datasets/darkest_tiles.py` (montage of darkest tiles).
2. Polled `run_all.log`. The usage limit stopped me at 22:0x. Resumed 2026-10-04 05:42 UTC after "ALL LOCATIONS DONE
   22:02:33". New track layouts are identical to the 2026-10-02 layouts (all keys).
3. `build_datasets.sh D`, `C` and `A` (logs `datasets/build_{D,C,A}.log`, exit 0) and `merge` (`build_merge.log`).
   Selector skipped `..._pgD_run05_INVALID_imu_logger_did_not_start_capture` (no check.json) and pgA_run03 (gate
   failure: stuck).
   - D 575 / C 440 / A 444 samples. Robot-in-patch flags were 0 everywhere (also 0 of 2015–2853 extra views per
     location), so clean = raw.
   - Pairs: D 575, C 440, A 441. Merged `20261003_gimbal_pair_{drone,front}_ACD` = 1456 (A 441, C 440, D 575).
   - Acceptance was all true at every location, and the H4 oracle passed at every location. All labels are unique,
     so variance is non-zero.
4. Code-review M3 addition: wrote `build_datasets_htrack.sh` (copy of `build_datasets.sh` with only `--drone-projection
   level --drone-ground husky_track` added; pairs with the standard front raw set, as W5 did). Built D, C and A plus
   merge (logs `build_*_htrack.log`, exit 0). The samples and labels are identical to the standard sets, every patch
   image differs, and the manifests record husky_track.
   `20261003_gimbal_pair_{drone,front}_ACD_htrack` = 1456 (A 441, C 440, D 575).
5. Checks:
   - Dark-blob scan and contact sheets for every pair set, all views (`datasets/contact/`): drone max 3.0 % very dark
     pixels, no Husky on any sheet (looked at all of them).
   - Front sets: dark tiles are rock shadows, spinifex and BEV-smeared tall objects (looked at the darkest 12 per
     location). Rates are similar to 2026-10-02.
   - Per-run label outliers were explained in the README (lane geometry or small n; Mp_sim follows the controller).
   - C has 71 windows rejected for gapped IMU (20 isolated 51–84 ms gaps over 8 runs; 13 such windows on
     2026-10-02). These are mostly fine gravel. This is the declared per-window policy and not a label change.
6. **G1** (`registration/g1_camera_tilt.json`), render-time camera tilt from nadir over all 669 drone images of the 23
   valid captures (`camera_pose.txt` col 9):

   | | median | p95 | max | drone body tilt median / p95 / max |
   |---|---|---|---|---|
   | D | 0.005° | 0.184° | 0.663° | 1.04 / 5.20 / 8.36° |
   | C | 0.010° | 0.163° | 0.713° | 1.41 / 5.54 / 9.54° |
   | A | 0.009° | 0.166° | 0.503° | 1.21 / 4.68 / 8.87° |
   | all | 0.008° | 0.170° | 0.713° | 1.21 / 5.35 / 9.54° |

   **G1 HOLDS** overall and at every location (median < 0.5°, p95 < 1.5°). Caveat: this tilt is the simulator's own
   report of the camera pose (ImageResponse). G2 below is the independent image-based check.
7. **G2** (`registration/g2_registration.md`/`.json`, from `tiltcheck_*.json`), bumper fiducial, LEVEL projection,
   all detected frames:

   | | n (det. fail) | level med / p95 / max | along slope (r) | lateral slope (r) | 2026-10-02 uncorrected med / p95, slopes |
   |---|---|---|---|---|---|
   | D | 234 (0) | 0.32 / 0.41 / 1.00 | 0.05 (0.65) | −0.01 (−0.02) | 0.37 / 2.60, 0.78 / 1.29 (4-run D) |
   | C | 200 (0) | 0.29 / 0.55 / 1.00 | 0.06 (0.33) | −0.01 (−0.02) | 0.46 / 2.59, 0.98 / 1.16 |
   | A | 197 (0) | 0.34 / 0.47 / 1.63 | 0.06 (0.48) | −0.22 (−0.51) | 0.43 / 2.24, 0.80 / 1.38 |

   Patch-source frames (one per sample): p95 0.39 (D), 0.55 (C), 0.47 (A) m. Frames with drone body tilt > 3°: level
   p95 0.47 / 0.65 / 0.68 m (2026-10-02: 2.67 / 3.16 / 2.59). **G2 HOLDS**: p95 ≤ 1.4 m at every location and all
   |slopes| < 0.3.
   - The A lateral slope (−0.22, r −0.51) is the closest to the threshold. Its sign is opposite to a body-fixed
     camera, which suggests a slight over-correction. It is not explained.
   - The script's `tilt_*` projections apply the drone body attitude to a camera that is already nadir (double
     correction). Their errors (p95 1.2–1.8 m) are not a registration result and were not used.
8. **Open observation (not resolved):** the level error has a near-constant along-track mean of −0.29 to −0.33 m
   (SD 0.05–0.13 m) at all three sites. On near-level frames (body tilt ≤ 1°) the 2026-10-02 tilt-corrected mean was
   −0.12 to −0.23 m, so E5 shows about 0.1–0.2 m more.
   - It is not the drone position: the render-time camera position from the ImageResponse equals the importer's
     interpolated drone pose to 3–4 cm along-track (lateral 0.0, down +0.10 m = mount Z).
   - It is not the mount: the settings mount is (0, 0, 0.1) in both campaigns, the same position the gimbal sets.
   - The cause is undetermined. Candidates are the fiducial's own geometry versus a small constant pointing or scale
     bias of the gimballed camera.
   - Size: about 0.1–0.2 m on a 1.5 m patch. It is constant, so it does not depend on tilt, and it is far below the
     old 2–3 m tails.
9. Location D with/without pgD_run03: 575 / **501** in every D set (`datasets/locD_counts_with_without_run03.txt`).
**Ready for training:** `20261003_gimbal_pair_{drone,front}_ACD` and `_ACD_htrack`, 1456 each (A 441, C 440, D 575;
D 501 without pgD_run03).
- 06:03 UTC 2026-10-04 (main): E5-builder report checked (G1 json: overall median 0.008°, p95 0.170°, holds at
  every location; merged pairs 1456 each, A 441 / C 440 / D 575, Mz sd 0.695). **G1 HOLDS, G2 HOLDS** (p95 0.41 / 0.55 /
  0.47 m; slopes ≤ 0.06 along, −0.22 lateral at A). Noted: constant −0.3 m along-track offset (unexplained, not tilt);
  C lost 71 label windows to IMU gaps (fewer fine-gravel samples). **Training for G3 started**: 4 lanes
  (`run_training.sh P|S drone|front`, logs `train_*.log`).
- 2026-10-04 07:42–08:27 UTC: all 4 training lanes done (`train_*.log`). 19:15 UTC tables: `e1_P/table1/TABLE1.md`,
  `e1_S/table1/TABLE1.md` (pooled A/C/D, 1456 pairs). **G3 HOLDS — the paper's Table I direction is reproduced with the
  stabilised drone camera.** 100·(UGV−UAV)/UGV, whole: P Mz ResNet18 **+25.0 % [+17.2, +31.8]**, DINOv2 +25.1 %,
  DINOv3 +24.2 %; P Momega +24.2 / +25.0 / +23.8 %; S Mz +26.6 % [+18.1, +33.6] / +23.3 / +22.9 %; S Momega
  +19.0 / +22.2 / +22.7 % — UAV better for every model, metric and protocol (G3 required only: P ResNet18 front advantage
  < 18 %, and no reliable front advantage under S). Versus 2026-10-02 uncorrected, same protocol (P ResNet18 Mz): front
  advantage −25.6 % → drone advantage +25.0 %; front RMSE barely changed (0.305 → 0.316) while drone RMSE fell
  0.383 → 0.237 — the change is in the drone view, as the tilt hypothesis predicts. Front fails the constant at C under
  S for ResNet18 Mz (✗), as on 2026-10-02.
- **Declared D sensitivity (with/without pgD_run03)** (`locmap_D_run03_split.json`, `e1_{P,S}/table1_Dsplit/`):
  D without run03 (501): P Mz +21.4 / +21.4 / +17.5 %, all UAV better; S Mz +14.2 % [−5.9, +34.7] (ResNet18, no
  reliable difference), +24.6 / +20.7 % (DINO, UAV better); S Momega ResNet18 +8.2 % (no reliable difference), DINO
  +21.0 / +19.3 %. Conclusion unchanged; run03 alone (74 samples) has no interval (one run).
- 19:20 UTC: **STOPPED at the user's request** (robot going outside). Simulator, follower and all GPU jobs stopped.
  Not yet done: htrack-variant comparison (M3), E5 write-up in FINAL_REPORT / PROJECT_BRIEFING / paper outline.
