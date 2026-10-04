# Code review — software gimbal, E5 scripts, 2026-10-02 cost-map/planner changes (2026-10-03)

Reviewer: Gimbal-reviewer agent (code-reviewer, read-only); saved by the main session. Tests during review:
`pytest ml/aerial_features/tests scripts/tests` 134 passed (ran on CPU while pgC_run04 was being placed; that run PASS,
59.5 IMU updates/s, within the usual 58.4–59.2/s — no visible effect).

**Bottom line: nothing blocks using the gimballed captures or datasets for E5.**

## MEDIUM
- **M1 — camera can stay in a gimbal pose; non-gimbal metadata would not notice.** `drive_straight_capture.py` resets the
  camera only in `finally` (skipped by SIGTERM/SIGKILL; a failed reset only prints); `client.reset()` does not restore
  cameras (PawnSimApi.cpp:316). A later non-gimbal capture or survey would use a mis-mounted camera while metadata says
  "body-fixed" (~0.35 m per degree at 20 m). Fix: at capture start read camera 3's pose, refuse/flag if > 0.2° off the
  settings mount; record `camera_reset_ok`; log the ImageResponse orientation per image in default mode too.
- **M2 — E5 D is not the 2026-10-02 D_r7 run set; probe threshold changed.** E5 D has 8 lanes incl. −290 east (D_r7 lacks
  it: pcD_run03 stalled). IMU probe 45/s vs W1's 55/s (observed E5 D 72–80/s vs W1 D 59–79/s: no practical effect).
  Fix: declare; report D with and without pgD_run03.
- **M3 — G3 vs the tilt-corrected numbers changes two things.** E5 = level projection + flat plane; 2026-10-02 tiltreg =
  tilt projection + `husky_track` ground. Fix: also build E5 with `--drone-projection level --drone-ground husky_track`,
  or state the confound. E5 vs the uncorrected level sets is clean.

## LOW
- **L1** — the "Gimbal setting is parsed but never applied" rationale is wrong: `setupCameraFromSettings`
  (PIPCamera.cpp:575–590) applies `Gimbal.Stabilization`; Tick (261–276) applies it as a world rotation. Hazard: with
  Stabilization > 0, `setCameraPose` (420–435) only stores the rotator. Fix docstring/WORKLOG; refuse `--gimbal` if a
  Gimbal block with Stabilization > 0 exists.
- **L2** — `camera_pose.txt` positions are Drone1-local NED (spawn offset (3, 0, −1) not added), not "world".
- **L3** — camera mount (0, 0, 0.1) / pitch −90° hard-coded; read from settings instead.
- **L4** — the 'shortest' path in `plan_drive_paths.py` is always computed/written (commit 853508b said opt-in); harmless.
- **L5** — empty aborted folder `20261003_173252_pgD_run05_capture` had a valid-looking name.
- **L6** — `scripts/gimbal.py` missing from `scripts/README.md`.
- **L7** — `drone_tilt` column is the attitude read before the image, not render time; residual yaw not reported.

## Verified correct
Quaternion conventions and `Quaternionr(x, y, z, w)` order; `simSetCameraPose` sets a RELATIVE pose on the game thread
(WorldSimApi.cpp:937 → fromRelativeNed → SetActorRelativeRotation); NED→Unreal composition (−90° about y = Unreal Pitch
−90); camera world orientation = yaw × pitch(−90°) = what `hercules_import` level projection assumes (image up = drone
heading); ImageResponse pose taken in the same frame as the render (RenderRequest.cpp:63–97, UnrealImageCapture.cpp:
242–251); default path unchanged in behaviour (two added metadata keys); error paths reset the camera and fail loudly;
`build_costmap.surface_map` unchanged for all 18 strip layouts, `_inside_polygon` correct; `--normalise-cost` uses the
model's training min/max; 'shortest' blocks the same cells; E5 recipe matches 2026-10-02 except M2 (it drops W2's
control.txt/front_rgb check and verify_control_clock — not needed without Mp_sim). Live: D 8/8 and C runs 1–4 PASS;
render-time camera tilt median 0.003–0.009° per run, max 0.66°.
