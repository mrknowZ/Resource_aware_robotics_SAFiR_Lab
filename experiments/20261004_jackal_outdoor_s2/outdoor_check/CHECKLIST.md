# Session 2 outdoor check — 2026-10-04 21:48 UTC, grass site
| Paper item | Signal | Value | Status |
|---|---|---|---|
| Vibration Mz | imu_0/data_raw | 50.01 Hz | OK (Nyquist 25 Hz) |
| Tip-over roll/pitch, Momega | imu_0/data | 48.98 Hz | OK |
| Patch geometry, v_real (wheel) | platform/odom | 50.00 Hz | OK (no slip info) |
| Motor energy | motors/feedback | 48.5 Hz | OK |
| Battery energy | mcu/status/power, bms/state | 1.00 / 1.00 Hz | OK (1 Hz) |
| v_ref | joy_teleop/cmd_vel | silent while idle | OK (publishes when driving) |
| Area A, d_min | lidar3d_0/velodyne_packets | 9.91 Hz (measured on robot; laptop lacks velodyne_msgs) | OK |
| True ground speed (GNSS) | gps_0/fix | 1.49 Hz, status 0 (fix), 45.379219 N -71.942717 W | OK (standalone, ~m error) |
| Front view | camera_0 compressed | node NOT running | PROBLEM (launch) |
| Aerial view | drone | not known | MISSING until drone details |
| Clock | robot - laptop | -3.489 s | PROBLEM (sync) |
| Battery | 26.41 V, 65.4 % | | OK, marginal (warn < 25 V) |
| Robot disk | 217 GB free | | OK |
| Recorder | none running | | OK |
| odom/filtered | not published | | note |
| Robot geometry, camera height/pitch, e-stop test | | | PENDING (human) |
