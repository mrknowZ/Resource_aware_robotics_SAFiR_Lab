# Rural Australia (Fab) — first test drive, map `RuralAustralia_Example_03`

**Date:** 2026-09-24 · **Engine:** UE 5.4.4, editor Play-In-Editor (the user pressed Play) ·
**Simulator:** HERCULES `ue54` @ `61a7a481` · **Robots:** CPHusky + drone (simulation) ·
**Run:** `experiments/20260924_165358_ra03_test01_capture/` (`check.json`, `capture_stdout.txt`) ·
**Survey:** `experiments/20260924_ra03_survey/C/` (60 m top view, copy: `survey_60m.png`)

## Setup
- The map has no PlayerStart, so both vehicles spawn at the world origin. The Husky dropped about 1.9 m onto the
  landscape and came to rest (z 1.898, speed 0). The drone landed. `Rig.ensure_airborne` lifted it on the first
  attempt: 9.9 m AGL. (On Cesium, takeoff did nothing.)
- The spawn point is on open red dirt with texture tyre tracks and trees about 10–30 m away (`survey_60m.png`).
- The drive: heading 0° (north), 12 m, 0.9 m/s, glide every 2 s, 10 m AGL, 4 m lead.

## Result — the simulator works here; this ground is almost perfectly smooth

| Measure | This run | Cesium (same drive settings) | Gate |
|---|---|---|---|
| Gate failures | none | — | none |
| Genuine IMU updates | 60.0 /s | 42 (5.2), 74–76 (5.4) | ≥ 33 |
| Ground vs reported speed | 0.84 vs 0.88 m/s | — | ±10 % |
| Drone tilt p95 | 8.97° | 3.8–6.7° | ≤ 10° |
| Husky in frame / drone in height band | 100 % / 100 % | 100 % / 100 % | ≥ 90 % |
| **Vertical-acceleration std** | **0.053 m/s²** | 0.41–0.54 m/s² | — |
| Roll-rate max | 0.010 rad/s | 1.6–1.9 rad/s | — |

- **What:** the vibration on this red dirt is about **8–10 times smaller** than on Cesium. Roll is essentially zero.
- **Why (likely):** the ground is an Unreal *landscape heightfield*, which is smooth at wheel scale. The tyre
  tracks, pebbles and patches in the image are painted texture, not geometry. It is the same "looks rough, drives
  smooth" problem as Cesium, but with the opposite sign: Cesium had bumps that the image cannot show, and here the
  image shows detail that the physics does not have.
- **Limits of this test:** one run, one surface. Only 3.8 s was "usable": the Husky spawned about 53° off north
  and spent most of the run turning toward the heading, which also explains the higher drone tilt. A label was not
  computed.

## Verdict
**Good as a simulator setup, not yet good for the research question.** Everything technical works in
Rural Australia: spawn, drone, capture and all gates. But this dirt gives almost no vibration signal. The map is
useful only if some surfaces are physically rough: the rocky canyon (`Example_02`), road edges, or scattered stones,
**if they have collision**.

## Next
1. Check collision on `SM_Scatter_*`, `SM_Rock_*` and `SM_Road_01`, and drive over them. The canyon (`Example_02`)
   has 318 rock references.
2. Start each drive by first turning the Husky to the route heading (use `--heading-deg` equal to the spawn heading,
   or turn in place), so the whole run counts as usable.
3. If no Rural Australia surface is physically rough, build the controlled test area (rock and gravel strips with
   collision on flat ground), which is option 4 in the environment recommendation.
