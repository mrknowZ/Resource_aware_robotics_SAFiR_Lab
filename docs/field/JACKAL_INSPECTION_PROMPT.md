# Prompt — inspect the Jackal and its recording for the outdoor research session

Paste everything below the line into a Claude session started ON THE FIELD LAPTOP (the machine with the Ethernet
cable to the robot). First check: `hostname` must NOT be `holetown-desktop`.

---

You are on the FIELD LAPTOP of a robotics research project. A Clearpath **Jackal** (J100) is connected by Ethernet
(robot computer usually 192.168.131.1, user `administrator`; the user types the password — never write it to a
file). A large ROS 2 recording (~137 GB) exists on this laptop or on the robot. The research reproduces Fortin et al.,
"UAV-Assisted Self-Supervised Terrain Awareness for Off-Road Navigation" (arXiv 2409.18253): the robot's own sensors
label terrain cost per 1.5 m patch — **vibration Mz** (vertical acceleration band power, 1–30 Hz), **bumpiness Mω**
(roll/pitch rate norm), **power Mp = ∫ battery current × voltage over the patch** — and images (drone or front camera)
learn to predict them. The lab desktop session cannot reach the robot; you collect facts and write one report folder.

## SAFETY — absolute, no exceptions
- READ-ONLY. Never publish to or call anything that can move or change the robot: no `cmd_vel` (any namespace),
  joy/teleop, twist_mux, Nav2/actions, controller enable/disable, motor or e-stop services, parameter sets, lifecycle
  transitions, firmware/MCU commands, reboots, `systemctl` changes.
- Never edit, move, compress or delete any recording or config. Never install anything on the robot.
- Keep load on the robot computer low (no full-bag processing there; short `ros2 topic hz` only).
- If something requires a change, write the exact command for the human and continue without it.

## Part A — identify and connect
1. Laptop: `hostname`, `ip -br addr`, which interface has a 192.168.131.x address, `ping -c 3 192.168.131.1`.
2. `ssh administrator@192.168.131.1` (user types the password). On the robot record: hostname, `lsb_release -a`,
   ROS 2 distro, `ros2 --version` / `echo $ROS_DISTRO`, `ROS_DOMAIN_ID`, RMW (`RMW_IMPLEMENTATION`), disk space (`df -h`),
   clock (`date -u` on robot and laptop → offset; is chrony/NTP running? `chronyc tracking` read-only).
3. Robot description: `/etc/clearpath/robot.yaml` (or the setup path used): serial/namespace (e.g. `j100_0xxx`),
   accessories, every sensor entry (type, model, topic namespace, mount position/angles), battery model.
4. From the laptop (same ROS_DOMAIN_ID, if ROS 2 is installed there): `ros2 node list`, `ros2 topic list -t`.

## Part B — every sensor, live (read-only, ~5 s each)
For EACH topic: type, `ros2 topic hz` (rate + jitter), `ros2 topic echo --once` (fields, units, frame_id), and the
publisher node. Cover at least:
- **IMU(s)**: `sensors/imu_*/data`, `platform/sensors/imu*` — rate (need ≥ 100 Hz for a 1–30 Hz band; Nyquist), frame,
  whether linear_acceleration includes gravity, covariance.
- **Wheel odometry**: `platform/odom`, `platform/odom/filtered` (EKF?), `platform/joint_states` (wheel positions/vel).
- **Motor feedback**: `platform/motors/feedback` — per driver/side: current (A), duty cycle, measured velocity,
  motor/driver temperature; rate.
- **Battery / power**: `platform/mcu/status/power` (measured voltages and currents arrays — label each index), 
  `platform/mcu/status` (battery %, uptime, errors), `platform/bms/state` or `battery_state` if present; rate (paper
  used 10 Hz power); signs (is current negative when regenerating?).
- **E-stop / status**: `platform/emergency_stop`, `platform/mcu/status/stop` — read state only.
- **Cameras**: every RGB/depth/stereo topic (`sensors/camera_*/color/image`, `.../depth/image`, `camera_info`, compressed
  variants): resolution, encoding, rate, exposure if exposed; intrinsics.
- **LiDAR**: `sensors/lidar*_0/points` / `scan` — rate, points per scan.
- **GPS/GNSS**: `sensors/gps_0/fix` (+ RTK?), fix status, rate.
- **TF**: `ros2 run tf2_tools view_frames` (or `tf2_echo`) — base_link → imu, camera (pitch angle!), lidar, gps,
  wheels; save the frames file.
- **Commands (read only, to know what the driver commanded)**: `cmd_vel`, `joy_teleop/*`, `twist_mux` output — echo
  only, never publish.
- **Diagnostics**: `/diagnostics` summary (errors/warnings).
Write `topics_live.csv` (topic, type, rate, jitter, frame_id, publisher, notes).

## Part C — the existing recording (read-only; sample, never load it all)
1. Find it (`find / -name metadata.yaml 2>/dev/null | grep -v proc`, or ask the user). `ros2 bag info <bag>`: storage
   (mcap/sqlite3), duration, start/end (UTC), size, every topic + type + count → `topics_bag.csv`.
2. Per key topic (IMU, odom, joint_states, motor feedback, power, cameras, GPS, TF): effective rate, gaps > 0.2 s,
   time-stamp source (header.stamp vs bag receive time; offset between them).
3. Export small samples (CSV) for a 60 s stretch of steady straight driving: IMU (all fields), odometry (v, ω),
   joint_states, motor feedback (per-side current, duty, velocity), power (voltage + current per channel), cmd_vel.
4. Driving summary from odometry: total distance, time moving, speed histogram, list of straight constant-speed
   segments (≥ 10 m, heading change < 5°, speed variation < 20 %): start/end time, length, mean speed.
5. Power sanity on those segments: mean battery power (W) parked vs driving, per-side motor current vs speed;
   does power rise on visibly rougher ground (if surfaces can be told from the images)?
6. Images: ~10 frames per camera at different times (PNG, downsized) + the matching times; note surfaces seen.
7. Is there drone footage of the same ground? Ask the user: files, dates, altitude, camera, GPS/time stamps.

## Part D — what the research needs (judge each: OK / PROBLEM / MISSING, with the evidence)
- IMU ≥ 100 Hz with stable rate and gravity-consistent z; motor feedback and power at ≥ 10 Hz.
- Battery current AND voltage logged with clear units/signs (→ real Mp, which simulation cannot provide).
- Odometry good enough to place 1.5 m patches; GPS for matching drone images.
- Front camera pose from TF (the research compares drone view vs front view; camera pitch matters).
- Clock: robot vs laptop offset; bag header vs receive time.
- Straight constant-speed passes over different surfaces exist (how many, which surfaces).

## Part E — outdoor plan (prepare only; the human drives)
Write `OUTDOOR_PLAN.md`: the exact `ros2 bag record -s mcap` command with the real topic names (IMU, odom,
joint_states, motor feedback, power, MCU status, cameras compressed + camera_info, GPS, TF/TF static, cmd_vel/joy,
diagnostics; LiDAR only if disk allows), expected GB per minute, pre-departure checks (battery %, free disk, live
rates, clock sync, e-stop tested by the human), and the driving protocol: one constant speed (e.g. 1.0 m/s), straight
passes ≥ 15 m, surfaces smooth / gravel / grass / rough, ≥ 3 passes each in both directions, a few slow passes, no
turning inside a strip, a parked 2-minute idle-power recording at the start and end, a surface log (time + name +
photo) per pass; drone nadir footage of the same strips at a fixed altitude with GPS/time sync if a drone is used.

## Output
Folder `field_report_<YYYYMMDD>/` (home, or the USB drive the user names), ≤ ~200 MB: `FIELD_REPORT.md` (Parts A–D,
numbers, PROBLEM/MISSING list, uncertainties marked — never invent a value, write "not found"), `topics_live.csv`,
`topics_bag.csv`, `samples/*.csv`, `frames/`, `tf_frames.pdf` (or .gv), `robot.yaml` copy (no passwords), and
`OUTDOOR_PLAN.md`. Finish with the folder path and a 10-line summary: what works, what is missing, top 3 fixes.
