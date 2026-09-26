# 20260924_ra03_test — Rural Australia Example_03, first test drive

**Date:** 2026-09-24 · **Status: simulator setup test, one run.** The simulator works on this map, but the
ground drives almost perfectly smooth, so it gives no useful vibration signal here. No label, dataset or model.
Full write-up: [RESULTS.md](RESULTS.md).

## What was run

One 12 m drive north at 0.9 m/s, drone gliding at 10 m AGL with 4 m lead, on the Fab map
`RuralAustralia_Example_03` (UE 5.4.4 Play-In-Editor, HERCULES `ue54` @ `61a7a481`). The map has no
PlayerStart, so both vehicles spawned at the world origin. Capture:
`experiments/20260924_165358_ra03_test01_capture/` (`check.json`, `capture_stdout.txt`); survey:
`experiments/20260924_ra03_survey/C/`.

## Headline numbers (copied from RESULTS.md)

| Measure | This run | Cesium (same settings) |
|---|---|---|
| Gate failures | none | — |
| Genuine IMU updates | 60.0 /s | 42 (5.2), 74–76 (5.4) |
| Ground vs reported speed | 0.84 vs 0.88 m/s | — |
| Drone tilt p95 | 8.97° | 3.8–6.7° |
| Vertical-acceleration std | **0.053 m/s²** | 0.41–0.54 m/s² |
| Roll-rate max | 0.010 rad/s | 1.6–1.9 rad/s |

Vibration on the red dirt is about 8–10× smaller than on Cesium. Likely cause (write-up): the ground is a
landscape heightfield, smooth at wheel scale; tyre tracks and pebbles are painted texture only. Only 3.8 s was
"usable" because the Husky spawned ~53° off the route heading and spent the run turning.

A second run at 20 m AGL is kept as `experiments/20260924_165818_ra03_test02_agl20_INVALID_no_imu_capture/`
(invalid: no IMU file). It is not part of this write-up.

## Contents

| File | What it is |
|---|---|
| `RESULTS.md` | write-up |
| `survey_60m.png` | the 60 m survey image (byte-identical to `experiments/20260924_ra03_survey/C/top_scene.png`) |

All files tracked in git.
