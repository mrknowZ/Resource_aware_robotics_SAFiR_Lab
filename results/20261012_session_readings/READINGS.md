# Session readings — REAL Jackal j100_0751 (from the recorded topics)

Script: `scripts/field/session_readings.py`. Raw: `readings.json`.

| | s1 (26 Sep, asphalt) | s2 (4 Oct, grass/gravel) | s3 R1 (7 Oct, mixed) | s3 R2 (7 Oct, mixed) |
|---|---|---|---|---|
| IMU rate (Hz) | 50 | 50 | 50 | 50 |
| odometry rate (Hz) | 50 | 50 | 50 | 50 |
| battery power rate (Hz) | 1.0 | 1.0 | 1.0 | 1.0 |
| GPS rate (Hz) | 10 | 10 | 10 | 10 |
| recording / moving (min) | 46 / 9 | 18 / 7 | 35 / 27 | 6 / 5 |
| distance driven (m) | 291 | 221 | 838 | 163 |
| speed median / p90 / max (m/s) | 0.53 / 0.56 / 1.19 | 0.54 / 0.55 / 0.61 | 0.54 / 0.56 / 1.06 | 0.54 / 0.55 / 1.12 |
| battery V start→end | 28.8→28.5 | 26.4→26.1 | 25.5→24.9 | 25.0→24.9 |
| BMS % start→end | 92→88 | 64→61 | 53→46 | 46→45 |
| power idle / moving (W) | 58 / 93 | 59 / 112 | 56 / 99 | 57 / 114 |
| GPS fix quality (GGA count) | 1:7035 | none recorded:0 | 1:6333 | 1:1133 |
| RTK? | **no** | **no** (receiver σ) | **no** | **no** |
| satellites / HDOP | 10 / 0.94 | not recorded | 9 / 0.96 | 9 / 0.98 |
| receiver σ (m) | 3.8 | 3.9 | 3.8 | 3.9 |
| GPS vs odometry, 60 s windows: median / p90 RMS (m) | 2.23 / 3.78 | 1.60 / 2.69 | 1.85 / 2.84 | 2.06 / 3.42 |

GGA quality: 1 = plain GPS, 2 = DGPS/SBAS, 4 = RTK fixed, 5 = RTK float.

## Front camera vs drone: how much ground one pixel row covers

D435 fy = 607 px, mount 0.452 m. Drone ≈ 0.013 m/px everywhere.

| distance | Jackal D435 | paper ZED X (Warthog) |
|---|---|---|
| 1 m | 0.4 cm | 0.23 cm |
| 2 m | 1.5 cm | – |
| 5 m | 9.4 cm | – |
| 10 m | 37.9 cm | 14.4 cm |

## What these readings mean (plain words)

- **GPS:** the Jackal has a plain GPS receiver (fix quality 1 in every recording, never RTK). Its own error estimate
  is ±3.8 m; against the wheel odometry over 60 s it wanders 1.6–2.2 m (median), up to 3.8 m. The paper used RTK
  (≈ 2 cm). GPS is good enough to say "same field" (data audit) but NOT to place a 1.5 m patch or to put the robot
  on a planned route. That is why positions come from wheel odometry + the robot seen in the drone video.
- **Front camera vs drone:** at 2 m one image row of the D435 covers 1.5 cm of ground, about the same as the drone
  (1.3 cm). At 5 m it is 9.4 cm, at 10 m 37.9 cm (paper's ZED X on the taller Warthog: 14.4 cm). Our Table I used
  patches seen 2–5 m ahead, where the front camera is nearly as sharp as the drone, so no drone advantage is expected
  there. Beyond 6 m the front camera is much worse, and its error rises (Fig. 3: 0.171 → 0.289 at 9–10 m vs drone 0.170).
- **Driving:** joystick at a steady 0.54 m/s median (paper 1.5 m/s, Warthog). Battery power is logged only once per
  second (paper 10 Hz).
