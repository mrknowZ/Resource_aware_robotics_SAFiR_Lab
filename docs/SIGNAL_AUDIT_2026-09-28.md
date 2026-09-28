# Signal audit — Fortin et al. (arXiv 2409.18253) reproduction on the Jackal `/j100_0751`

**Date:** 2026-09-28 · **Mode:** read-only. No robot motion, no publishing, no driver/CUDA changes, nothing under
`/opt/ros` or `/etc/clearpath` edited · **Auditor machine:** `holetown-desktop` (eduroam, 10.236.146.193)

**Status key.** **VERIFIED** means proven by the command/output cited. **VERIFIED (historical)** means proven from
the 2026-09-14 physical recording, not live today. **NOT FOUND** means searched and absent. **UNKNOWN** means it
could not be established from this machine.

## 0. Why most live checks are UNKNOWN
The robot is not reachable from the desktop, so `ros2 topic hz`, a live 30 s sample, `chronyc` and driver configs
on the robot could not be run.
- `ros2 topic list` (domain 0, fastrtps) → 2 topics, none under `/j100_0751`.
- `ping -c2 192.168.131.1` → 100 % loss.

The robot network is 192.168.131.0/24 (robot 192.168.131.1, field laptop 192.168.131.100 over Ethernet, from the
recording manifest). Live checks must run on the field laptop.

**Best available physical evidence:** the stationary bag
`/home/holetown/jackal_field_validation_06c944c/rosbags/20260914T185302Z_j100_0751_stationary_final`.
- It lasts 87.0 s and was recorded on the field laptop from robot `cpr-j100-0751`.
- Its sha256 `6747fd74…3f1a` matches the one recorded on 2026-09-14.
- It was analysed with `scripts/field/bag_signal_audit.py` and `scripts/field/bag_tf_dump.py`. Raw outputs are in
  `results/20260928_signal_audit/`.
- Every bag inside the repo (`rosbags/`) is either the simulated `/j100_0000` or the empty 2026-09-21 field bag
  (2 `/tf_static` messages).

---

## 1. UAV
| Item | Status | Value / evidence |
|---|---|---|
| Model (project UAV) | VERIFIED (user-reported only) | DJI Mini 5 Pro — `docs/reference/FIELD_EQUIPMENT.md` ("user-reported; no physical inspection"). No flight file from it exists on this machine. |
| Other DJI imagery on this machine | VERIFIED | `~/Downloads/DJI_20240705091849_0001_Z.JPG`, `DJI_20250708122503_0114_Z.JPG`: EXIF `Model: ZH20T` (DJI **Zenmuse H20T** zoom payload, e.g. on an M300), 5184×3888, focal 50.8 / 119.9 mm. **Not a Mini 5 Pro.** Possibly the colleague's footage — unverified. |
| Sensor, resolution | VERIFIED (DJI spec page, fetched 2026-09-28) | "1-inch CMOS, 50MP Effective Pixels"; max photo "8192×6144" — https://www.dji.com/au/mini-5-pro/specs |
| Lens FOV / focal | VERIFIED (spec page) | FOV 84°, "Format Equivalent: 24 mm", f/1.8. Physical focal length and sensor mm size are not on the page → UNKNOWN. |
| 4K video modes | VERIFIED (spec page) | 3840×2160 @ 24/25/30/48/50/60/120 fps (H.264/H.265) |
| Gimbal nadir | VERIFIED (spec page) | Controllable tilt −90° to +55° (mechanical −135° to +80°) → straight down is possible. |
| Max hover time | UNKNOWN | Not on the spec page. Max **flight** time 36 min (standard battery) / 52 min (Plus battery) — VERIFIED (spec page). |
| Telemetry log (GPS, altitude, gimbal, timestamps); SRT/CSV/flight log | UNKNOWN | Not on the spec page; no Mini 5 Pro video/SRT/log file on this machine. `docs/guides/JACKAL_OUTDOOR_CAPTURE.md:139-140`: "No DJI SDK or telemetry export capability is assumed." To verify: record 10 s and look for a `.SRT` beside the `.MP4`, and export the flight record. |
| Follow/hover over a moving target | UNKNOWN | No tracking feature on the spec page. The runbook forbids ActiveTrack for capture (`JACKAL_OUTDOOR_CAPTURE.md:135-137`). The plan is pilot-held hover. |
| Flight permissions / restrictions | NOT FOUND | No permission, licence or flight-rule document in the repo (grep: permission/licen/Transport Canada/geofenc). Takeoff weight 249.9 g (spec page); local rules must be confirmed by the pilot. |

**Expected GSD** (derived, with stated assumptions — not measured):
- The 84° diagonal FOV applies to the 4:3 photo frame, so the horizontal FOV is 2·atan(tan 42° × 0.8) = 71.5°.
- The ground width at height H is W = 1.4406·H.
- The 4K figure *assumes* that video uses the full sensor width; any video crop would make the GSD finer. This is
  unverified.

| Altitude | Ground width | GSD photo (8192 px) | GSD 4K video (3840 px, assumption) | Paper's 1.5 m patch in 4K video |
|---|---|---|---|---|
| 5 m | 7.2 m | 0.088 cm/px | 0.19 cm/px | ≈ 800 px |
| 10 m | 14.4 m | 0.18 cm/px | 0.38 cm/px | ≈ 400 px |
| 15 m | 21.6 m | 0.26 cm/px | 0.56 cm/px | ≈ 270 px |

## 2. IMU
| Item | Status | Value / evidence |
|---|---|---|
| Topic, type | VERIFIED (historical) | `/j100_0751/sensors/imu_0/data`, `sensor_msgs/msg/Imu` (bag metadata) |
| Rate | VERIFIED (historical) | 50.00 Hz from header stamps (4353 msgs over 87.0 s, 4353 unique stamps, max gap 21 ms). The manifest records "observed_rate_hz 50.2". **Not re-measured live** (robot unreachable). |
| frame_id | VERIFIED (historical) | `imu_0_link` |
| Hardware model | UNKNOWN | `config/field/j100_0751_recording.json` → `"imu": "UNVERIFIED"`; `FIELD_EQUIPMENT.md`: "Model not yet supplied". |
| Driver name + config, DLPF/bandwidth | UNKNOWN | No driver config in the repo; it can only be read on the robot (e.g. `/etc/clearpath/robot.yaml`, `ros2 param dump`). |
| Raw or filtered | UNKNOWN (evidence below) | Orientation is populated (q ≈ (0.016, −0.006, −0.530, −0.848)) with a **zero** orientation covariance, and the same rotation is published as a TF `odom → imu_0_link`. Something fuses orientation, so the driver or a filter is not purely raw. The acc-z noise spectrum is **not** concentrated at low frequency: power fraction 0–1 Hz 2.8 %, 1–5 Hz 9.4 %, 5–10 Hz 45.8 %, 10–15 Hz 21.2 %, 15–20 Hz 10.5 %, 20–25 Hz 10.4 %. There is no sign of a low-pass cut-off below 25 Hz, but this does not prove absence of filtering. |
| Stationary sample (87 s, historical; a live 30 s sample was not possible) | VERIFIED (historical) | accel mean (x, y, z) = (−0.287, −0.231, **9.694**) m/s², std = (0.048, 0.024, **0.0286**). Gyro mean (x, y, z) = (0.00288, **−0.0408**, 0.00225) rad/s, std = (**0.00048**, **0.00134**, 0.00056). Reported covariances: angular velocity 1.10e-6, linear acceleration 1.54e-3. |
| Notable | VERIFIED (historical) | Gyro-y bias −0.041 rad/s (−2.3 °/s) while stationary. The accel x/y offsets equal about 2.2° tilt or a bias. `imu_0_link` has **two TF parents** (`chassis_link` static and `odom` dynamic) — `results/20260914_field_desktop_validation/validation.json`. |
| Nyquist consequence | VERIFIED (arithmetic) | 50 Hz → Nyquist 25 Hz. The paper's 1–30 Hz Mz band is impossible; the usable band is ≈ 1–20 Hz. `config/field/j100_0751_recording.json` still says `"label_band_hz": [1.0, 30.0]` — **inconsistent**. |

## 3. Battery / power
| Topic | Status | Type, rate, fields |
|---|---|---|
| `/j100_0751/platform/bms/state` | VERIFIED (historical) | `sensor_msgs/msg/BatteryState`, 1.00 Hz, frame `base_link`. Populated: voltage 25.97–26.01 V; current **+1.84 … +1.92 A**; charge 7.60–7.62 Ah; capacity = design capacity 12.8 Ah; percentage 0.593–0.595; power_supply_status 2 (DISCHARGING), health 1, technology 2, present true. temperature = NaN. |
| `/j100_0751/platform/mcu/status/power` | NOT FOUND (historical) / UNKNOWN (live) | Not in the bag; the manifest notes "diagnostics/MCU power discovery unstable". |
| `/j100_0751/motors/feedback` | NOT FOUND (historical) / UNKNOWN (live) | Not in the bag. |
| Other candidates | UNKNOWN | A live `ros2 topic list` on the laptop is needed. |
| Sign convention | VERIFIED (historical) | Current is **positive while DISCHARGING**. The `sensor_msgs/BatteryState` definition says current is negative when discharging, so this driver's sign is inverted relative to the ROS convention; account for it in any Mp computation. |
| Total vs motor-only | UNKNOWN (evidence suggests total) | Stationary, motors idle: 1.87 A × 26.0 V ≈ 48.6 W. A motor-only current would read ≈ 0 with the motors idle. A load comparison (idle vs lidar/compute load) was **not** possible (robot unreachable, and the bag has one condition only). |

## 4. GNSS
| Item | Status | Value / evidence |
|---|---|---|
| Topic, rate | VERIFIED (historical) | `/j100_0751/sensors/gps_0/fix`, `sensor_msgs/msg/NavSatFix`, 10.0 Hz, frame `gps_0_link` |
| Fix status, covariance | VERIFIED (historical) | All 870 messages: status −1 (NO_FIX), service 1 (GPS), covariance type 0 (unknown), latitude/longitude/covariance NaN. The recording site was probably indoors; an outdoor fix is UNKNOWN. |
| Receiver model | UNKNOWN | Not recorded. The TF tree contains **two** GNSS frames: `gps_0_link` (chassis, xyz −0.180, 0.126, 0.181) and `gps_1_link` (rear mount), so there may be two antennas or receivers. Unverified. |
| RTK capable / base station | UNKNOWN | No evidence in the repo or the bag. |

## 5. Timing
| Item | Status | Value / evidence |
|---|---|---|
| Who stamps what | VERIFIED (historical), partial | The recorder ran on the field laptop; the stamps come from the robot. Median (laptop receipt − header stamp): IMU **+8.0 ms** (1.4…21.2), GPS +12.9 ms (−6.8…23.2), lidar scan **−1.6 ms**, odom **−8.5 ms** (−10.2…−7.2), BMS −6.1 ms. Negative values mean the header time is *later* than the laptop receipt, so the robot-side clock(s) run ahead of the laptop by ≥ ~8–10 ms, or are stamped in the future. The clocks are not identical; which device stamps each topic (robot PC, MCU, VLP-16 GPS-PPS) is UNKNOWN. |
| chrony / PTP running | UNKNOWN | Robot and laptop not reachable; no config in the repo (grep chrony/ptp/ntp: nothing). |
| Drone ↔ robot sync | UNKNOWN | No shared clock. The runbook plans a visible sync event. |

## 6. Cameras / TF
| Item | Status | Value / evidence |
|---|---|---|
| D435 intrinsics | NOT FOUND | No `camera_0` topic or `CameraInfo` in any physical recording; the manifest says "camera unavailable". |
| `camera_0` → `base_link` | NOT FOUND | Not in the 2026-09-14 TF tree (`results/20260928_signal_audit/bag_20260914_tf_edges.txt`). The mounts present are front_0_mount (+0.12 m) and rear_0_mount (−0.12 m) on default_mount (chassis +0.184 m). |
| Chessboard calibration in repo | NOT FOUND | Only plan/protocol mentions (`EXPERIMENT_PROTOCOL.md`, `M1_M3_EXECUTION.md`); no calibration file. |
| Other TF facts | VERIFIED (historical) | `lidar3d_0_link` sits at base_link (0, 0, 0) — looks like a placeholder, not a measured VLP-16 mount. The odom→base_link TF is non-zero (1.261, −0.145) while the manifest says the odom topic pose "remained exactly zero", so two different odometry sources exist. The imu_0_link two-parent conflict is in §2. |

## 7. Robot
| Item | Status | Value / evidence |
|---|---|---|
| Wheelbase / track / wheel radius | VERIFIED | Robot TF (historical): wheels at x ±0.131, y ±0.188 → wheelbase 0.262 m, track 0.376 m. Matches the installed `/opt/ros/humble/share/clearpath_platform_description/urdf/j100/j100.urdf.xacro` (wheelbase 0.262, track 0.37559, wheel_radius 0.098). |
| Footprint | VERIFIED (repo config) | Nav2 footprint 0.508 × 0.432 m (±0.254, ±0.2159) — `ros2_ws/src/resource_aware_bringup/config/j100_nav2.yaml:150` |
| Max / typical speed (current config) | UNKNOWN (installed defaults VERIFIED) | Installed defaults `clearpath_control/config/j100/control.yaml`: linear.x max 2.0 m/s, angular.z max 4.0 rad/s. The robot's live config is unknown. |
| Fixed-speed teleop mode | NOT FOUND | Installed teleop (`teleop_ps4.yaml`, `teleop_logitech.yaml`) is proportional: scale_linear 0.4 m/s, turbo 2.0 m/s, enable button 4. No fixed-speed mode; constant speed must come from the operator. |

## 8. Recording
| Item | Status | Value / evidence |
|---|---|---|
| Scripts / config | VERIFIED | `scripts/record_jackal_outdoor.sh` → `scripts/field/record_outdoor.py` (modes describe/preflight/record/audit); topics in `config/field/j100_0751_recording.json`. **Required** topics: imu (≥ 40 Hz), odom, **lidar3d_0/points** (PointCloud2), **camera_0 RGB + depth + CameraInfo**, tf, tf_static, battery. Optional: gnss, scan, diagnostics, cmd_vel. |
| Bag splitting | VERIFIED | `record_outdoor.py:331` `--max-bag-size 2147483648` (2 GiB) — under the 4 GB VFAT limit. |
| Target disk / filesystem | UNKNOWN for the field laptop (its default output is `<repo>/rosbags`) | Desktop: `/` ext4, 1.9 T, **99 G free (95 % used)**. External `sda` at `/media/holetown/F0FD-3C17` is **VFAT, 21.8 T** — 4 GB per-file limit (the 2 GiB split keeps bags safe; other large files will not). |

## 9. Repo state
- **`docs/status/CURRENT_STATUS.md` (2026-09-21):**
  - The equipment list is user-confirmed.
  - The passive recorder requires real messages and snapshots its configs.
  - The 2026-09-21 outdoor bag is unusable (2 messages).
  - Status of the simulation work: `docs/status/PROJECT_STATUS_2026-09-26.md`, where the simulated positive control passed.
- **`docs/plans/PHASES.md` (2026-09-20):**
  - M1 sensor/capture readiness: in progress.
  - M2 labelled patches and M3 ResNet18: software fixture-tested; research data blocked.
  - M4 DINO comparison: listed "not implemented", but it was implemented afterwards (see the 2026-09-26 status).
  - M5 and M6 not complete.
  - Original Phase 1 is not passed.
- **`docs/status/DECISIONS.md`:** D-001 to D-015 (classical frontier planning first; local safety authority stays with Nav2; HERCULES only, D-012; include DINOv3 in the paper feature comparison, D-015).
- **`docs/status/EXPERIMENT_PROTOCOL.md`:** start with a bounded stationary recording; verify rates, TF, timestamps and storage; moving datasets need human approval; predeclared model comparisons with grouped splits.
- **Label code:** `ml/terrain_costs/labels.py` has `compute_mz` (Welch, configurable band) and `compute_momega`. **Mp: NOT FOUND** (no power-label function). Tests: `ml/terrain_costs/test_labels.py` — **23 passed** (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q ml/terrain_costs/test_labels.py`, 2026-09-28).

---

## Blockers for a first outdoor pilot recording (ranked)
1. **Required topics were missing in the last physical recording.** The D435 was absent (no `camera_0` topics, no camera TF) and there was no PointCloud2 (only LaserScan). The recorder marks both *required*, so its preflight will block. Before the outing, decide whether a **vibration-only pilot** is acceptable, and record that as a config decision (not a silent loosening), or make the camera and point cloud publish.
2. **IMU limits:**
   - the rate is 50 Hz, so the label band is ≤ ~20 Hz;
   - the config still says 1–30 Hz, so fix `label_band_hz` in `config/field/j100_0751_recording.json` before labelling;
   - the IMU model, driver and filtering are unknown;
   - the gyro-y bias is −0.041 rad/s;
   - `imu_0_link` has two TF parents.
3. **No position reference good enough for patches.** GNSS had no fix (NaN), and there is no RTK or base-station evidence, so the drone-image ↔ robot registration needs a marker on the robot (the paper's ArUco approach) or RTK.
4. **Drone logging unknown.** Verify, with a 10 s test flight, whether the Mini 5 Pro writes SRT/telemetry (altitude, gimbal, time). Without it, altitude and time sync rely on the marker and a visual sync event.
5. **Clock sync unknown.** Robot stamps lead the laptop's clock by about 8–10 ms, and chrony/PTP status is unknown. Check `chronyc tracking` on the robot and the laptop before recording.
6. **Live access.** All live checks (rates, the 30 s stationary sample, topic list, driver params) must run on the field laptop connected to 192.168.131.0/24. The desktop cannot reach the robot.
7. **Storage.** The field laptop's disk is unknown. The desktop has only 99 GB free, and the external drive is VFAT (4 GB per file; bags split at 2 GiB are fine).
8. **Flight permissions** for the site are undocumented. The pilot must confirm local rules.
9. **Power metric (Mp) only:** the current sign is inverted relative to ROS, and total vs motor-only is unconfirmed. This does not block an Mz/Mω pilot.

**Commands to run on the field laptop** to turn UNKNOWN into VERIFIED (read-only; do not run anything that commands motion):
- `ros2 topic list | grep j100_0751`
- `ros2 topic hz /j100_0751/sensors/imu_0/data`
- `timeout 30 ros2 bag record -o imu30 /j100_0751/sensors/imu_0/data`, then run `scripts/field/bag_signal_audit.py` on it
- `ros2 topic echo --once /j100_0751/platform/bms/state`
- `chronyc tracking` (laptop and robot)
- On the robot: `cat /etc/clearpath/robot.yaml`
- `python3 scripts/field/record_outdoor.py preflight --output /tmp/preflight.json`

## Addendum — evidence from the 2026-09-26 outdoor session (added 2026-09-28)

The audit above used the 2026-09-14 bag. The 2026-09-26 outdoor recording
([results](../results/20260926_jackal_outdoor_s1/README.md)) changes these items; the original text is kept.

| Item | Now | Evidence |
|---|---|---|
| GNSS fix | VERIFIED outdoors: GGA quality 1 (standalone), median HDOP 0.94, 10 sats, 7 035 fixes. The built-in receiver's NMEA reaches ROS fragmented; reassembled offline, all checksums valid. MicroStrain GQ7 driver exits at boot (no `/dev/microstrain_main`) | `results/20260926_jackal_outdoor_s1/qa_report.json`, `gnss_local_enu.csv` |
| D435 topics / intrinsics | VERIFIED when the driver is launched manually: color 640×480 fx 608.02 fy 606.80 cx 324.75 cy 245.73; depth 640×480 fx=fy 381.84 cx 321.52 cy 236.60 (plumb_bob). `camera_0 → base_link` still **NOT FOUND** (no camera in `robot.yaml`) | release tables `sensors__camera_0__*__camera_info.csv.gz` |
| PointCloud2 | VERIFIED: `lidar3d_0/points` 10 Hz, 27 162 messages | `experiments/20260926_jackal_outdoor_s1/session_meta/bag_info.txt` |
| `platform/motors/feedback`, `mcu/status/power` | VERIFIED present: 50 Hz and 1 Hz | same |
| Teleop speed | `robot.yaml` overrides `scale_linear.x` to 0.6 (turbo 1.2); measured full-stick straight speed 0.536–0.540 m/s | `session_meta/robot.yaml.snapshot`, `lane_passes.csv` |
| IMU TF conflict cause | VERIFIED: generated `imu_filter.yaml` keys params under `imu_filter_node`, but the node is `imu_filter_madgwick`, so `publish_tf: False` never applies (live `publish_tf=True`) | `results/20260926_field_readiness/README.md` |
| Laptop storage | Field laptop 234 GB disk, 97 % full (7–8 GB free) | readiness check |
| Clock | Robot NTP-synchronised (`timedatectl`); `chronyc` not installed on the robot | readiness check |
