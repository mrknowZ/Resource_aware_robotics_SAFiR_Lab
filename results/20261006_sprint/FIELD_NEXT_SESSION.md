# Operator checklist for the next real Jackal terrain session

**Purpose:** test whether Mz and Mω distinguish real surfaces after controlling speed, direction, site and day. Previous evidence: session 1 asphalt (2026-09-26), session 2 sloped grass (2026-10-04), one site and date per surface. A human operates the Jackal and DJI drone. This document issues no motion command.

## Before leaving

1. Select at least two Jackal-safe surfaces in one area and mark repeated lanes that cross a boundary if possible. Record surface boundaries, slope direction, ground condition and weather. Repeat at more than one site per surface when feasible. Reserve a matched asphalt lane for every field day.
2. Charge the PS4 controller and carry its USB cable (session 2 ended when its battery died). Confirm field-laptop free space for the intended bag rate plus margin. Prepare mirrored backup and checksums.
3. Measure and record D435 height, forward position and pitch relative to `base_link`; check that intrinsics, `camera_info` and the mount transform agree. Place and measure ground markers/cones for each lane. Record robot marker height and position if used for aerial tracking.
4. Verify clocks on robot, laptop and camera. Session 2 robot time was about 3.49 s behind the laptop. Record visible stop/go sync events at beginning and end of each drone video, plus GPS time-reference messages. Never align streams using DJI filenames alone.
5. Preflight the exact topic names, message types and rates on the live robot. Require raw IMU ~50 Hz; RGB ~30 Hz; LiDAR packets/points ~10 Hz; wheel/filtered odometry ~50 Hz; command, motor feedback, MCU power, BMS, GNSS, `camera_info`, `/j100_0751/tf` and `/j100_0751/tf_static`. Verify dynamic TF is **actually recorded after 30 seconds** with appropriate QoS; session 2 recorded zero dynamic TF messages. Confirm one parent for `imu_0_link` and no unexpected frame conflict. Do not treat a topic list as proof messages reached the bag.

## Recording protocol

1. Save a session manifest with robot ID, site, UTC start, bag path, sensor configuration, camera calibration, lane geometry, surface labels and operator notes. Capture at least one minute parked with motors on at start and end for idle-power and IMU reference.
2. Use a fixed safe joystick mode near the measured 0.54 m/s baseline for the core comparison. Record actual command and independent motion. Interleave surface order across rounds, and repeat each lane in both directions. Keep turns, stops and slips as flagged events; do not silently drop them.
3. Aerial camera: keep the whole lane and markers visible with adequate margin; log video file, height, orientation, start/end sync events and whether the robot marker was visible. If no drone is available, record the ground-only experiment honestly and leave aerial claims open.
4. Note every aborted, stalled, slow, turning or interrupted run, with its reason. Preserve all files. After the recording, inspect message counts, header monotonicity, gaps, TF messages, video coverage and checksums before leaving the site.

## Offline acceptance and analysis

- Use raw IMU timestamps and a declared 1–20 Hz label band at 50 Hz. The paper's 1–30 Hz band requires a verified faster sensor. Compute `Mz = ln(1 + band power)` and Mω with the same code and window rules for every session.
- Define the spatial unit separately: 1.5 m image patch, 0.3 m patch spacing, at least 2 s label window, and 2.5 m trajectory-outcome segment. These are not interchangeable.
- Estimate real ground motion from a marker track, RTK or another independently validated method. Wheel odometry alone cannot establish slip or true speed loss. Inspect GNSS quality and covariance before using it for position.
- Fit all normalization and surface baselines on training runs only. Hold out whole runs and whole sites; keep overlapping patches/windows from one run in the same split. Compare surface type with a constant predictor before training image models. Cluster intervals by independent run/site; report their small number.
- For aerial labels, require measured marker reprojection error, frame-to-robot clock residual and ground-camera calibration error. Reject misregistered patches by a fixed criterion before looking at model results. Record all excluded samples and why.
- Battery energy is `integral(V*I dt)` plus a separately stated idle baseline only when the sign and units of current are verified. Do not add idle energy twice. Keep motor-derived energy as a different quantity.

Outputs: raw capture and operator notes under `experiments/`, clean dataset under `datasets/`, quality report and evaluations under `results/`. Physical motion, emergency-stop checks and controller actions are performed by the operator under the local field procedure.
