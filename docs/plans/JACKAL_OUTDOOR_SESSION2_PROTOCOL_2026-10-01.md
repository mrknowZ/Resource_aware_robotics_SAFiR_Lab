# Jackal outdoor session 2 — paired drone + ground capture (protocol, 2026-10-01)

Written for the field crew: the robot operator, the drone pilot and an observer. It builds on the session 1 plan
([`JACKAL_OUTDOOR_SESSION1_PLAN_2026-09-26.md`](JACKAL_OUTDOOR_SESSION1_PLAN_2026-09-26.md)) and the field runbook
([`../guides/JACKAL_OUTDOOR_CAPTURE.md`](../guides/JACKAL_OUTDOOR_CAPTURE.md)); commands are the same.
**Recording only. A human drives the robot and a human flies the drone; no AI session sends motion commands**
(`AGENTS.md`, Physical Robot Safety).

Status labels: **VERIFIED** (with evidence), **UNKNOWN** (must be checked), **DECISION** (yours).

## 1. Goal

Record the first real dataset that can test the research question: **drone video and Jackal IMU on the same
ground, on 2–3 surfaces**, with the robot visible from the air, so that every vibration label can be matched to an
aerial patch (and to a front-camera BEV patch). Session 1 recorded only the robot on one surface (asphalt).

What it must deliver: (a) surfaces that differ in vibration (session 1's criterion C3, untested); (b) aerial frames
in which the robot and ground markers are found automatically; (c) a clock link between the drone video and the robot
good to ~0.1 s; (d) enough passes for leave-one-run-out testing (≥ 16).

## 2. Paper (Warthog) vs our Jackal — what changes and why

| | Paper (Fortin et al.) | Our Jackal J100 (`/j100_0751`) | Consequence / what we do |
|---|---|---|---|
| Robot size | Warthog, ~1.5 m long, half-ton class | ~0.5 × 0.43 m, ~17 kg (datasheet, approx.) | Small wheels and low mass: much more vibration on the same ground; can stall on rough ground. **Only Jackal-safe surfaces** (§4) |
| Speed | 1.5 m/s | Full stick 0.536–0.540 m/s (**VERIFIED**, session 1); turbo scale 1.2 vs 0.6 (`robot.yaml`) → ~2×, ~1.1 m/s (not measured) | Drive **full stick, normal mode** on every core pass (repeatable). Optional speed check with turbo (needs ≥ 2.2 m patches for a 2 s window) |
| Patch size | 1.5 m (≈ robot footprint) | Footprint ~0.5 m | Keep **1.5 m**: at 0.54 m/s the label window is 2.8 s, long enough for the 1 Hz band edge (needs ≥ 2 s). (In the simulator, 0.9 m/s forced 2.5 m.) |
| IMU | Xsens MTi-30, 100 Hz | `imu_0` **50 Hz** (**VERIFIED**); model **UNKNOWN** | Label band **1–20 Hz**, not 1–30 Hz (Nyquist 25 Hz). If a GQ7 is fitted and works (§3, step 5): ≥ 100 Hz → paper band possible |
| Positioning | RTK GNSS 5 Hz | Standalone GNSS ~1 Hz, wanders 5–10 m (**VERIFIED**) | **Do not use GNSS for patch positions.** Track the robot in the drone video itself (marker), ground markers give the metric frame |
| Robot in the image | ArUco marker on top, perimeter 1.4 m (35 cm side) | Top deck carries the VLP-16, GNSS antenna, D435 | Marker 25–30 cm on a rigid matte board, mounted flat, not covering the GNSS antenna or the lidar's view; measure its height and offset from the robot centre (§3, step 7) |
| Ground camera | ZED X, 5 Hz, high mount | D435 colour 640×480, 30 Hz (**VERIFIED** when launched manually); mount pose **UNKNOWN**; low on the robot | BEV range will be short (likely ≤ 3–4 m). Measure the mount; record a chessboard calibration as the paper did (§3, step 6) |
| Clock sync | PTP on the robot; drone video synced by the frame where the robot starts | Robot NTP-synchronised (**VERIFIED**); drone has no shared clock | Stop–go sync pattern at the start and end of every pass (§6), plus marker-speed vs odometry-speed matching over the whole pass |
| Drone | DJI Mavic 3E, ~10 m, 4K 30 fps, gimbal-stabilised | DJI Mini 5 Pro (field config) | 4K 30 fps, gimbal straight down, **hover still** over the lane middle at the height where the whole lane fits (§5) |
| Terrain | Quarry, forest trail, high vegetation, rough gravel, moss (2.8 km, 45 min) | Campus / nearby ground | 2–3 Jackal-safe surfaces, lanes crossing surface boundaries (§4) |

## 3. Before leaving (indoors, robot secured, e-stop engaged)

| # | Task | Acceptance | Who |
|---|---|---|---|
| 1 | **Storage.** The field laptop disk was 97 % full (7–8 GB free, **VERIFIED** 2026-09-26); session 1 wrote 137 GB on the robot | ≥ 2× the expected total free where the bag is written, plus an external SSD for the copy | you |
| 2 | **Label band in the recording config:** `config/field/j100_0751_recording.json` still says `[1.0, 30.0]` | Set `[1.0, 20.0]` (or keep 30 only if step 5 gives ≥ 100 Hz), commit, pull on the laptop | **DECISION** (small change; I can make it) |
| 3 | **IMU TF conflict** (`imu_0_link` with two parents; cause **VERIFIED**: filter param key mismatch) | Apply `results/20260926_field_readiness/robot_yaml_proposed.diff`; `ros2 param get /j100_0751/imu_filter_madgwick publish_tf` → `False`; preflight shows no TF conflict | you, on the robot |
| 4 | **D435 in `robot.yaml`** (it published only when launched by hand) | Camera entry added with the measured mount (step 6); `ros2 topic list \| grep camera_0` shows colour + depth after a restart | you |
| 5 | **GQ7 check.** `robot.yaml` lists a `microstrain_gq7`, but its driver exits at boot (no USB device) | Look: is a GQ7 box with antennas on the robot and plugged in? If yes and it works: note its IMU rate (paper band possible) and whether RTK corrections are available. If no: remove nothing, just note it | you |
| 6 | **Camera mount + chessboard** (paper: chessboard on flat ground for the camera→robot transform) | Tape-measure the D435 position (x, y, z from the robot centre at ground level) and photograph it from the side for the tilt; record 30 s of a printed chessboard (A3 or larger, known square size) lying flat at 1, 2 and 3 m in front of the robot | you |
| 7 | **Markers.** Robot: ArUco `DICT_4X4_50` id 0, 25–30 cm, matte, rigid, flat on top. Ground: ids 1–8, ~40 cm, on weighted boards | Robot marker height above ground and offset from the robot centre measured (mm); markers photographed | you |
| 8 | **Drone** settings (pilot): 4K, 30 fps, landscape, 1× zoom, gimbal −90°, manual exposure and white balance (no brightness jumps during a pass), no tracking or slow-motion modes; turn on video captions (SRT) if the app offers them (**UNKNOWN** for the Mini 5 Pro) | A 10 s test clip decodes on the laptop; battery count for ~45 min of flight | pilot |
| 9 | **Permissions.** The pilot checks the current flight rules and campus policy (the Mini 5 Pro is a sub-250 g class drone, but rules still apply), weather and wind limits | Written OK from the pilot | pilot |
| 10 | Field tests on the laptop: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q scripts/field/tests`; indoor `preflight` | Tests pass; preflight not blocked | you |

## 4. Site and lane layout

- **Surfaces (Jackal-safe):** asphalt or concrete; gravel path (fine, and coarse if available); short mown grass;
  packed dirt or an easy trail. **Avoid** grass taller than ~10 cm, mud, sand, loose stones larger than a fist, kerbs
  and slopes steeper than gentle: the Jackal stalls or gets damaged, and turns or stalls ruin labels anyway.
- **Lanes cross a surface boundary** (as on the simulator track): e.g. 12 m asphalt → 12 m gravel in one straight lane.
  Then surface does not coincide with a whole run, and a model cannot pass by recognising the run.
  Plan **two lanes** at the same site (A: asphalt→gravel, B: grass→gravel or asphalt→grass) and, if possible, a
  **third lane elsewhere** (C) for a held-out test (the simulator's "held-out track").
- **Length:** 20–25 m, straight, roughly level, so that the whole lane fits in one hovering drone view (§5).
- **Marking each lane:** cones at both ends; ground markers 1–8 along both sides every ~6 m, 1 m outside the lane;
  **tape-measure** the marker positions in a lane frame (x along the lane from the start cone, y to the left). These
  positions are the ground truth for the homography (session 1 had no tape measurement; GNSS and odometry disagreed
  by 3–15 m). Keep two markers out of the homography fit as independent check points.
- Photograph each surface close up and the whole lane; note wetness and shadows (shade changes the image).

## 5. Drone plan

- **Hover still** over the lane middle, camera straight down, lane along the long side of the image. Raise the drone
  until both end cones and all ground markers are inside the frame with a margin (expected roughly 17–20 m for a 25 m lane;
  the pilot decides; do not assume 10 m). Keep that height for the whole session and note it.
- The paper flew at ~10 m (3.66 mm per pixel). At 17–20 m a 4K frame still gives roughly 6–8 mm per pixel (to be
  measured from the markers): a 1.5 m patch is ~190–250 pixels, far more than the 64 px the models use.
- One continuous video per flight, covering several passes; start recording **before** the first sync pattern and
  stop **after** the last. Land between battery changes; note the video file names per pass in the notes.
- **The robot must be visible all the time** (marker detection), and nobody walks through the lane while recording.

## 6. Pass list and sync pattern

**Every pass:** robot still 10 s → **sync pattern** → drive straight at full stick to the end cone → still 5 s →
**sync pattern** → still 5 s. Sync pattern = drive forward ~1 s, stop 2 s, forward ~1 s, stop (two sharp starts that
are easy to find in both the odometry and the marker track). They happen before and after the label section.

| Block | Passes | Notes |
|---|---|---|
| 0 | `s2_stationary_start` 120 s | noise floor, IMU bias; drone not needed |
| 1 | Lane A: forward, reverse, forward, reverse | drone flight 1 |
| 2 | Lane B: forward, reverse, forward, reverse | drone flight 1 or 2 |
| 3 | Lane A and B again, **in a different order** | drone flight 2 (rounds 2 separate surface from time of day and battery) |
| 4 | Lane C (held-out site): 2 × forward, 2 × reverse | drone flight 3, if time allows |
| 5 | Optional: Lane A once in turbo mode (~1.1 m/s) | speed effect on the label and on the 15.5 Hz peak of session 1; analysed with ≥ 2.2 m windows |
| 6 | `s2_stationary_end` 120 s | drift |

That is 16 core passes on A/B (+4 on C), about 1 min of driving each, ~45 min of robot time and ~2–3 drone batteries.
Names: `s2_<lane>_<fwd|rev>_r<round>` (letters, digits, `_` only). Record each pass with
`bash scripts/record_jackal_outdoor.sh <name> "$PWD/rosbags" --duration 180`; stop with Ctrl+C (runbook).

**Notes per pass** (in `field_notes.json`): lane, direction, round, speed mode, video file and its time of
recording start, battery %, interventions, anything odd (stall, person, gust). Unmeasured values stay empty.

## 7. Stop rules and safety

- Agree the STOP call; the operator holds the e-stop; the observer watches people and the drone.
- **Nobody drives and flies at once.** The pilot keeps the drone outside the robot's lane edge if the robot misbehaves.
- Stop the session if: two recordings in a row are `blocked`; e-stop or joystick misbehave; rain starts; the drone
  loses link or battery reserve; the robot stalls twice on the same surface (drop that surface).

## 8. After the session

1. On site: copy robot sessions **and** raw drone MP4 (+ SRT if any) to the SSD; `sha256sum` lists; check the copy.
2. On the desktop: raw data under `rosbags/` and `datasets/field/<date>_jackal_outdoor_s2/` (never committed).
3. **Processing to build (not written yet):**
   - video → frames with frame times; ArUco detection of the robot marker and ground markers per frame;
   - per-frame homography from the ground markers (check points held out → registration error);
   - robot track in the lane frame from the marker (x, y, heading), corrected for the marker's height;
   - video↔robot clock: sync patterns + marker-speed vs odometry-speed matching (offset and drift, with residuals);
   - then the **existing pipeline** (`ml/aerial_features/pipeline.py`) cuts patches and computes labels exactly as in
     the simulator: poses = video track, IMU = Jackal `imu_0`, images = drone frames with their homographies;
   - BEV branch: D435 frames + measured mount + IMU roll/pitch → `ml/aerial_features/front_bev.py`.

## 9. Success criteria (fixed now, before seeing the data)

| # | Criterion |
|---|---|
| C1 | Every robot recording's postflight says `capture_checks_passed`; every pass has drone video |
| C2 | Moving band power (1–20 Hz) clearly above stationary on every surface (as session 1) |
| C3 | At least two surfaces differ by more than the pass-to-pass spread, in the same direction in both rounds |
| C4 | Forward/reverse and round 1/round 2 agree on the same lane |
| C5 | Robot marker found in ≥ 90 % of frames during passes; ground check points reproject within 5 cm (median) |
| C6 | Video↔robot clock residual ≤ 0.1 s (≈ 5 cm of travel at 0.54 m/s) at every sync pattern |

If C3 fails, that is the finding (these surfaces do not separate with this IMU at this speed), not a reason to change
the labels. If C5 or C6 fail, no aerial dataset is built from that flight.

## 10. Output folders

| What | Where |
|---|---|
| Robot recordings | `<recording disk>/rosbags/<UTC stamp>_<scenario>/` → desktop `rosbags/` |
| Drone video | `datasets/field/<date>_jackal_outdoor_s2/uav/` (with hashes) |
| Experiment record | `experiments/<date>_jackal_outdoor_s2/` (AGENTS.md fields; unmeasured = null) |
| Analysis and RESULTS.md | `results/<date>_jackal_outdoor_s2/` |
