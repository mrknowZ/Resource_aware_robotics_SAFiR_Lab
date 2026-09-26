# Jackal outdoor session 1 — plan (2026-09-26)

Written for the user and the field crew (driver, observer, optional drone pilot).
Procedure details live in [`../guides/JACKAL_OUTDOOR_CAPTURE.md`](../guides/JACKAL_OUTDOOR_CAPTURE.md);
this file is the plan for one outing. **Recording only. Nobody but the human driver moves the robot;
no AI session sends motion commands** (`AGENTS.md`, Physical Robot Safety).

## 1. Goal, and what this session can and cannot show

**Goal:** first real-sensor recording outdoors, and a real-world version of the simulator positive
control: *does the Jackal's IMU vibration differ between real surfaces, repeatably?* If it does not,
no aerial-image model can learn roughness from these labels, so this is the first thing to establish.

- **Can show:** whether all sensor streams record cleanly outdoors; the IMU noise floor and gyro bias
  at rest; whether surfaces (paved, gravel, grass, …) separate in vibration band power across repeated
  passes; outdoor GNSS fix quality (deferred item from 2026-09-14).
- **Cannot show:** anything about aerial images or models, unless the drone part (§7) is also done.
  Even then, pairing needs clock and pose evidence before it becomes a dataset.
- **Label band:** the IMU was 50 Hz on 2026-09-14, so labels will use a declared lower band
  (candidate 1–20 Hz, `JACKAL_SENSOR_FIX_PLAN.md` §5) unless a higher rate is verified. Record raw; never resample.

## 2. How "start the recording" works

The recorder must run on the **field laptop**, which reaches the robot at `192.168.131.1`.
The desktop is on eduroam and cannot reach the robot (checked 2026-09-26: ping fails, no SSH route).
So a Claude session on the desktop **cannot** start a robot recording. Two ways:

| Option | What is needed | Then |
|---|---|---|
| **A. Claude runs on the field laptop** | Claude Code installed and logged in on the laptop; the laptop has internet (second link: phone hotspot or eduroam) *and* the robot link at the same time; repo updated (§3 step 1) | You say the phrases in §5; Claude runs the commands, checks each result, writes your notes into the session |
| **B. Operator types the commands** | Repo updated on the laptop | Paste the commands in §5; stop with Ctrl+C |

If Option A loses internet mid-session, fall back to B: the commands are the same.

## 3. Before leaving (indoors, robot secured, e-stop engaged)

1. **Update the laptop's copy of the recorder.** The laptop last had branch
   `field/jackal-stationary-20260914`; the recorder was rewritten on 2026-09-21 (on GitHub `main`).
   Cleanest is a fresh clone that does not touch the old field data:
   ```bash
   GIT_LFS_SKIP_SMUDGE=1 git clone git@github.com:mrknowZ/Resource_aware_robotics_SAFiR_Lab.git ~/rae_field
   cd ~/rae_field
   source /opt/ros/humble/setup.bash      # plus the robot overlay if you normally source one
   PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q scripts/field/tests   # expect 18 passed
   ```
2. **Preflight (10 s, stationary):**
   ```bash
   mkdir -p rosbags/preflight
   python3 scripts/field/record_outdoor.py preflight --output rosbags/preflight/$(date -u +%Y%m%dT%H%M%SZ)_indoor.json
   ```
   **Expect it may block.** The 2026-09-14 bag had three problems the recorder now treats as errors:
   - `TF conflict: imu_0_link has parents [...]`: the IMU frame had a static parent and a dynamic
     `odom` parent (one TF per IMU message, which fits an IMU filter publishing an orientation TF —
     a candidate cause, not confirmed). Fix = sensor-fix plan §3, applied by a human on the robot.
   - `rgb`/`depth: missing`: the D435 camera published nothing on 2026-09-14.
   - `points: missing`: no VLP-16 point cloud in that bag.
3. **If blocked:** do not loosen the config to get a green result. Collect the evidence:
   ```bash
   bash scripts/field/collect_stationary_diagnostics.sh rosbags/diag_$(date -u +%Y%m%dT%H%M%SZ) /j100_0751
   ```
   Then decide (§8). Going outside while blocked still has value as a site survey (§4), but records no bags.
4. **60 s stationary smoke recording** once preflight passes:
   ```bash
   bash scripts/record_jackal_outdoor.sh s1_indoor_smoke "$PWD/rosbags" --duration 60
   du -sh rosbags/*_s1_indoor_smoke/bag      # size per minute: point clouds and camera images dominate
   df -h rosbags                             # need at least 2x the expected session total
   ```
   Its `postflight.json` must say `capture_checks_passed`. The recorder refuses to start below 20 GiB free.
5. **Robot facts for the notes:** IMU model and rate are still unknown. If you have an onboard shell,
   copy Clearpath's robot config (usually `/etc/clearpath/robot.yaml`) and note the IMU entry.
   `ros2 topic list | grep imu` shows whether a raw IMU topic exists besides the filtered one.
6. **Pack:** Jackal + charged battery; joystick and e-stop remote (charged); field laptop + charger or
   power bank; Ethernet cable if the laptop links by cable; external SSD for the backup copy;
   tape measure (≥ 20 m); cones or flags; phone for photos; notebook. Drone kit only for §7.

## 4. At the site

- **Choose 3 or more surfaces** near the lab, e.g. asphalt/concrete, gravel, short grass, tall grass
  or rough ground (the paper used high vegetation, gravel and paved). Each needs one straight,
  roughly level, uniform lane of about 20 m or more (a design choice, not a paper value).
- **Mark each lane** with cones at both ends; tape-measure the length; photograph the surface up close
  and the whole lane. Note wetness and weather: wet ground changes vibration.
- **Safety:** the driver holds the joystick and e-stop; an observer watches the area; agree the STOP
  call. Keep people out of the lane. Nobody drives the robot and flies the drone at once.
- **Speed:** one constant speed for all core passes. The runbook suggests about 0.3 m/s; the simplest
  repeatable method is the same joystick mode at full stick every pass. The actual speed is read from
  odometry afterwards, so it need not be exact, only the same.

## 5. Recording sequence and call sheet

Scenario names use letters, digits, `_` and `-` only. Every pass: **10–15 s still → one straight pass at
constant speed → 10 s still**. Starts, stops and turns fall outside the label windows.

| Step | Scenario name | What happens |
|---|---|---|
| 0 | (preflight) | 10 s check at the site, robot on the ground, still |
| 1 | `s1_stationary_start` | 120 s still, motors on: noise floor and gyro bias |
| 2 | Round 1 | Each lane forward then reverse, e.g. `s1_grass_fwd_r1`, `s1_grass_rev_r1`, then gravel, then paved |
| 3 | Round 2 | Same lanes in a **different order** (e.g. paved, grass, gravel), names ending `_r2` |
| 4 | Round 3 (optional) | One surface at a second speed, e.g. `s1_gravel_fwd_fast_r3`, to measure the speed effect |
| 5 | `s1_stationary_end` | 120 s still: drift over the session |

Two rounds in shuffled order keep surface separate from time of day, battery level and lane order.
Forward and reverse keep it separate from slope and direction.

**Phrases (Option A) and the commands behind them (Option B):** run from the repo root with ROS sourced.

| You say | Command |
|---|---|
| "preflight" | `python3 scripts/field/record_outdoor.py preflight --output rosbags/preflight/$(date -u +%Y%m%dT%H%M%SZ)_site.json` |
| "start stationary" | `bash scripts/record_jackal_outdoor.sh s1_stationary_start "$PWD/rosbags" --duration 120` |
| "start grass forward round 1" | `bash scripts/record_jackal_outdoor.sh s1_grass_fwd_r1 "$PWD/rosbags" --duration 300` |
| "stop" | Option B: Ctrl+C once, then wait for the audit. Option A: `kill -TERM $(pgrep -f '^python3 .*record_outdoor\.py record')` |
| "check" | read the newest session's `postflight.json` status and errors |
| "note: …" | add the text to that session's `field_notes.json` |

The 300 s cap ends a forgotten recording; "stop" ends it earlier. Both stop paths finish the bag
cleanly and run the audit. Each recording repeats its own preflight and refuses to start if it fails.

**After each pass:** check the status line. `capture_checks_passed` → go on. `blocked` → stop and look
before the next pass. Notes per pass: surface, lane, direction, round, speed mode, interventions,
anything odd (a person in the lane, a stall, a bump), battery percentage.

## 6. Stop the session if

- two recordings in a row come back `blocked`;
- the joystick or e-stop misbehaves;
- rain starts (it changes the ground; record `s1_stationary_end` if safe, then pack up);
- laptop free space nears the 5 GiB reserve, or the robot battery is low.

## 7. Optional: paired drone capture

Only if a pilot, the Mini 5 Pro and a robot marker are present, and only after one clean UGV pass.
Follow runbook §4: 4K/30 fps original video, downward gimbal, fixed settings, altitude chosen by the pilot;
a visible sync event at the start and end of each paired pass (robot bump or marker event) for the
clock fit; keep raw MP4 and logs. The pilot never also drives.

## 8. Decisions only the user can make

- **Camera missing:** fix the D435 driver, or approve recording without it. The terrain labels do not
  use the ground camera, but the config marks it required, so this would be a documented deviation
  in a separate config file and in every session's notes.
- **TF conflict:** the fix is a human-applied change on the robot (sensor-fix plan §3). The recorder's
  conflict check is in code, not config; it is not bypassed.
- **Drone:** whether §7 happens on this outing.

## 9. After the session

1. On site: `s1_stationary_end`; copy the laptop's `rosbags/` sessions and the phone photos to the SSD;
   write a SHA-256 list (`sha256sum`) and check the copy. Delete nothing on the laptop.
2. On the desktop: copy raw sessions to `rosbags/` (never committed; large data). Re-run the offline audit
   per session:
   `python3 scripts/field/record_outdoor.py audit --session rosbags/<session> --output <new file>.json`.
3. Experiment record: `experiments/<outing date>_jackal_outdoor_s1/` with the `AGENTS.md` fields
   (date, commit, robot, site, planner = human teleop, speeds, path length, time, battery, notes;
   unmeasured values stay null).
4. Analysis → `results/<outing date>_jackal_outdoor_s1/`. Needs a new small script: IMU band power per
   window, per surface, from the real bags. Success criteria, fixed now, before seeing data:
   - **C1 capture:** every session's postflight says `capture_checks_passed`.
   - **C2 signal:** moving band power is clearly above the stationary band power on every surface.
   - **C3 separation:** at least two surfaces differ by more than the pass-to-pass spread within a
     surface (bootstrap intervals over windows), in the same direction in both rounds.
   - **C4 no confound:** forward and reverse, and round 1 and round 2, agree on the same lane.
   If C3 fails, that is the finding: this IMU at this speed does not separate these surfaces.

## Output folders

| What | Where |
|---|---|
| Recordings (laptop) | `<laptop repo>/rosbags/<UTC stamp>_<scenario>/` (bag, preflight, postflight, notes, provenance) |
| Preflight and diagnostics (laptop) | `<laptop repo>/rosbags/preflight/`, `<laptop repo>/rosbags/diag_<stamp>/` |
| Raw copy (desktop) | `rosbags/` |
| Experiment record | `experiments/<outing date>_jackal_outdoor_s1/` |
| Analysis | `results/<outing date>_jackal_outdoor_s1/` |
