# Field report — Jackal j100_0751 — 2026-10-04

Collected on field laptop `ali-Lenovo-V14-G3-IAP` from about 20:58 to 21:10 UTC. Everything was read-only: nothing was published, and nothing on the robot was changed, launched or deleted.
**Repo note:** the input tables are release `field-outdoor-s1-20260926` → `jackal_outdoor_s1_20260926_clean_v1_tables.tar` (also on the robot at `~/field_data/20260926_outdoor_s1/clean_v1/`). Reproduce with `python3 scripts/field/check_outdoor_tables.py <extracted>/tables results/20260926_jackal_outdoor_s1/summary.json`. The `bag_extract/` and `frames/` paths below refer to the laptop copy; the frames are already in `results/20260926_jackal_outdoor_s1/frames/`. The raw 137 GB MCAP exists **only on the robot** (not backed up).

Raw evidence is in `live/` (hz logs, echoes, robot shell output, bag info). Bag numbers come from `analyze_bag.py`, an independent numpy recomputation saved to `bag_checks.json`. I re-derived them from the extracted tables and did not copy them from the earlier `clean_v1` report.

## A. Identity / connection
| Item | Value |
|---|---|
| Laptop | Ubuntu 22.04, ROS 2 Humble, `enp2s0` 192.168.131.100/24, **9.3 GB free (96 % used)** |
| Robot | `cpr-j100-0751`, 192.168.131.1, Ubuntu 22.04.5, ROS 2 Humble, ping 0.43 ms |
| Namespace / serial | `j100_0751` / `j100-0751` |
| ROS_DOMAIN_ID / RMW | unset on the laptop (domain 0, default RMW). Discovery works. The robot home folder has `fastdds_robot.xml` / `cyclonedds_robot.xml` (not inspected). |
| Robot disk / RAM / load | 217 GB free of 591 GB; 14 GB RAM available; load 0.4 |
| MCU | J100, firmware 1.0.0 |
| Clock now | **robot = laptop − 3.49 s** (5 SSH round trips, rtt ≈ 55 ms). Robot: "System clock synchronized: no", NTP active but no upstream; chrony not installed. |
| Clock on 2026-09-26 | robot header − GPS time_reference: median +0.33 s (p5 −0.13, p95 +0.76; NMEA second resolution) |
| Services | clearpath-robot, -sensors, -platform active |

**robot.yaml** (copy in `robot.yaml`, no secrets):
- Platform: PS4 controller; teleop scale 0.6 m/s (turbo 1.2); an `ekf_node` block (odom + imu_0 yaw-rate + gps_1 IMU).
- Sensors: Velodyne VLP16 (`parent: base_link`, **xyz/rpy all 0**, so the mount is not measured), and MicroStrain GQ7 `gps_1` on `rear_0_mount` (offset 0).
- **No camera entry.** The battery model is not declared.

## B. Live sensors (today)
Full table: `topics_live.csv`.
- **IMU** `sensors/imu_0/data_raw` / `data`: **50 Hz**, σ 6 ms, frame `imu_0_link`. Acceleration includes gravity (z ≈ 9.7). `data` is the Madgwick output.
- **Odometry** `platform/odom`: 50 Hz, wheels only. **No `odom/filtered` today** (it was present on 09-26).
- **joint_states**: 50 Hz, 4 wheels (rear_left, front_left, front_right, rear_right).
- **Motor feedback**: 50 Hz, left/right driver current (A), duty, temperatures, velocity, travel, fault.
- **Power** `platform/mcu/status/power`: **1 Hz**. V = [battery, 5 V, 12 V]; I = [total, computer, drive, user] (`clearpath_platform_msgs/Power`). Idle today: 26.9 V × 1.75 A ≈ 47 W.
- **E-stop**: no `emergency_stop` / `mcu/status/stop` topics visible today (they were recorded on 09-26).
- **Camera**: the RealSense **D435** (USB 8086:0b07, serial 138422074035; the non-"i" model, so **no IMU**) is on robot USB 3.2, but **no driver is running**. On 09-26 it was launched by hand (`realsense2_camera`, 640×480@30 RGB8 + Z16).
- **LiDAR**: VLP16, 9.9 Hz, scan with 898 beams.
- **GPS (corrected after a second check)**: the robot has **two** GPS configs.
  - `gps_0` = the platform NMEA receiver (`nmea_topic_driver`, started by clearpath-platform, frame `gps_0_link`). **It is running today** and publishes `gps_0/fix` with **status −1 (no fix)** because the robot is indoors. The first topic scan missed it because discovery was incomplete. This is the same receiver that produced the 09-26 data, so it is expected to work outside.
  - `gps_1` = MicroStrain GQ7 entry in robot.yaml. Its device `/dev/microstrain_main` does not exist (not on USB), and the driver exits at every boot. It was **not used on 09-26** either. It is optional: it would add RTK and a high-rate IMU if connected.
- **TF** (`tf_frames.pdf`): `imu_0_link` is published under **odom** (Madgwick) and also under chassis_link (URDF). The parent conflict was also flagged in the 09-26 QA. There is **no camera frame** relative to base_link.
- **Diagnostics**: only Wi-Fi `wlp3s0` disconnected.

## C. Existing recording — `~/field_data/20260926_outdoor_s1/20260926T175216Z_s1_lane20m_passes/bag` (on robot)
- **Storage and timing**: mcap, 37 × 4 GB files, **136.6 GiB**, 2026-09-26 17:52:22 → 18:38:16 UTC (2753.8 s), 2.34 M messages, 49 topics (`topics_bag.csv`).
- **Why it is so large**: raw `camera_0/color/image_raw` (82 k frames) plus `depth/image_rect_raw` (81 k), ≈ 46 MB/s, plus Velodyne `points` *and* `packets`.
- **Extraction**: an earlier extraction `clean_v1/` (651 MB) exists next to it, with CSV tables for all non-image topics, color MP4, 16-bit depth PNGs, LiDAR npz, a QA report and a lane analysis. I copied the tables and analysis (50 MB) to `bag_extract/`. The media was not copied.

**Rates and gaps** (header stamps):

| Stream | Rate | Gaps > 0.2 s | Max gap | Bag − header (median / p99) |
|---|---|---|---|---|
| odom | 49.98 | 0 | 0.06 s | 0.6 / 1.7 ms |
| imu_0 raw | 50.00 | 0 | 0.08 s | 11 / 25 ms |
| motor feedback | 49.98 | 0 | 0.05 s | 2.5 / 3.7 ms |
| joint_states | 49.98 | 0 | 0.06 s | 0.5 / 1.6 ms |
| power | 1.00 | (by design) | 2.0 s | 1.4 / 2.8 ms |
| bms/state | 1.00 | (by design) | 2.0 s | 2.3 / 4.2 ms |
| gps_0/fix | 2.58 | 2040 | **33 s** | 10 / 23 ms |

Header stamps are reliable for the proprioceptive streams. The IMU header is ≈ 11 ms earlier than receive time.

**Driving summary (wheel odometry):**
- 291.7 m driven; 561.8 s moving out of 2753.8 s.
- Speed: 493.5 s spent at 0.5–0.6 m/s; < 1 s above 0.8 m/s. Max commanded speed 1.2 m/s.
- Three operator-defined lanes (cone to cone) in `bag_extract/analysis/lane_passes.csv`, confirmed in odometry:

| Pass | UTC | Length | Speed | Heading | Battery P (1 Hz) | I left / right | Motor T max |
|---|---|---|---|---|---|---|---|
| P1 out | 18:12:12–18:13:46 | 50.6 m | 0.536 ± 0.014 | 89.5° | 84.3 ± 14.1 W | 0.31 / 0.68 A | 36.4 °C |
| P2 out | 18:30:27–18:32:14 | 58.0 m | 0.538 ± 0.014 | 105.8° | 94.2 ± 18.4 W | 0.34 / 0.69 A | 40.8 °C |
| P3 return | 18:35:14–18:36:46 | 50.0 m | 0.540 ± 0.016 | −90.1° | 99.2 ± 21.6 W | 0.38 / 0.78 A | 42.4 °C |

- Under the strict criterion (heading within 5° of the segment start, speed within ±20 %, ≥ 10 m), the lanes break into 4 segments of 11.8–17.4 m. The heading drifts slowly along each 50 m lane.

**Power:**
- Parked: 63.4 W. Moving (> 0.3 m/s): 99.4 W.
- MCU drive current: 0.22 A parked vs 1.21 A moving.
- BMS current matches MCU total current (r = 1.00). Battery went 28.77 → 28.48 V, 92.1 → 87.7 %.
- **No negative current** anywhere (min total 1.86 A, drive 0.19 A, motor 0.08 A), so the regeneration sign is unobserved.
- Sum of the 50 Hz per-side motor currents vs the 1 Hz MCU drive current: r = 0.80 on 1 s means, median ratio 0.97. **The 50 Hz motor currents are a usable high-rate power proxy:** P ≈ V_batt × (I_L + I_R).
- The right motor draws ≈ 2× the left on every pass, a consistent asymmetry (road camber or a mechanical cause; unknown).
- Power rises P1 → P3 (84 → 99 W) together with motor temperature, on the same surface. This is drift or heading-dependent, **not a surface effect**.

**Vibration** (earlier analysis, band 1–20 Hz, 2 s windows): median a_z band RMS 0.29–0.30 m/s² on every pass, ≈ 730× the parked level. The three passes are statistically indistinguishable, which is consistent with one surface.

**Images**: `frames/P{1,2,3}_{start,end}.jpg`. All passes are on **cracked asphalt road with a yellow centre line**, the only surface. The camera is low and nearly level: the horizon is mid-frame and the upper ~45 % is sky. Only 6 frames were pulled, not ~10; the MP4 on the robot has all of them.

**GPS (`gps_0`, NMEA, 09-26)**: status 0 (standalone, no RTK) on all 7035 fixes; σ ≈ 3.8 m (cov 14.1 m²); gaps up to 33 s. Mean position 45.37898 N, −71.94272 W. The plotted track zig-zags by metres across lanes that are straight in odometry. `gps_0` is the platform NMEA receiver (`nmea_topic_driver`). On 09-26 the driver logged many "invalid checksum" warnings (partial sentences), which probably explains part of the gaps.

**Drone footage**: unknown, please tell me (files, date, altitude, camera, GPS/time).

## D. Research readiness
| Need | Verdict | Evidence |
|---|---|---|
| IMU ≥ 100 Hz, stable, gravity z | **PROBLEM** | 50 Hz, stable (0 gaps), z = 9.66 parked. Nyquist is 25 Hz, so the paper's 1–30 Hz Mz band is impossible; the earlier analysis used 1–20 Hz. The D435 has no IMU. The GQ7 IMU is high-rate but disconnected (it would need to be connected and configured, rate unverified). |
| Motor feedback ≥ 10 Hz | **OK** | 50 Hz, 0 gaps |
| Battery V and I, units/sign | **PARTIAL** | Labelled V and I (and BMS) but only 1 Hz. Workaround validated above (50 Hz motor currents × V_batt, ratio 0.97). Regeneration sign never observed. |
| Odometry for 1.5 m patches | **OK** | 50 Hz, 0 gaps; `odom/filtered` recorded on 09-26. Drift unquantified. |
| GPS for drone matching | **PROBLEM (accuracy)** | gps_0 works outdoors but is standalone: σ ≈ 3.8 m, 33 s gaps, NMEA checksum errors. Use odometry for patch geometry and GPS only for coarse geo-anchoring, plus cones/GCPs visible from the drone. Optional: connect the GQ7 for RTK. |
| Front camera pose / pitch | **MISSING** | no camera in URDF/TF; camera nearly level (half sky) |
| IMU pose in TF | **PROBLEM** | imu_0_link double parent (odom vs chassis_link) |
| Clock | **PROBLEM (today) / OK (09-26)** | today robot −3.49 s vs laptop, unsynced; 09-26 within ≈ 0.3–0.8 s of GPS |
| Straight constant-speed passes over different surfaces | **PROBLEM** | 3 passes (2 out, 1 back) of 50–58 m at 0.54 m/s, **all on one surface (asphalt)**. No surface contrast, so the cost labels cannot be validated. |
| Data volume | **PROBLEM** | raw images, 137 GB / 46 min. Use compressed images + packets (`OUTDOOR_PLAN.md`). |

## PROBLEM / MISSING list (priority order)
1. Only one surface in the existing data, so new passes on gravel, grass and rough ground are needed.
2. IMU 50 Hz caps the vibration band at 25 Hz. Document the deviation (1–20 Hz) or get the GQ7 IMU working.
3. No camera pose, and the camera points at the horizon. Mount it tilted down, measure the pitch, and add it to URDF/TF.
4. GPS accuracy: gps_0 is standalone (metre-level error). Anchor the strips with cones/GCPs visible in drone images; optionally connect the GQ7 for RTK.
5. Power at 1 Hz: use the 50 Hz motor-current proxy; record both.
6. Clock unsynced (−3.5 s today): sync the robot to the laptop before recording.
7. imu_0_link TF conflict; lidar/GPS mount offsets are zero placeholders.
8. Laptop disk 9.3 GB free: record on the robot (217 GB free).

## Uncertainties
- Whether `odom/filtered` came from the robot.yaml EKF (not running today) is unknown.
- The right/left current asymmetry is unexplained.
- The regeneration sign is unobserved.
- The camera mount height and pitch are not measured; I estimated them from the image only.
