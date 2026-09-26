# Test track for the simulated positive control — H1, H2, H3 and the capture set (workstream S)

**Date:** 2026-09-26 · **Plan:** `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md` · **Simulator:** UE 5.4 standalone,
`/Game/RuralAustralia/Maps/RuralAustralia_Example_01`, `-noraytracing`, ScalableClock 1.0, CPHusky + SimpleFlight drone
· **Git base:** `a869a68` (uncommitted: the scripts listed at the end).

**Integrity note.** Everything here is a **simulation positive control**: the "gravel" and "rocks" are rock meshes
spawned at runtime (`simSpawnObject`, physics off) onto a Fab landscape. Nothing here is evidence about real terrain
or a real robot. No data were edited; failed and superseded runs are kept (named `_INVALID_<reason>` or listed below).
Every number comes from a file named next to it.

## Verdicts

| | Hypothesis | Verdict | Key numbers |
|---|---|---|---|
| H1 | spawned rock meshes have collision the Husky feels | **PASS** (with a placement condition, see H1) | one `SM_Rock_S_01` (scale 0.12, 8-14 cm) in a wheel track: acc-z std rock zone / bare 4.65 and 4.53, roll-rate std 12.8x and 12.8x (2 passes), 4.09 / 11.7x on a later repeat |
| H2 | strips of different treatment give distinct vibration | **PASS** | 14/14 capture runs: Mz fine/smooth 12.5-195 (median 46), coarse/smooth 21.4-609 (median 127); Husky never stuck; coarse > fine in every run |
| H3 | strips visibly distinct at 20 m AGL | **PASS** | 432 2-m tiles from 6 frames: Cohen's d smooth-vs-coarse gray-std 2.85, smooth-vs-fine Laplacian var 3.24, fine-vs-coarse gray-std 2.65; leave-one-photo-out nearest-centroid 0.87 vs majority 0.40; before spawning smooth-vs-coarse areas were indistinguishable (d <= 0.35) |

## Site and frame
- Region A, north-east of the PlayerStart, session AirSim NED (= Husky frame; spawned objects use the same frame —
  `simGetObjectPose` returned the requested pose exactly). Survey: `experiments/20260926_tt_survey/` (predecessor).
- **A roadside wire fence** (invisible from above; posts look like logs) crosses the south-west of Region A along
  heading ~ -51 deg; fence N at lane E: `N_f(E) = 7.5 - 0.8085 (E - 9.1)`. It stopped the first drive
  (`experiments/20260926_tt_h1/drive01_rockB_INVALID_blocked_by_fence`, front camera `stuck_front_cam.png`). All lanes
  start at N 13.5 (>= N_f + 2.5 for E 5-11).

## H1 — do spawned meshes have collision? (`experiments/20260926_tt_h1/`)
- `simListAssets()`: 105 short names; rock-like: `SM_Rock_S_01/02`, `SM_Rock_M_01..03`, 24 `SM_Scatter_*`
  (twigs, leaves, pebble decals). Sizes at scale 1 from before/after depth (`catalogue_scale1/`): `SM_Rock_S_01` is a
  3-rock cluster (1.33 m x 0.88 m tall, 0.9 x 0.59, 0.8 x 0.27), `SM_Rock_S_02` a 4-rock cluster (tallest 0.35 m).
- One `SM_Rock_S_01` at scale 0.12 (protrusion 0.08-0.14 m by depth) at (17, 7.28), right wheel track; Husky from
  (13, 7) heading 0 at ~0.55 m/s (`h1_probe.py drive`, `h1_analyse.py`, zone N 16.6-17.6 vs N 14-16.6 + 17.6-21.5):

  | drive | acc-z std rock / bare | ratio | roll-rate std rock / bare | ratio | IMU genuine/s |
  |---|---|---|---|---|---|
  | drive02_rockC | 1.016 / 0.218 | 4.65 | 0.155 / 0.012 | 12.8 | 78.6 |
  | drive03_rockC_repeat | 1.033 / 0.228 | 4.53 | 0.157 / 0.012 | 12.8 | 76.5 |
  | drive09 (repeat after 2400 spawns/destroys) | 1.001 / 0.245 | 4.09 | 0.152 / 0.013 | 11.7 | 76.9 |

  Front wheels over the rock at N 16.8-16.95 (speed 0.55 -> 0.44 m/s, roll -4.1 -> -5.9 deg: right side lifted),
  rear wheels at N 17.34-17.45.
- `SM_Scatter_05/03_A/03_B/04_B` (scale 1): **no response** — per-metre acc-z and roll-rate std equal to the bare
  lane (`drive05_scatter_test_E7` vs `drive04_baseline_E7`). Rocks at scale 0.06 (3-4 cm): at most a weak az bump.
- **Condition found later (the main problem of the day):** the landscape **collision** surface lies 5-9 cm (median
  7 cm) **above the rendered ground** here. Rocks placed on the visible ground are buried by that much. The H1 rock
  worked because its tallest part (10.5 cm) was centred on the wheel line. See "Problems and fixes".
- Physics-enabled spawned objects fall **through** the landscape (`collision_probe/drop_test*.txt`): not usable.

## Track design (`scripts/build_test_track.py --seed 0`, spec `tt_v3`; `layout.json`, `layout_objects.json`)

| strip | surface | polygon (N, E) | objects | rocks (height above the collision surface) |
|---|---|---|---|---|
| S1 | fine_gravel | N 15-23 x E 2-14 | 1728 | 50 % `SM_Rock_S_02` x0.15-0.19, 50 % `SM_Rock_S_01` x0.06-0.075 (4-6 cm), 18 clusters/m2, min spacing 0.12 m |
| S2 | smooth | N 25-33 x E 2-14 | 0 | bare landscape (natural grass tufts/twigs left as they are) |
| S3 | coarse_rock | N 35-43 x E 2-14 | 384 | 50 % `SM_Rock_S_02` x0.32-0.36, 50 % `SM_Rock_S_01` x0.13-0.145 (10-12 cm), 4 clusters/m2, min spacing 0.3 m |

Rocks stand on the collision surface (`--ground-source collision`, line-trace survey cached in
`ground_grid_collision.npz`), +1 cm sink, random yaw, seeded Poisson-disc placement. 2112 props cost ~25 % of the
frame rate (parked genuine IMU updates 78.6 -> 59.8/s; 66/s while capturing, gate >= 33).
History: v1 (5 / 1.2 clusters/m2, rendered ground) — barely visible (smooth vs coarse d <= 0.65); v2 (15 / 4 per m2,
rendered ground) — visible (LOPO 0.60) but fine gravel not felt (drive06: acc-z std fine 0.11, smooth 0.15, coarse
0.61 in patches); v3 — see H2/H3. Old layouts: `experiments/20260926_tt_h1/track_v{1,2}_preview/`.

## H2 — distinct vibration per strip (every capture run)
Runs: `scripts/tt_capture_run.py` = teleport placement at the lane start with the run heading, `rae capture
--heading 0|180 --distance 31 --agl 20 --tag tt_runNN -- --throttle-ki 0.3` (4 m lead, auto-station, 0.9 m/s,
1 image/s), then `rae check --segments` on the path inside each strip shrunk by 1 m at both ends. Mz = ln(1 + 1-15 Hz
band power of az), label-default Welch (periodic Hann, nperseg = min(256, n), 50 %). Criterion: Mz(rough)/Mz(smooth)
>= 3 for both rough strips in every run, never stuck.

Per run (from `captures.md` / `h2_runs.json`; "end E" = actual lateral end position):

| run | capture folder | dir | lane E | end E | gates | Mz fine | Mz smooth | Mz coarse | fine/smooth | coarse/smooth | H2 | valid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tt_run01 | `experiments/20260926_071932_tt_run01_capture` | north | 8.0 | 8.48 | PASS | 0.823 | 0.031 | 1.866 | 26.3 | 59.6 | pass | VALID |
| tt_run02 | `experiments/20260926_072106_tt_run02_capture` | south | 7.0 | 7.5 | PASS | 0.682 | 0.004 | 1.813 | 166.2 | 441.7 | pass | VALID |
| tt_run03 | `experiments/20260926_072218_tt_run03_capture` | north | 10.0 | 11.94 | PASS | 1.086 | 0.087 | 1.867 | 12.5 | 21.4 | pass | VALID |
| tt_run04 | `experiments/20260926_072329_tt_run04_capture` | south | 9.0 | 10.8 | PASS | 0.743 | 0.014 | 2.213 | 51.9 | 154.6 | pass | VALID |
| tt_run05 | `experiments/20260926_072440_tt_run05_capture` | north | 6.0 | 5.46 | PASS | 0.599 | 0.026 | 1.597 | 23.4 | 62.5 | pass | VALID |
| tt_run06 | `experiments/20260926_072549_tt_run06_capture` | south | 11.0 | 10.11 | PASS | 0.598 | 0.015 | 1.803 | 40.7 | 122.6 | pass | VALID |
| tt_run07 | `experiments/20260926_072701_tt_run07_capture` | north | 5.0 | 5.63 | PASS | 0.792 | 0.018 | 1.366 | 44.0 | 76.0 | pass | VALID |
| tt_run08 | `experiments/20260926_072812_tt_run08_capture` | south | 10.0 | 10.42 | PASS | 0.810 | 0.017 | 2.205 | 48.5 | 132.0 | pass | VALID |
| tt_run09 | `experiments/20260926_072924_tt_run09_capture` | north | 11.0 | 12.85 | PASS | 1.145 | 0.068 | 1.801 | 16.8 | 26.5 | pass | VALID |
| tt_run10 | `experiments/20260926_073044_tt_run10_capture` | south | 8.0 | 9.21 | PASS | 0.424 | 0.005 | 1.763 | 77.3 | 321.6 | pass | VALID |
| tt_run11 | `experiments/20260926_073157_tt_run11_capture` | north | 7.0 | 7.46 | PASS | 0.728 | 0.014 | 1.925 | 51.9 | 137.1 | pass | VALID |
| tt_run12 | `experiments/20260926_073316_tt_run12_capture` | south | 6.0 | 6.27 | PASS | 0.715 | 0.004 | 2.230 | 195.0 | 608.6 | pass | VALID |
| tt_run13 | `experiments/20260926_073428_tt_run13_capture` | north | 9.0 | 9.84 | PASS | 0.666 | 0.042 | 1.902 | 15.9 | 45.3 | pass | VALID |
| tt_run14 | `experiments/20260926_073548_tt_run14_capture` | south | 5.0 | 3.58 | PASS | 0.731 | 0.006 | 1.676 | 117.7 | 269.9 | pass | VALID |

Summary over 14 runs (7 north, 7 south; lanes E 5-11): Mz fine median 0.730 (0.424-1.145), smooth median 0.016
(0.004-0.087), coarse median 1.840 (1.366-2.230). Minimum ratios 12.5 (fine/smooth) and 21.4 (coarse/smooth), both
in run03 (lane E 10, most natural clutter in the smooth strip). All session gates pass in every run: genuine IMU
59.8-66.2 updates/s, 28-31 frames with the Husky in frame 100 %, drone tilt p95 4.2-6.1 deg, drone in height band
100 %, ground/reported speed within 7 %. **Speed confound:** on north runs the Husky overshoots to 1.02-1.14 m/s in the
smooth strip right after the fine gravel (south runs 0.86-0.89), and smooth Mz is higher on north runs (median 0.031
vs 0.006); rough strips run at 0.71-0.91 m/s. Speeds per segment are in `h2_runs.json`.

## H3 — visible at capture height (`frames/`)
Six north-up nadir frames at 20 m AGL (18.1-18.6 mm/px): `frames/v3_N{19,29,39}_E{5,8}_20m.png` (+ JSON with the
drone pose); mosaic with strip outlines `frames/track_v3_mosaic_20m.png`. `scripts/tt_strip_stats.py` cuts 2 m tiles
fully inside a strip (0.25 m margin), resampled to 20 mm/px: `frames/h3_stats_v3.json`.

| strip | tiles | R | G | B | gray std | Laplacian var |
|---|---|---|---|---|---|---|
| S1 fine | 126 | 216.5 ± 6.3 | 148.6 ± 8.3 | 104.1 ± 7.3 | 24.2 ± 2.6 | 3784 ± 501 |
| S2 smooth | 171 | 238.7 ± 10.9 | 186.2 ± 17.2 | 138.1 ± 18.3 | 17.6 ± 6.4 | 1436 ± 851 |
| S3 coarse | 135 | 221.5 ± 7.7 | 165.8 ± 11.3 | 121.5 ± 11.8 | 33.1 ± 3.9 | 2597 ± 438 |

Cohen's d (pooled within-strip sd): S1-S2 R 2.40, G 2.65, B 2.31, gray-std 1.28, Lap 3.24; S1-S3 G 1.71, gray-std 2.65,
Lap 2.52; S2-S3 R 1.79, G 1.37, gray-std 2.85, Lap 1.66. Leave-one-photo-out nearest centroid (5 standardized
features): 0.87 on 432 tiles vs majority 0.40 (frames overlap spatially, so this is not fully independent).
**Confound check:** the same statistics on the bare survey frames taken before any spawn
(`frames/h3_stats_bare_survey_before_spawn.json`, same polygons) — S2 vs S3 d <= 0.35 on every feature, so their
difference now is the treatment. S1's area was already redder than S3's (G d 2.53 bare): part of S1's colour
difference is natural soil; its texture difference (Laplacian var d 3.24 vs 0.58 bare) is the gravel. Laplacian
variance shifts between photo sessions (auto-exposure/lighting), so only same-session comparisons are used.

## Problems and fixes (all in `docs/knowledge_base/`)
1. **Rocks buried under the drive surface** — what: v2 fine gravel not felt; why: landscape collision 5-9 cm above
   the rendered ground, rocks placed on the rendered ground (drone depth); found: exact H1 repeat still worked,
   test rocks placed from depth did not, physics probes fell through, then a line-trace probe
   (`simTestLineOfSightBetweenPoints`, world-origin GeoPoints, validated on a spawned cylinder) measured the offset
   (median -0.070 m, p5 -0.092, p95 -0.050 over the strips); fix: collision-surface survey in `build_test_track.py`;
   evidence: acc-z std fine 0.11 -> 1.34, coarse patchy 0.61 -> 2.35 (drive06 -> drive10). `simulator.md`.
2. **Invisible fence** stopped the Husky — lanes moved beyond it. `simulator.md`.
3. **Spawn null dereference** (from source): unknown asset names would crash UE — assets checked first. `simulator.md`.
4. **IMU rate counted RPC reads** in my own new script (387/s) — counts value changes now (78.6/s). `capture.md`.
5. **Drone ignored a 2.7 m move** — 3 duplicate frames excluded (`frames/_excluded_drone_did_not_move/`). `capture.md`.
6. **`rae check` printed "Welch Hann 128"** while computing the label default — print text fixed in
   `scripts/check_capture.py` (numbers unchanged). `capture.md`.

## Caveats for the evaluator (E)
- Lanes are 1 m apart and patches 5 m wide, so runs overlap spatially (leave-one-run-out has spatial leakage for
  image models; group by `route.json` `lane_e_m` / direction if needed). Rocks push the Husky ~0.5-1 m sideways per
  run; use the logged path (`start_ne_actual`/`end_ne_actual`, pose files), not the lane value.
- The smooth strip keeps natural twigs and grass tufts (some visible in frames); its Mz is small but not zero.
- Speed overshoots on leaving a rough strip (run01 smooth segment 1.09 m/s); speed is in `h2_runs.json`.
- Rocks float ~7 cm above the visible dirt (they stand on the collision surface); from 20 m this shows only as
  shadows. Strip colour of S1 is partly natural soil (see H3).
- The track exists only in the running simulator; after a restart rebuild it with
  `herculesvenv/bin/python scripts/build_test_track.py --seed 0` (Husky parked outside N 13.5-44.5 / E 0.5-15.5).

## Files
- Scripts (new): `scripts/build_test_track.py`, `scripts/tt_capture_run.py`, `scripts/tt_strip_stats.py`,
  `scripts/tt_summarize_runs.py`; predecessor's `scripts/tt_probe.py`, `scripts/tt_mosaic.py`. Edited:
  `scripts/check_capture.py` (print text only).
- This folder: `layout.json`, `layout_objects.json`, `ground_grid_collision.npz`, `ground_grid_rendered.npz`,
  `captures.md`, `h2_runs.json`, `frames/`, `STATUS.md`.
- Experiments: `experiments/20260926_tt_h1/` (H1 probes, drives 01-10, catalogue, collision probes, v1/v2 previews),
  `experiments/20260926_tt_session/` (series script + logs), capture folders listed in `captures.md`.
