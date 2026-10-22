# Professor's input/output list → where each item is used, layer by layer (2026-10-12)

> **Dated status (2026-10-12, real Jackal data).** The input/output list is now fixed by D-018
> (`PAPER_INPUTS_OUTPUTS.md`): Mz and Δv form *traversability*; the gyro measures (Mω, roll/pitch) belong to the
> *tip-over risk*; energy is reported with the remaining battery. The rows below keep their 2026-10-12 wording.

Source list: `docs/field/PAPER_INPUTS_OUTPUTS.md` (decision D-016). Status from the code and result files, checked
2026-10-12. ✅ done on real data · 🟡 partly · ❌ not done. Robot facts: `docs/field/JACKAL_REFERENCE.md`.

## The pipeline layers

| Layer | What happens | Code | Inputs / outputs it uses |
|---|---|---|---|
| L0 Record | Robot bag (on the Jackal) + DJI video (SD card) | `record_s3.sh`, `scripts/field/extract_outdoor_session.py` | Inputs 2, 3, 4; raw material for every output |
| L1 Time | One clock: robot clock for all topics; drone clock fitted from the robot's turns (offset per video) | `align_drone_robot_clock.py`, `audit_stream_timing.py` | Input 1 ↔ Input 4 |
| L2 Place | Robot found in every drone frame (median 2 cm); odometry ↔ drone pixels per frame; s1/s2 placed into the s3 map by LiDAR (±1 m) | `track_robot_in_drone_video.py`, `verify_robot_track.py`, `build_odom_mosaic.frame_mappings`, `register_sessions_lidar.py` | Input 1 + Input 4 (odometry, LiDAR) |
| L3 Labels | Per 1.5 m patch (paper) and per 2.5 m segment (D-016) from the robot's sensors | `build_trajectory_labels.py`, `ml/terrain_costs/labels.py` | **All outputs** (T, E, Mz, Mω, dV, d_min, area, tip) |
| L4 Images | Drone patches (rectified, 1.5 m), front-camera patches (bird's-eye view, depth-measured mount), whole drone frames, stitched clips | `cut_drone_patches.py`, `cut_front_camera_patches.py`, `stitch_clip.py`, `raw_image_dataset.py` | Input 1 (drone), front view (Fortin baseline) |
| L5 Features | ResNet18 (paper, fine-tuned) or frozen DINOv2 / DINOv3 / ResNet18 tokens | `scripts/paper_protocol_cv.py`, `ml/dinov2`, `ml/dinov3`, `dino_whole_frame.py` | Input 1 |
| L6 Head | Image features → one predicted value per patch / square (384-256-64-1, sigmoid) | `paper_protocol_cv.py`, `dino_whole_frame.mlp_head` | Learns Mz, Mω, energy from L3 |
| L7 Cost map | Prediction for every square of a drone image; unknown squares masked | `plan_from_drone_image.py`, `real_costmap_routes.py` | Input 1 → predicted Mz, Mω, energy |
| L8 Planner | Shortest vs least-cost route (Dijkstra; fail-closed safety layers); one route chosen from Mz + Mω + motor energy by Pareto set and mission weights (`results/20261012_multiobjective_routes/`) | `ml/costmap/costmap.py`, `ml/costmap/multiobjective.py`, `scripts/field/multiobjective_drone_routes.py` | Input 2 (start, goal, speed) + L7 |
| L9 Route outcome | Predicted vs measured time and energy for a whole route | `route_level_prior_map.py`, `battery_mp_paths.py` | Outputs T, E summed along the route |

## Inputs

| # | Input | Recorded | Where it is used | Status |
|---|---|---|---|---|
| 1 | UAV aerial view | DJI Mini 5 video, session 3 only (2 videos, 1 313 frames saved at 1/s) | L1, L2, L4–L7 | 🟡 one day only; drone flew low (frames ≈ 12 × 15 m), not a fixed-altitude survey; no clean still per strip |
| 2 | Reference trajectory x_ref, v_ref | v_ref = `joy_teleop/cmd_vel` (≈ 0.54 m/s); x_ref = the odometry path (no taped lanes) | L3 (v_ref per patch), L8 (start/goal), L9 (time = length / v_ref × learned speed ratio) | 🟡 one speed only; no taped lanes, no cones logged |
| 3 | Robot (fixed) | Jackal j100_0751 | One model per robot (never mixed with the Warthog or the simulated Husky) | 🟡 tip-over geometry (CoM height) not measured |
| 4 | Sensors (fixed) | IMU 50 Hz, odometry 50 Hz, VLP-16 10 Hz, D435 30 Hz, GNSS, battery/BMS 1 Hz, motors 50 Hz | L0–L3 | ✅ all recorded in every session (s2: no `/tf`) |

## Outputs

| Output | Measured label (L3) | Predicted from the drone (L5–L7) | Used in planning (L8–L9) | Status |
|---|---|---|---|---|
| Time T | `T_s` per patch/segment | speed ratio × length / v_ref | route time 1 % error | ✅ |
| Energy E | `E_batt_J` (paper Mp, battery 1 Hz), `E_motor_J` (50 Hz) | per patch: motor energy ≈ surface level; per whole path: battery 3–9 % error | least-energy route | 🟡 absolute battery scale not validated; per-patch battery too coarse |
| Vibration Mz | ln(1 + 1–20 Hz band power) | ✅ ≈ surface type; whole-frame DINOv2 0.157 within site; fails on a new field | least-vibration route | 🟡 |
| Bumpiness Mω | roll/pitch-rate norm | ✅; on the new field the drone beats front and surface type | least-bumpiness route (recommended cost) | ✅ |
| Speed loss dV | only `dV_wheel` = v_ref − wheel speed (wheel odometry cannot see slip) | ❌ | ❌ | ❌ true ground speed (from the drone robot track) not computed yet |
| Discovered area A | `area_new_m2` per 2.5 m segment from LiDAR (median 35 m² in s3 R1) | ❌ | ❌ | 🟡 label only |
| Risk d_min | `d_min_front_m` (ahead only; median 2.8 m in s3 R1; on grass it measures vegetation) | ❌ | planner has a clearance layer, not fed yet | 🟡 label only; no obstacle pass was driven |
| Risk tip-over | `roll_max_deg`, `pitch_max_deg` (s3 R1 max 21° / 27°) | ❌ | planner tilt layer (needs a height map) | 🟡 label only; static tip angle unknown |
| Front view (Fortin baseline) | — | front patches (depth mount) → ResNet18 (`results/20261012_SAFIR_dataset/resnet18_drone_front/`) | — | ✅ (Table I: no reliable drone advantage at 2–5 m) |

## What is missing, in order of value
1. Field day with the session protocol (three speeds, taped lanes, cones, obstacle pass, sync shot, fixed-altitude drone).
2. Speed loss from the drone robot track (data exists for s3: track at every frame) — can be done offline.
3. Predictors for area, d_min and tip-over (labels exist; drone height map or LiDAR geometry needed).
