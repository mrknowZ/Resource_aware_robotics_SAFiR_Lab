# results/20260928_outdoor_s1_overview/ — pictures and IMU of the first real Jackal session

Two overview figures of outdoor session 1 (2026-09-26, real Jackal j100_0751, **asphalt only**, no drone video), made on
2026-09-28 when the user asked for pictures and IMU readings. The full record of the session is
[`../20260926_jackal_outdoor_s1/README.md`](../20260926_jackal_outdoor_s1/README.md).

| File | What it shows |
|---|---|
| `camera_frames_start_end.jpg` | D435 front-camera frame at the start and end of each lane pass (P1, P2 outbound; P3 return) |
| `vibration_along_passes.png` | Vertical-acceleration band power (1–20 Hz, 2 s windows) along each pass, log scale, against the median while standing still (0.0004 (m/s²)²): moving is ≈ 700× standing still, and the three passes agree |
| `make_figures.py` | Makes both figures (saved 2026-10-01 from the session's scratch copy; reproduces them pixel for pixel) |

**Inputs:** `results/20260926_jackal_outdoor_s1/frames/P*_{start,end}.jpg`, `lane_passes.csv`, `vibration_windows.csv`.
**Run:** `.venv-terrain/bin/python results/20260928_outdoor_s1_overview/make_figures.py` from the repository root.
**Limits:** distance along a pass is time × mean pass speed (not odometry); one surface, so no surface comparison.
