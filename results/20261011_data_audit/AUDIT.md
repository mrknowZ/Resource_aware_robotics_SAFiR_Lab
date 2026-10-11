# Data audit — timing, sites, LiDAR, BEV, labels (REAL Jackal sessions 1–3), 2026-10-11

Read-only audit; no data was changed. Scripts: `scripts/field/audit_stream_timing.py` (A),
`audit_camera_imu_lag.py` (B, GPU), `audit_sites_driving.py` (C); the other checks were run inline and their outputs
are listed below. Already verified before this audit and not repeated: drone ↔ robot alignment on every frame
(`results/20261009_s3_verification/`), label windows, patches by eye (s3), GNSS vs odometry, LiDAR decoder.

## Summary — what is wrong, and how much it matters

| # | Finding | Severity | Effect on results |
|---|---|---|---|
| 1 | **The "independent-site" test (C1-front) uses the same ground as training.** 99 % of s1 test patches and 100 % of s2 test patches are within 10 m (GNSS) of a training patch of the same surface (median 4.1 m and 2.4 m). The front frames show the same lamp posts, sculpture and buildings. | **High** | C1 is a **different-day, same-site** test, not cross-site. "Generalizes to new sites" must be withdrawn for C1; "transfers across days" stands. |
| 2 | **Labels barely repeat on the same spot.** *(Corrected the same day: too strong; see `results/20261011_repeatability/RESULTS.md`. Passes within 2 min agree well on s3 (r 0.89); disagreement comes from position drift, driving changes on asphalt, and up/downhill direction on the grass slope.)* Revisits (< 0.5 m, different passes, same day): Mz correlation 0.30 (s1 asphalt), 0.08 (s2 grass); median \|ΔMz\| at the same spot ≈ \|ΔMz\| between random patches of that surface. | **High (explains a result)** | Within-surface Mz is mostly pass-to-pass variation, not a ground property, so no image can predict it. This explains "models = surface oracle". |
| 3 | **Day-to-day shift of Mz on the same ground**: asphalt median 0.275 (s1) vs 0.371 (s3); grass 0.604 (s2) vs 0.492 (s3 R2). Same speed (0.535–0.539 m/s); same resonance peaks (asphalt 7.8 Hz, grass 3.1 Hz); still-robot Mz ≈ 0 in all sessions. | Medium | Not a sensor or robot change; ground condition or driving line. A ±0.1 day offset is the size of the model differences in C1. |
| 4 | **Odometry velocity (vx, wz) lags the odometry pose by 100 ms** in all four recordings (rolling-average velocity). Pose vs IMU: 14–45 ms. | Low | Patch positions and label windows use the pose (1–2.4 cm). Speed-based flags (stop, accel) and `v_wheel` use velocity, shifted by 100 ms (5 cm). |
| 5 | **D435 frame stamps are 34–45 ms early relative to the IMU** (image-rotation vs gyro, r = 0.92–0.98, scale matches the focal length to 1–7 %). Camera vs pose: 55–90 ms. | Low | Front BEV patches are placed 3–5 cm off along the track. Negligible for 1.5 m patches. |
| 6 | **7.5 % of drone patches (71/952) use a canonical image taken after the robot drove over them** (up to 9 s later; 53 have no earlier view), mostly transition, packed gravel, asphalt. | Low–medium | Robot tracks may be visible on soft ground. Sensitivity test (exclude them) not yet run. |
| 7 | **s1 LiDAR is incomplete**: scans exist only from minute 19 of 46, with a 13 min hole. The LiDAR starts 1166 s after the other streams. | Low | C3 used the s1 patches that have scans (857). Recording issue, not decoding. |
| 8 | **LiDAR sees the grass canopy**: fitted ground 0.29–0.30 m below the sensor on asphalt and packed gravel, 0.20–0.21 m on grass. The LiDAR is level (median plane slope ≤ 0.45°) and its mount is the same in s1 and s3. | Info | Grass height ≈ 8 cm is visible to the LiDAR. The flat-ground assumption is wrong on grass, for the LiDAR and for the camera BEV (it explains the unreliable s2 mount estimate). |
| 9 | **s1 is not all asphalt**: about 5 % of patches (2 of 40 sampled) are paving stones, and some have crosswalk paint. The cross-session test labels all of s1 "asphalt". | Low | A few test patches have a wrong surface for the oracle. |
| 10 | **s2 has sunset colours** (front-patch saturation 184 vs 125 for s3 grass; brightness equal at 38). | Low | Colour shift between training and test. |
| 11 | Minor: a TF conflict (`imu_0_link` has two parents, `odom` and `chassis_link`) in s1 and s3; GNSS drops out for up to 33 s; the first s2 camera frame has a stamp 208 s old; s1/s2 LiDAR stamps wobble by 6–19 ms (s3: 0.1 ms). | None for the results | — |

## A. Stream timing (`stream_timing.md`)
- Odometry, IMU, motors and power: 50 / 50 / 50 / 1 Hz, no stamps going backwards, latency stable (drift < 1 ms/h).
- D435: 29.98 Hz; s1 has 4 gaps (longest 2.0 s).
- s2 camera: only frame 0 has an old stamp; it explains the large fitted "drift" in the table.

## B. Camera and odometry vs IMU (`camera_imu_lag.md`, `camera_imu_lag.png`)

| recording | camera vs IMU lag (r) | odom wz vs IMU lag | odom pose yaw-rate vs IMU lag |
|---|---|---|---|
| s1 | +45 ms (0.98) | −146 ms | −45 ms |
| s2 | +45 ms (0.92) | −134 ms | −34 ms |
| s3 R1 | +41 ms (0.98) | −114 ms | −14 ms |
| s3 R2 | +34 ms (0.97) | −140 ms | −40 ms |

- Positive = camera stamps early; negative = odometry late.
- Odometry speed vs pose-derived speed: exactly 100 ms late in all four recordings.

## C. Sites, driving, labels (`sites_driving.md`, `sites_map.png`, `site_overlap_pairs.jpg`, `label_repeatability.json`)
- **Overlap with the C1 training set (885 s3 patches):**
  - s1: 64 % within 5 m, 99 % within 10 m.
  - s2: 93 % within 5 m, 100 % within 10 m.
- **R1 → R2 drone test:** no R2 test patch is within 10 m of an R1 training patch (median 52 m), so it remains a
  genuine new-field test.
- **Speed:** 0.535–0.538 m/s median in every session, so speed is not a confound between sessions.
- **Revisits:** 31–64 % of patches have a patch from a different 10 m cluster within 1.5 m, so bootstrap clusters are
  not independent of each other. The CIs are somewhat too narrow.

## D. LiDAR (`lidar_mount_check.json`)
Ground-plane fit at 1.5–6 m, 300 scans per recording:
- the LiDAR is level within 0.5°;
- its height is 0.29–0.30 m on hard ground;
- by surface in s3: asphalt 0.295, gravel 0.28–0.29, concrete 0.26, grass 0.21 m.

## E. BEV patches (`bev_sheet_s1_s2.jpg`)
- **Seen in 80 random s1/s2 patches:**
  - no robot body and no people;
  - s2 grass blades appear as radial streaks (tall blades smeared by the flat-ground projection);
  - s1 includes paving stones and painted lines.
- **Sharpness (Laplacian variance):** s1 55, s2 40, s3 asphalt 58, s3 grass 30.

## What should change
1. Reword C1 in `results/20261011_independent_sites/RESULTS.md`, the final report, the master plan and the knowledge
   base: **cross-day, same sites**. The only cross-site test is drone R1 → R2 (Mz FAIL, Mω PASS on level only).
2. Report label repeatability (finding 2) as a central result: it sets the ceiling for any terrain predictor.
3. Optional sensitivity runs (GPU, < 1 h each):
   - (a) drone Table I / folds without the 71 after-traversal patches;
   - (b) C1 with s1 paving patches removed;
   - (c) bootstrap with spatial clusters merged at 1.5 m.
4. For a future field session: one genuinely new site per surface, at least 200 m away (this is what C1 needed).
