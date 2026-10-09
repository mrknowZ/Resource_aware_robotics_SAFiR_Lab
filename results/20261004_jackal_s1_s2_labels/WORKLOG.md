# WORKLOG — real Jackal labels, sessions 1 + 2 (2026-10-04, desktop, offline)

1. Branch `field/jackal-s1-s2-labels-20261004` = `field/jackal-s1-patches-20261004` (main + session-1 inspection +
   patch pipeline) + cherry-pick of `field/outdoor-s2-20261004` (2bead89 → c562d85). **Conflict:** `docs/status/
   EXPERIMENT_LOG.md` (both added a 2026-10-04 entry) → kept both (inspection, then session 2). No other conflict.
2. Read `docs/field/PAPER_INPUTS_OUTPUTS.md`, `experiments/20261004_jackal_outdoor_s2/SESSION_NOTES.md`, session 1 README.
3. Tools installed by the user (gh, ros-humble-rosbag2-storage-mcap, ros-humble-velodyne-pointcloud). Downloads:
   s1 tables + SHA256SUMS (media tar already local, checksum OK); s2 all assets → `sha256sum -c` all OK; bag rebuilt
   (`cat part* | tar -x`), `bag_original_SHA256SUMS.txt` OK (2 mcap + metadata). Tar parts deleted after the check.
   Data under `datasets/field/` (not in git).
4. Session-1 check reproduced: `check_outdoor_tables.py` output == `results/20261004_jackal_field_inspection/bag_checks.json` (identical).
5. Clock fit (header − gps time_reference): s1 +0.33 s median / −0.13 s p5; s2 −3.05 s median / −3.46 s p5 (NMEA latency
   biases the median up). Not applied to labels (all robot clock); relevant only for UTC / drone sync.
6. s2 LiDAR conversion: first attempts failed — `set -u` broke the ROS setup script (fixed: set +u around source); empty
   `fixed_frame:=""` parameter rejected by rcl (fixed: dropped, defaults are empty). Transform node warning "No Azimuth Cache
   configured for model VLP16" was harmless (6.7 GB of points recorded). The first extraction (per-point Python loop) was
   too slow and the 30-min job limit killed it before any file was written → rewritten with numpy `frombuffer` on the
   PointCloud2 buffer → 2104 clouds (2 Hz, 1060.5 s, median 14 125 points, ground z ≈ −0.3 m like s1). Temporary points
   bag deleted.
7. s2 colour frames: 31 768 indexed (30 fps), 10 587 JPEGs saved for pass windows (−5 s / +1 s).
8. s1 idle windows: none listed → rule fixed before use: every parked stretch ≥ 60 s (|v| < 0.005 m/s), 5 s trimmed each end:
   4 windows, 58.0 / 74.7 / 64.2 / 72.7 W → weighted 62.6 W (joystick messages present in the last two). s2: the three
   SESSION_NOTES windows → 60.3 / 60.9 / 58.6 W → 60.1 W. Because E_batt_drive depends on this, E_batt (raw) and
   E_motor (idle-independent) are reported too.
9. Labels built for both sessions with `build_trajectory_labels.py` (`--all-motion`): s1 1427 patches / 187 segments,
   s2 1241 / 163; tilt from imu_0/data orientation in both. Per-pass battery power reproduces the field report (s1 84.3 /
   94.0 / 99.2 W) and SESSION_NOTES (s2 106.6 / 127.8 / 109.3 / 124.1 / 126.0 W vs 105.7 / 127.9 / 109.4 / 123.9 / 126.8).
10. Comparison (`compare_sessions.py`): see README. Asphalt mean pitch +1.4° both directions → IMU mounting offset; grass back
    ≈ 5.7° more nose-up than out → back = uphill; surface compared at matched pitch (grass out vs asphalt).
11. Camera matching: 97 % (s1) / 95 % (s2) of pass patches have a frame (the rest lie in the first metre of a pass).
