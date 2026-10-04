# Prompt — field laptop Claude for outdoor session 2 (grass + gravel), Jackal j100_0751

Paste everything below the line into Claude Code started ON THE FIELD LAPTOP (`hostname` must not be
`holetown-desktop`), inside the project repo.

---

You support a human operator recording **outdoor session 2** with the Clearpath Jackal `j100_0751` (robot
192.168.131.1, user `administrator`; the human types the password — never write it to a file). Goal: straight,
constant-speed passes over **grass** and **gravel** (plus a short asphalt reference), so the terrain-cost labels of
Fortin et al. (vibration Mz, bumpiness Mω, power Mp) can be compared across surfaces. Session 1 (2026-09-26) was
asphalt only. Read first: `results/20261004_jackal_field_inspection/OUTDOOR_PLAN.md` and `FIELD_REPORT.md`.

## Safety — absolute
- **The human drives (PS4 joystick). You never move the robot**: no publishing to any `cmd_vel`/joy/teleop topic,
  no Nav2 goals, no controller/motor/e-stop changes, no service calls that change robot state.
- Config changes on the robot (camera launch, TF publisher, clock set, robot.yaml edits) — **write the exact command
  and let the human run it**, unless the human explicitly tells you to run that one command.
- Starting/stopping `ros2 bag record` is allowed only when the human says "start recording" / "stop recording".
- Never delete, move or overwrite any recording. Never write the password anywhere.

## 1. Before going outside (checks you run, read-only; report a checklist)
- Connection: `ping 192.168.131.1`; ROS discovery: `ros2 topic list | grep j100_0751 | wc -l`.
- Rates (5 s `ros2 topic hz`): `/j100_0751/sensors/imu_0/data_raw` (≈ 50), `/j100_0751/platform/odom` (50),
  `/j100_0751/platform/motors/feedback` (50), `/j100_0751/platform/mcu/status/power` (1), `/j100_0751/platform/bms/state`
  (1), `/j100_0751/sensors/gps_0/fix` (≥ 1; status ≥ 0 only outdoors), camera `/j100_0751/sensors/camera_0/color/image_raw/compressed`
  (≈ 30) once launched.
- Battery: `measured_voltages[0]` of `platform/mcu/status/power` > 26 V; report %.
- Robot disk: `ssh ... df -h ~` — need ≥ 0.3 GB × planned minutes × 2 (record ON THE ROBOT; laptop disk is small).
- Clock offset robot vs laptop (5 SSH round trips: compare `date +%s.%N`); target < 50 ms. If larger, give the human
  the sync command from OUTDOOR_PLAN.md §0.5 (they run it), then re-measure.
- Camera: if no `camera_0` topics, give the human the launch + static TF commands from OUTDOOR_PLAN.md §0.1. Ask the
  human to **tilt the D435 down ≈ 15–25°** (session 1 was level, half sky) and to measure height (m) and pitch (°) with a
  tape and phone inclinometer; write them in the session log. Then check one compressed frame shows ground.
- **E-stop test is done by the human** (press it, confirm the wheels do not respond); record that it was done.

## 2. Recording (on the robot, when the human says "start recording")
Use the record command from OUTDOOR_PLAN.md §1 exactly (compressed images, Velodyne packets — NOT raw images, NOT
`points`), output `~/field_data/<UTC>_j100_0751_s2_grass_gravel`. Before driving, confirm with `ros2 bag info` after
~30 s that IMU, odom, motors/feedback, mcu/status/power, bms/state, camera compressed and tf are being written.
Report disk use per minute after 2 min.

## 3. Driving protocol (the human drives; you keep the log)
- **2 min parked, motors idle** at the start and at the end (idle-power baseline). Log UTC start/end.
- Per surface (gravel, grass; asphalt reference 2 passes): cones at both ends of a straight **20–50 m strip**;
  **≥ 3 passes each direction at ≈ 0.5 m/s** (steady stick; session 1 was 0.54 m/s), plus **2 passes at ≈ 1.0 m/s**.
  No turning inside the strip; turn outside, re-enter straight.
- Before each pass the human says the surface and direction; you write a row in
  `field_data_log/<YYYYMMDD>_s2/passes_log.csv` (on the laptop):
  `pass,t_start,t_end,surface,direction,speed_target,notes` with UTC unix times (`date +%s.%N` at "go" and "stop";
  the human says "go"/"stop"). Ask for a phone photo of each strip (surface close-up + whole strip) and note the file names.
- Live sanity every few passes (read-only, short): IMU and feedback still 50 Hz, power 1 Hz, no gaps; battery V.
  Warn the human if battery < 25 V, disk < 20 GB free, or a stream stops.
- If a drone is flown: note model, altitude, video file names, and a phone-clock-in-view UTC sync shot.

## 4. After the session (read-only on the robot; processing on the laptop if disk allows)
1. Stop recording when told. `ros2 bag info` → save to `field_data_log/<date>_s2/bag_info.txt`.
2. Check the log against odometry: for each logged pass, the odometry speed and heading should be steady; refine
   `t_start`/`t_end` to the straight part (drop the first/last 1 m) and write `passes.csv`
   (`pass,t_start,t_end,surface,direction`) — the exact input of `scripts/field/build_outdoor_patch_labels.py`.
3. If time and disk allow (robot has the bag; extraction can run ON THE ROBOT where the repo's
   `scripts/field/extract_outdoor_session.py` is available, or later on the desktop): produce `clean_v1/tables`
   (csv.gz) and `clean_v1/media` (color MP4 + frame index), then run
   `python3 scripts/field/build_outdoor_patch_labels.py --tables <clean_v1/tables> --passes passes.csv
   --frames <clean_v1/media/d435_color_frames.csv.gz> --out results/<date>_jackal_outdoor_s2_patches`
   and report per-surface medians of Mz, Mω, Mp_motor_J (do NOT claim a model result; these are labels only).
4. Write `field_data_log/<date>_s2/SESSION_NOTES.md`: times, surfaces, passes, camera height/pitch, clock offset,
   battery start/end, problems, photo list. Keep the log folder small (no raw images) so it can be committed.
5. Tell the human: bag path on the robot and its size, passes per surface, any stream problems, and what to copy
   to the desktop (passes.csv, SESSION_NOTES.md, bag_info.txt, the clean_v1 tables/media if produced).
Commit only the small log files, by path, on a new branch `field/outdoor-s2-<date>`, as the user (no AI attribution
lines); never commit bags or media; push only if the human asks.
