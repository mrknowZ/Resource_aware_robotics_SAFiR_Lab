# Drone video work log — session 3 (plan: docs/plans/S3_DRONE_PATCH_DATASET_PLAN_2026-10-08.md)

- 2026-10-08 Step 1: `DJI_20261007172955_0016_D.MP4` hard-linked here from `~/Downloads` (same inode, 10 703 559 211 B;
  disk had 16 GB free, a copy would have left ~5 GB). Do not commit (large data).
- Step 2: video 3840×2160, 47.95 fps, 49 246 frames, 1027 s; MP4 creation 2026-10-07 21:29:55 (UTC; name 17:29:55 EDT).
- Step 3: track 2 = DJI `djmd` telemetry (`dvtm_Mini5Pro.proto`), one record per frame. Decoded fields (generic
  protobuf walk): 3.1.2 drone clock µs (Δ 20 867 µs/frame); 3.3.4.1.2/3 lat/lon; 3.3.4.2 altitude mm (280.06 m at
  take-off, 290–295 in flight); 3.3.3.1–3 aircraft roll/pitch/yaw in 0.1° (inferred from ±1800 range); 3.4.4.1–4
  gimbal quaternion w,x,y,z. Gimbal pitch −70° for frames ~2 400–33 600, −90° for ~36 000–43 200.
- Step 4: frames t=60/300/600/900 s and frames 20 000/39 000 inspected: robot visible near centre; 20 000 oblique,
  39 000 nadir. Surfaces: asphalt, concrete sidewalk, grass, gravel.
- Step 5: drone GPS vs robot `light/gps.csv` (R1): at lag 0 median separation 73 m (nadir) / 120 m (oblique);
  wide scan best lag −400 s, median 11 m. Velocity correlation inconclusive (r ≈ 0.03; GPS-velocity variant had an
  edge artifact, discarded). Clock offset is a rough prior only — to be fixed by robot detection (plan §4).
- Scratch decode code and telemetry array (not a deliverable): Claude scratchpad `dji/pb.py`, `dji/tel.npy`.
- 2026-10-08 (user: "check everything on your own; first train this") Step 6: field branches merged into main
  (2719bfb, 8698c2d). R1/R2 tables → `datasets/field/20261007_jackal_outdoor_s3/` (SHA-256 OK).
- Step 7: `scripts/field/extract_dji_telemetry.py` → `drone_telemetry.csv` (49 246 frames; identical to the scratch decode).
- Step 8: `scripts/field/track_robot_in_drone_video.py` (every 4th frame) → `robot_track_step4.{npz,csv}`. First version
  33 % recall (a laptop on the deck hides part of one bar) → length ratio relaxed, bar separation used for size.
  Final: 89 % recall on downward frames; precision 40/40 (random contact sheet).
- Step 9: `scripts/field/align_drone_robot_clock.py` → `clock_alignment.json`: robot yaw rate from video vs odometry.
  Video start = 21:23:16.13 UTC robot clock (file time 21:29:55 is 399 s late); r = 0.49 at the peak vs ≤ 0.12 beyond
  10 s; thirds agree within 0.02 s (no drift).
- Step 10: labels `results/20261008_jackal_s3_drone_patches/labels/` (2763 patches R1, idle 56.6 W, Mz 0.12–2.39).
- Step 11: surfaces eyeballed from 10-s tiles + full-res crops → `results/.../surfaces_r1.json` (not operator-confirmed).
- Step 12: cut run 2: 739 patches ok, but oblique views failed the check (median 0.64 m) and 202 frames_missing →
  rectification + cache fix (knowledge base). Oblique test after fix: median 0.107 m. Cut run 3 started.
- 2026-10-09 Step 13: user: "you correctly identify the surface" → R1 surfaces operator-confirmed. Video 0022 given.
- Step 14: 0022 hard-linked (3.0 GB), telemetry 13 748 frames, 287 s, gimbal −90° throughout. Tracker at 960 px:
  recall 0.17 (drone higher, bars fragment, bright parts below S 110). At 1920 px with --yellow-lo 12 70 120: 0.85,
  precision 40/40 (contact sheet).
- Step 15: clock: vs R2 odometry r 0.64 (second 0.19, thirds identical) → video start 22:01:08.77 robot clock;
  vs R1 r 0.17 (thirds disagree). R2 labels: 523 patches; idle from the only parked stretch (≈ 14 s, 4 samples, 55.0 W).
- Step 16: R2 surfaces: grass in every 10-s tile (22:01:08–22:05:48). R2 ≥ 18.9 m from any R1 patch (GPS).
- Step 17: cut 0022: 359 patches ok. People screen: patch-level detector missed partial/white-shirt people (true views
  at 0.12–0.23; one full person kept); white-pixel rule missed legs; full-frame detector scored the operator 0.13 →
  combined rule (full-frame box ≥ 0.05 on the footprint OR patch score ≥ 0.10/0.25) → riskiest kept views clean.
  Found while debugging: matching old patch scores by file name was wrong (not a pipeline bug); HEVC seek is exact.
- Step 18: v1 dataset.json was overwritten by the first combined build → regenerated with the bb9751b builder:
  byte-identical (SHA-256 9efaeb44…), so the v1 results stay reproducible. Combined dataset moved to
  `datasets/20261009_jackal_s3_drone_r1r2/` (982 patches, 36 blocks). Addendum A preregistered (fc97d37); 4 runs started.
