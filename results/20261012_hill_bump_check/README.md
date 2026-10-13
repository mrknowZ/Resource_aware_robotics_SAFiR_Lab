# 20261012_hill_bump_check

**What:** REAL Jackal, session 3 run R1M2, path 130–175 m: the uphill/downhill grass bank and the largest bump of
the session, checked against the front-camera frames. Also checks whether the speed-loss label holds real slip.

**Made by:** an ad-hoc read of `results/20261011_outcome_labels/s3r1/s3r1_segment_2p5m.csv` (2.5 m segments) plus
frames from `datasets/field/20261007_jackal_outdoor_s3/20261007T212358Z_j100_0751_s3_clean_v1/media/color_jpg/`
(nearest frame to each segment start, D435 30 Hz). Contact sheet: `r1m2_hill_bump.jpg`.

Sign: uphill = negative IMU pitch (`results/20261011_slope_check/RESULTS.md`).

| s0 (m) | what the camera shows | pitch_mean ° | Mz | Mω | battery J | motor J | wheel v m/s |
|---|---|---|---|---|---|---|---|
| 130 | flat asphalt | +0.9 | 0.56 | 0.07 | 428 | 152 | 0.54 |
| 145 | uphill, grass bank (sky in view) | −11.3 | 0.69 | 0.29 | 792 | 481 | 0.54 |
| 147.5 | uphill | −13.5 | 0.85 | 0.29 | 806 | 512 | 0.53 |
| 150 | uphill | −12.5 | 0.64 | 0.19 | 728 | 574 | 0.45 |
| 152.5 | top of bank, robot slows | −4.2 | 0.24 | 0.11 | 1263 | 769 | 0.30 |
| 157.5 | downhill grass | +9.1 | 1.04 | 0.25 | 301 | 109 | 0.55 |
| 160 | downhill grass | +8.2 | 1.42 | 0.34 | 312 | 119 | 0.55 |
| 170 | grass → road edge (largest bump of s3: roll 17°, pitch 27°) | +5.8 | 1.75 | 0.40 | 536 | 228 | 0.40 |

## Findings
- Uphill costs about 3–4× the flat motor energy per 2.5 m (and about 1.9× battery energy); downhill costs less
  than flat. Downhill grass vibrates more than the uphill.
- At the top the wheel speed drops to 0.30 m/s: a real speed drop recorded by the wheels (wheel speed cannot see slip).
- The 170 m bump is the step from the grass bank onto the road, not a pothole. Whether this run contains a pothole
  was not checked.
- The front camera sees sky on the steep uphill: it cannot see the ground ahead there.
- **Speed-loss label is not slip:** `dV_wheel` ≈ 0.06 m/s (median, every session, p95 ≤ 0.067) = joystick command
  0.60 m/s − wheel speed 0.54 m/s, a constant controller offset. No true ground speed (drone cone track) exists yet.
- Single run, single pass of the bank: descriptive only, no model was trained or tested here.
