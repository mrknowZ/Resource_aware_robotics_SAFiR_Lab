# Real Jackal labels, session 1 (asphalt) + session 2 (grass) — supervisor's input/output list

**Real robot data (Jackal j100_0751), offline.** Target list: `docs/field/PAPER_INPUTS_OUTPUTS.md`. Both sessions run
through the SAME code (`scripts/field/build_trajectory_labels.py`, label functions shared with the simulation). Step
record: `WORKLOG.md`. **No drone video and no gravel were recorded — no drone-based or gravel result is claimed.**

## Data (verified)
- Session 1 (2026-09-26, asphalt): release `field-outdoor-s1-20260926`, tables + media, `SHA256SUMS.txt` OK; passes P1–P3
  from `results/20260926_jackal_outdoor_s1/summary.json`. `bag_checks.json` reproduced exactly (`../20260926_jackal_outdoor_s1_patches/bag_checks_rerun.json`).
- Session 2 (2026-10-04, grass, sloped strip): release `field-outdoor-s2-20261004`, `SHA256SUMS.txt` OK, bag rebuilt from 3
  parts, `bag_original_SHA256SUMS.txt` OK; passes P1–P5 = `experiments/20261004_jackal_outdoor_s2/passes.csv`.
- Clock (robot header − GPS time_reference): s1 median +0.33 s (p5 −0.13 s); s2 median −3.05 s (p5 −3.46 s; NMEA
  second resolution biases the median up, p5 ≈ the stated −3.49 s). Labels use the robot clock throughout.
- s2 LiDAR: raw packets converted with `velodyne_pointcloud` (VLP16db.yaml calibration) → 2104 clouds at 2 Hz
  (`scripts/field/convert_velodyne_packets.sh`, `extract_points_npz.py`). s1 LiDAR: the release's clouds (pass windows only).
- s2 camera: 31 768 compressed colour frames indexed (30 fps), 10 587 JPEGs in pass windows (`extract_color_frames.py`).

## Outputs (all CSV per session: `*_patch_1p5m.csv`, `*_segment_2p5m.csv`, `*_meta.json`)
Per 1.5 m patch (every 0.3 m) and per 2.5 m segment along every pass AND every other motion stretch (flagged slow /
turning / short, never dropped): T, battery energy ∫V·I (1 Hz MCU) and minus idle power × T, motor energy
∫V_batt·(I_L+I_R) (50 Hz), Mz (1–20 Hz; 1–15 Hz too), Mω, v_ref (cmd_vel) vs wheel speed, max |roll|/|pitch| and mean
pitch (imu_0/data orientation), peak gyro, LiDAR d_min and new-area, matched D435 frames. Idle power: s1 62.6 W (all
parked ≥ 60 s windows, 58–75 W), s2 60.1 W (SESSION_NOTES windows).

| Session | patches | segments | in passes (segments) | pass patches with a camera frame |
|---|---|---|---|---|
| s1 asphalt | 1427 | 187 | 65 | 500 / 515 (97 %) |
| s2 grass | 1241 | 163 | 71 | 527 / 552 (95 %) |

## Per pass (2.5 m segments, medians) — battery power reproduces the earlier reports
| Session/pass | dir | v_wheel | P_batt | Mz | Mω | motor J/m | mean pitch |
|---|---|---|---|---|---|---|---|
| s1 P1 | out | 0.535 | 84.3 W | 0.287 | 0.075 | 51 | +1.4° |
| s1 P2 | out | 0.535 | 94.0 W | 0.248 | 0.073 | 51 | +1.4° |
| s1 P3 | return | 0.535 | 99.2 W | 0.252 | 0.066 | 57 | +1.4° |
| s2 P1 | out | 0.536 | 106.6 W | 0.531 | 0.203 | 88 | +1.9° |
| s2 P2 | back | 0.538 | 127.8 W | 0.633 | 0.224 | 129 | −3.8° |
| s2 P3 | out | 0.536 | 109.3 W | 0.599 | 0.204 | 84 | +1.7° |
| s2 P4 | back | 0.539 | 124.1 W | 0.720 | 0.261 | 120 | −3.0° |
| s2 P5 | back | 0.538 | 126.0 W | 0.557 | 0.206 | 146 | −5.8° |

## Grass vs asphalt (`grass_vs_asphalt.md/.json`, `fig_labels_by_surface_direction.png`)
Δ of medians, 95 % bootstrap CIs resampling whole passes and 3-segment blocks (flagged units excluded; v_ref = 0.60
everywhere, v_wheel ≈ 0.535 m/s in both sessions).
- **Slope is separated by direction.** Asphalt pitch is +1.4° in both directions (IMU mounting offset, no slope).
  On grass, "back" is ≈ 5.7° more nose-up than "out" (back = uphill). Uphill (grass back − out): motor energy +113 J per
  2.5 m [88, 159], battery-drive energy +82 J [79, 102]; Mz +0.05 (CI includes 0 with block resampling); Mω +0.02 (n.s.).
  → **the slope costs energy, hardly vibration; grass costs both (surface row below).**
- **Surface, at matched pitch (grass "out", +1.9°, vs asphalt, +1.4°):** Mz +0.33 [0.27, 0.35] (≈ 2.2×), Mω +0.13
  [0.13, 0.14] (≈ 2.8×), motor energy +79 J per segment [64, 92] (≈ +60 %), battery-drive +98 J [56, 126]; all CIs
  exclude 0 with both resampling schemes.
- **Speed loss is not measurable here:** v_wheel differs by mm/s; wheel odometry cannot see slip and there is no drone
  cone track, so dV_wheel = v_ref − v_wheel (≈ 0.065 m/s everywhere) reflects the joystick-to-wheel mapping, not terrain.

## What this does NOT show (read before quoting)
1. **One grass strip vs one asphalt road, on different days.** The "surface" difference is confounded with site, day,
   battery voltage (28.6 V vs 26.4 V), temperature and the robot's state. It is consistent with grass being rougher and
   costlier, but it is not a validated terrain-discrimination result; that needs several sites per surface, interleaved.
2. Whole-pass CIs rest on 2–5 passes per group; treat them as indicative.
3. d_min: no obstacle was placed; values (≈ 1–2.4 m) are surrounding vegetation/edges and tall grass (> 0.25 m above the
   local ground), not a risk scenario. New LiDAR area depends on the surroundings, not the surface.
4. Tip-over: max roll/pitch are reported, but the static tip angle is unknown (robot geometry not measured).
5. Front camera: level in both sessions (≈ half sky; usable ground ≈ 0.9–10 m ahead, rows below ≈ 55 % of the image —
   measured from s1 depth). No camera extrinsics in TF.
6. No drone imagery, no gravel, one speed (0.54 m/s). Mz band 1–20 Hz (50 Hz IMU), not the paper's 1–30 Hz.

## Reproduce
`run_all.sh` (this folder) — downloads must already be extracted under `datasets/field/` (see WORKLOG).
