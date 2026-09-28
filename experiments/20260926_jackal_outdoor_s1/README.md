# Jackal outdoor session 1 — 2026-09-26 (real robot, paved road outside 3IT, Sherbrooke)

First outdoor real-sensor recording for the UAV-assisted terrain-awareness reproduction.
All motion was **human joystick teleoperation**; no AI-issued motion commands
(`lane_drive_operator.py` was prepared but never run — no pass log exists).

| Field | Value |
|---|---|
| Date / time (UTC) | 2026-09-26, recording 17:52:16.75 → 18:38:16.90 (bag 17:52:22.7 → 18:38:16.5, 2753.8 s) |
| Git commit (tools) | recording script and dashboard written in-session; committed on branch `field/outdoor-s1-20260926` (this commit) on top of `b603b11` |
| Robot | Clearpath Jackal J100 `cpr-j100-0751`, namespace `/j100_0751`; `robot.yaml` snapshot in `session_meta/` |
| Sensors recorded | IMU `imu_0` raw+filtered 50 Hz, wheel+EKF odometry 50 Hz, motor feedback 50 Hz, D435 color+depth 640×480 30 Hz (driver started standalone, not via robot.yaml), VLP-16 points/packets 10 Hz, built-in GPS (NMEA via MCU) ~1 Hz, BMS 1 Hz, TF, joystick, diagnostics |
| Environment | Paved asphalt road outside 3IT ("David Road", user), dry, clear/partly cloudy (camera frames), autumn |
| Lane | Start cone 45.3789861, −71.9426932; end cone 45.3787749, −71.9432168 (standalone GNSS averages, see `lane_markers.json`). GNSS start→end 47.2 m @ 240°; odometry straight passes 50–62 m. **Tape length not measured.** Scenario name says "20m" but the driven lane was ~60 m |
| Planner | None: human teleop, PS4 joystick, normal (non-turbo) full stick |
| Parameters | teleop `scale_linear.x` 0.6 → measured 0.536–0.540 m/s on straight passes (SD 0.014–0.016) |
| Path length | Straight lane passes (trimmed to ±15° heading, v ≥ 0.3 m/s): P1 50.55 m, P2 58.01 m, P3 49.96 m; untrimmed motion segments in `results/…/motion_segments.csv` |
| Mission time | 45.9 min recorded; ~9 min moving |
| Area coverage | n/a (lane passes) |
| Energy | BMS voltage start/end in `results/…/summary.json`; BMS current sign convention unverified (see `docs/SIGNAL_AUDIT_2026-09-28.md`) — no energy claim |
| CPU / GPU / RAM / temperature | Not measured during recording (null). Robot: 8-core CPU, 15 GB RAM, GTX 1650 4 GB |
| Success / failure | Capture **success with deviations** (below). Recording closed cleanly; 2 342 690 messages, 137 GB MCAP |
| Raw data location | Robot only: `~/field_data/20260926_outdoor_s1/20260926T175216Z_s1_lane20m_passes/bag/` (37 × ~4 GB MCAP). Not on GitHub |

## Deviations from `docs/plans/JACKAL_OUTDOOR_SESSION1_PLAN_2026-09-26.md`

1. Recorded with plain `ros2 bag record -a` (MCAP; image_transport copies excluded) on the **robot**, not the validating `record_outdoor.py` on the laptop: preflight was blocked (IMU TF conflict, camera not configured) and laptop disk was 97 % full. Offline QA replaces the recorder's postflight (`results/…/qa_report.json`).
2. **TF conflict present**: `imu_0_link` has parents `chassis_link` (static) and `odom` (imu_filter_madgwick `publish_tf` default; see `results/20260926_field_readiness/`). Raw IMU values are unaffected.
3. D435 driver launched manually (`rs_launch.py`, `camera_namespace:=j100_0751/sensors camera_name:=camera_0`); **no camera extrinsics** in the URDF. Camera stopped delivering frames at 18:37:44 UTC (after the lane passes; realsense log in `logs/`).
4. One surface only (asphalt). Two outbound + one return straight pass; no shuffled second surface, so surface separation (plan C3) is **not testable** from this session.
5. GNSS is the Jackal's built-in NMEA receiver (fragmented sentences reassembled offline; GGA quality 1, standalone). The MicroStrain GQ7 was not connected.
6. Drone capture: none recorded/imported for this session (unconfirmed with user).

## Timeline (UTC; from `event_log.txt`, dashboard logs and odometry)

| Time | Event |
|---|---|
| 17:3x | Start cone GNSS averaged 90 s (`start_point_gga_raw.txt`) |
| 17:47:40 | D435 driver started on robot |
| 17:52:16 | Recording started |
| 18:11:53 – 18:13:46 | Pass 1 outbound (straight part 18:12:11.9 – 18:13:46.3) |
| 18:14 – 18:17 | Repositioning/return with turns |
| 18:30:26 – 18:32:22 | Pass 2 outbound (straight part to 18:32:14.4), U-turn at end |
| ~18:33 | End cone GNSS averaged 60 s (`end_point_gga_raw.txt`) |
| 18:34:51 – 18:36:46 | Pass 3 return (straight part 18:35:13.5 – 18:36:46.2), then continued ~30 m with turn |
| 18:37:44 | Camera frames stop |
| 18:38:16 | Recording stopped (user "stop everything") |

## Files

- `session_meta/`: session.json, stop.json, bag_info.txt (per-topic counts), topics_at_start.txt, robot.yaml.snapshot, record.log
- `logs/`: RealSense driver log, extraction logs, live dashboard pass logs, RViz/dashboard logs
- `lane_markers.json`, `start_point_gga_raw.txt`, `end_point_gga_raw.txt`, `gps_peek_readonly.py`, `event_log.txt`
- Analysis and figures: [`results/20260926_jackal_outdoor_s1/`](../../results/20260926_jackal_outdoor_s1/README.md)

## Reproduce

```bash
# on the robot (read-only on the bag)
python3 scripts/field/extract_outdoor_session.py tables --bag <session>/bag --out clean_v1
python3 scripts/field/extract_outdoor_session.py media  --bag <session>/bag --out clean_v1 --encoder h264_nvenc
python3 scripts/field/analyze_outdoor_session.py --clean clean_v1 --markers experiments/20260926_jackal_outdoor_s1/lane_markers.json
```
