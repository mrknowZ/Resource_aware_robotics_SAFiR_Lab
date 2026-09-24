# Rural Australia `Example_01` — asphalt → gravel road test (first surface-linked vibration signal)

**Date:** 2026-09-24 · **Engine:** UE 5.4.4, Play-In-Editor (the user pressed Play) · **Simulator:** HERCULES `ue54` @ `61a7a481`
**Run:** `experiments/20260924_173730_ra01_test03_asphalt_to_gravel_capture/` · **Survey:** `experiments/20260924_ra01_survey/C/` (copy: `survey_60m.png`)
**Drive:** heading −48.2° (north-west, along the road), 22 m at 0.9 m/s, drone put on station automatically at **20 m AGL** (±11.5 m footprint), 4 m lead.
**Code:** `drive_straight_capture.py` with automatic drone station (settle rule: < 1 m, < 0.35 m/s, < 3°) and the SIGTERM-ended IMU logger.

## Capture quality
Every gate passed: 60.1 genuine IMU updates/s; ground speed 0.852 m/s vs 0.86 reported; drone tilt p95 3.91°;
100 % of frames inside the 20 m ±30 % height band; Husky in 22 of 22 frames; 21.1 s of the 22 m drive usable.
The drone was on station in 1.5 s. The IMU logger stopped 2 s after the drive and wrote 10,726 rows, which
confirms the logger fix live.

## Vibration by surface (genuine IMU updates, resampled to 100 Hz; Mz = ln(1 + 1–15 Hz band power))

The boundary is about 8 m along the route (measured on the 60 m survey image, ±1 m).

| Segment | IMU updates | acc-z std (m/s²) | Mz | pitch-rate std (rad/s) | roll-rate std (rad/s) |
|---|---|---|---|---|---|
| asphalt 1–7 m | 417 | 0.022 | 0.00039 | 0.0072 | 0.0003 |
| gravel road 9–21 m | 834 | 0.086 | 0.00249 | 0.0245 | 0.0126 |

Mz in 2 m windows:

| 0–2* | 2–4 | 4–6 | 6–8 | 8–10 | 10–12 | 12–14 | 14–16 | 16–18 | 18–20 | 20–22* |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0068 | 0.00006 | 0.00026 | 0.00006 | 0.0016 | 0.0014 | 0.0001 | 0.0018 | 0.0027 | 0.0021 | 0.0299 |

\* start from standstill / final stop (the gravel-segment totals include 20–21 m, so they are slightly inflated).

## Interpretation
- **What:** the gravel road gives about 4× the vertical-acceleration std and about 6× the Mz of the asphalt. In 5 of
  the 6 gravel windows between 8 and 20 m, Mz is above every asphalt window between 2 and 8 m. This is the first
  environment in this project where vibration visibly follows a surface that also looks different from above.
- **Magnitudes are small:** Mz is on the order of 10⁻³, far below Cesium values. The difference is relative, not
  large.
- **Not yet established:** this is one run with one transition, and surface is confounded with position and with
  time into the run. A reverse run (gravel → asphalt) and repeats on other stretches are needed before calling the
  effect real. It is also unknown whether the gravel difference comes from road-mesh geometry or from the landscape
  under it.

## Verdict
**Promising. Worth a small repeat round before a full dataset.** Next:
1. Drive the same stretch in reverse, and repeat both directions.
2. Add the red dirt beside the road and any rocky patch, to get more than two surface types.
3. If the difference holds across repeats, run the surface-type test (does surface type predict Mz better than the
   constant?) before building a full round.
