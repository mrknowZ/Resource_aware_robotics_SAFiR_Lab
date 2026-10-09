# Jackal outdoor session 3 — 2026-10-07 — drone day

Robot `cpr-j100-0751` (Jackal j100_0751). Field laptop `ali-Lenovo-V14-G3-IAP` over Ethernet. A human drove with the PS4 joystick; no autonomous motion; no planner. A DJI Mini 5 was flown by the operator.
**Clock**: at 21:21 UTC the agent set the robot clock from the NTP-synced laptop, on the operator's instruction. Offset went from −0.395 s to −0.004 s (7 SSH round trips). It was not re-measured at the end (the robot has no NTP).

## Result
**Capture success.** Two recordings, ≈ 1.0 km of driving at ≈ 0.53 m/s. Every stream is complete, including `/tf`, which session 2 had lost.
**Open:** the per-stretch surfaces, drone details (altitude, files, sync shot), tape measurements and e-stop test were not given to the agent during the session.

## Bags (on the robot, `~/field_data/`) and backup
| Rec | Bag | UTC | Duration | Size | Messages |
|---|---|---|---|---|---|
| R1 | `20261007T212358Z_j100_0751_s3` | 21:23:59 – 21:59:16 | 2117 s | 7.8 GiB | 1 751 200 |
| R2 | `20261007T220054Z_j100_0751_s3` | 22:00:55 – 22:06:50 | 355 s | 1.3 GiB | 289 638 |

- **Backup**: GitHub release `field-outdoor-s3-20261007`. It holds the full bags (tar parts), tables, colour frames, the GPS track and `SHA256SUMS.txt`; details in the release notes.
- **Recorder**: `record_s3.sh` (34 topics). `/j100_0751/tf` is subscribed best-effort through `qos_override.yaml`, which is the fix for the session-2 loss. Raw images and LiDAR points are not recorded.
- **Extraction** on the robot: `s3_extract_all.sh`, which calls `extract_outdoor_session.py tables`, `extract_session_light.py` and `extract_color_frames.py`.
- **Colour frames**: JPEGs inside the motion stretches ± 5 s. R1 has 49 587 of 63 476 frames, R2 has 9 579 of 10 613. The full frame index is in the media folder.

## Stream check (`bag_info.txt`, `bag2_info.txt`, QA reports)
- IMU raw/orientation 50 Hz (max gap 0.02 s).
- odom + odom/filtered 50 Hz; motor feedback 50 Hz.
- Power and BMS 1 Hz; cmd_vel ≈ 40 Hz.
- **/tf 117 Hz**, tf_static.
- D435 colour 30 Hz and compressedDepth 15 Hz.
- VLP-16 packets 9.9 Hz.
- GPS fix ≈ 3 Hz, status ≥ 0 on 100 % of fixes, gaps up to 17.6 s; NMEA 13 Hz. `gps_0/vel` and `heading` are empty.
- `imu_0_link` TF double parent persists (odom vs chassis_link).

## Paper input/output → recorded? (`docs/field/PAPER_INPUTS_OUTPUTS.md`)
| Item | Recorded? | Source | Problems |
|---|---|---|---|
| IN 1 UAV aerial view | **flown, not in the release** | DJI Mini 5 (operator's SD card) | altitude, file names, nadir/fixed altitude, UTC sync shot and cone visibility **not logged**; copy the files to the desktop |
| IN 2 reference v_ref, x_ref | v_ref yes | `joy_teleop/cmd_vel`, `cmd_vel_unstamped` | x_ref (taped lanes, cones every 5 m) **not logged**; driving was long drives with turns, not separate straight lanes |
| IN 3/4 robot + sensors | yes | Jackal j100_0751, IMU, VLP-16, D435, GNSS, battery | geometry (tip angle) **not measured**; camera level |
| OUT time T | yes | stamps; `passes.csv` per bag (auto motion stretches) | operator go/stop given for 3 stretches only (`passes_log.csv`) |
| OUT energy E | yes | power/BMS 1 Hz, motors 50 Hz | idle R1 57.3 W (515 s parked); no dedicated 2-min end idle |
| OUT Mz / Mω | yes | `imu_0/data_raw` 50 Hz | band 1–20 Hz |
| OUT speed loss dV | partial | cmd_vel, odom, GPS 3 Hz, drone video (off-line) | true ground speed needs the drone video registered to the robot clock |
| OUT area A, d_min | yes | velodyne_packets | no deliberate obstacle pass logged |
| OUT tip-over | yes | `imu_0/data` | **max pitch 26.8°, roll 21.2°**: steep ground; static tip angle unknown |
| Front view | yes | colour JPEG + compressedDepth | camera level |
| GPS track | yes | bag + `gps_track_live.csv` (16 398 fixes, laptop live log) | standalone (metre-level) |

## Motion stretches (auto-detected, per bag `passes.csv`; numbers in `stretch_summary.txt`)
| Stretch | UTC start | Duration | Path | Speed | Battery P | Max roll / pitch |
|---|---|---|---|---|---|---|
| R1 M1 | 21:24:57 | 537 s | 285 m | 0.531 | 97.6 W | 17.7° / 16.3° |
| R1 M2 | 21:34:14 | 509 s | 265 m | 0.520 | 98.4 W | 14.7° / **26.8°** |
| R1 M3 | 21:42:50 | 144 s | 75 m | 0.524 | 112.1 W | 13.7° / 16.3° |
| R1 M4 | 21:45:22 | 12 s | 5 m | 0.397 | 133.6 W | 5.5° / 8.6° |
| R1 M5 | 21:51:45 | 179 s | 94 m | 0.525 | 112.5 W | 11.2° / 10.5° |
| R1 M6 | 21:55:11 | 219 s | 114 m | 0.520 | 119.5 W | 10.4° / 12.1° |
| R2 M1 | 22:01:10 | 286 s | 153 m | 0.536 | 114.8 W | 8.8° / 13.2° |
| R2 M2 | 22:06:24 | 14 s | 6 m | 0.452 | 89.3 W | 21.2° / 10.5° |

- Heading changes of 78–353° inside the long stretches show they contain turns and loops. The labeling code must segment them by heading; straight runs are not separated here.
- **Speed: one speed only (≈ 0.53 m/s).** The planned 0.9 / 1.3 m/s passes were not driven.
- Battery: R1 25.47 → 24.92 V; R2 24.91 → 24.86 V (live minimum ≈ 24.5 V under load). The session ended on low battery.

## GPS
- Start cone (10 s mean, 73 fixes): 45.37832115 N, −71.94380175 W, altitude 176.5 m, scatter 0.18 / 0.29 m.
- Live track: `gps_track_live.csv`, from `ros2 topic echo --csv` of `gps_0/fix` (sec, nanosec, frame, status, service, lat, lon, alt, covariance…).

## Events (`events_log.csv`)
- 21:19:42 camera launched
- 21:22:53 clock sync
- 21:23:58 R1 start
- 21:50:59 operator: "next session"
- 21:55:29 battery warning (24.88 V)
- 21:59:16 R1 stop
- extraction cancelled on operator request, re-run later
- 22:00:54 R2 start
- 22:06:50 R2 stop

## To complete (operator)
1. Surfaces per stretch, with times or a map.
2. Drone: altitude, file names, nadir or oblique, UTC sync shot time.
3. Tape lengths, cone layout.
4. Robot geometry and camera height.
5. E-stop test.
