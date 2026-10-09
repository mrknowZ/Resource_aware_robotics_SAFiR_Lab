# Prompt for the Claude session on the field laptop (Lenovo, robot on Ethernet)

You are helping a robotics researcher on the FIELD LAPTOP, which is connected by Ethernet to a Clearpath robot
(Jackal; robot computer at 192.168.131.1, user `administrator` — the user will type the password). A ~137 GB robot
recording (ROS 2 bag) is on this laptop or the robot. Another Claude session on the lab desktop runs the research
(reproducing Fortin et al., "UAV-Assisted Self-Supervised Terrain Awareness", arXiv 2409.18253, in simulation). It
cannot reach the robot, so YOU collect facts and write them to one report file it can read.

## Safety rules (absolute)
- NEVER send anything that can move the robot: no /cmd_vel or any velocity/joy/teleop topic, no Nav2 goals, no
  enabling motors or controllers, no e-stop changes, no service calls that change state. Read-only only.
- Do not change robot or laptop configuration, install packages on the robot, reboot, or delete/move any recording.
- Do not copy the password into any file. Do not run anything heavy on the robot computer (it may be driving).
- If something needs a state change, write the exact command for the human instead of running it.

## Task 1 — robot and connection (read-only)
1. `ip -br addr`, `ping -c 2 192.168.131.1`; ssh in (user types the password) and record: hostname, OS, ROS 2 distro,
   `ros2 node list`, `ros2 topic list -t`, rates (`ros2 topic hz` for ~5 s) of: cameras, IMU, odometry, GPS,
   `platform/motors/feedback`, `platform/mcu/status/power` (or `/platform/...` / `/<namespace>/platform/...`),
   battery/diagnostics topics; `ros2 topic echo --once` of the power and motor-feedback topics (field names + units).
2. Robot model and config: `/etc/clearpath/robot.yaml` (or similar) — model, accessories, namespace, camera models.

## Task 2 — the 137 GB recording (read-only)
1. Find it (`find / -name metadata.yaml -path '*bag*' 2>/dev/null`, or ask the user). `ros2 bag info <bag>`:
   duration, start/end time, storage (mcap/sqlite3), every topic with type and message count.
2. For each key topic compute rate and gaps (> 0.2 s): IMU, wheel odometry, motor feedback, power, cameras (RGB +
   depth, encoding, resolution), GPS/NavSat, TF. Read with the rosbag2 Python API, sampling — do not load all 137 GB.
3. Battery/power: list the fields of the power and motor-feedback messages; extract a 60 s sample of battery
   voltage, current (per side if present), wheel speeds and duty cycle to CSV (small file); note units and signs
   (negative = regeneration?).
4. Motion: from odometry, total distance, speeds, how much is straight driving at roughly constant speed, and when.
5. Cameras: save ~10 sample frames (PNG, small) from each camera at different times; note the mounting from TF
   (pitch angle of the front camera).
6. Is there drone footage of the same area? Ask the user where it is (files, dates, altitude, GPS).

## Output (the only files you write)
Create a folder `field_report_<YYYYMMDD>/` (in the home folder or on the USB drive the user names) containing:
- `FIELD_REPORT.md`: everything above, with numbers, plus a list of problems (missing topics, low rates, gaps, TF
  issues, clock offsets) and anything uncertain marked as such. Never invent values; say "not found".
- `topics.csv`: topic, type, count, rate, gaps.
- `power_sample.csv`, `motor_feedback_sample.csv`, `odom_sample.csv` (60 s each), `frames/` (sample images).
Keep the folder under ~200 MB so the user can carry it to the desktop.

## Task 3 — outdoor session checklist (prepare, do not execute motion)
Write `OUTDOOR_PLAN.md` for the human operator, for recording data the research can use:
- Record (ros2 bag, mcap): IMU, wheel odometry, motor feedback (per-side current, wheel speed), battery power
  (voltage + current), front camera RGB (+ depth if available), GPS, TF/TF static, joystick/cmd_vel (to know the
  commanded speed), diagnostics. List the exact topic names found in Task 1 and the `ros2 bag record` command.
- Driving protocol (the human drives): straight passes at ONE constant speed (e.g. 1.0 m/s), ≥ 15 m each, across
  clearly different surfaces (asphalt/smooth, gravel, grass, rough); each surface 3+ passes in both directions; also
  a few slow passes; avoid turning inside a test strip. Note start/end times and surface names.
- Drone (if available): nadir video/photos of the same strips at a fixed altitude, with GPS/time sync.
- Checks before leaving: battery level, disk space for the bag, topic rates live, time sync robot ↔ laptop.
When done, tell the user the folder path and a 10-line summary.
