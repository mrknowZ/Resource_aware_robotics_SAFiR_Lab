# STATUS — workstream S (sim-engineer), test track (H1–H3) and captures (S3)

Spec: `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md`. Simulation only.
Simulator: UE 5.4 standalone, `/Game/RuralAustralia/Maps/RuralAustralia_Example_01`, PID 2261147, launched with
`-noraytracing`. If it dies: `rae sim stop --force` then
`rae sim start --ue 54 --map /Game/RuralAustralia/Maps/RuralAustralia_Example_01`.

## Done
- 2026-09-26 (predecessor agent, cut off by usage limit): read plan + KB; relaunched sim with -noraytracing;
  site survey in `experiments/20260926_tt_survey/` (*_60m/120m/250m + `grid20/` + `mosaic20_A.png`).
  Frame: AirSim NED origin = PlayerStart on the road; Husky spawn (0,0), z~1.16, faces 0 deg; road through origin at
  heading -47.9/132.1 deg. Drone local = Husky frame - (3,0,-1).
  Region A: shadow-free clean block ~16 m (E -4..12) x 33 m (N 11..44).
- 2026-09-26 (resumed agent, S): STATUS brought up to date. Site committed: Region A (E -3..13, N 11..44).
- simListAssets: 105 assets; rock-like: SM_Rock_S_01/02, SM_Rock_M_01..03, 24 SM_Scatter_*; shapes Sphere/Cylinder/Cone/EditorCube.
  PITFALL: plugin spawnObject dereferences asset_map.Find() without null check -> only spawn names from simListAssets().
- H1 probe script: experiments/20260926_tt_h1/h1_probe.py (ground/spawn/destroy/measure/drive; uses scripts/tt_probe.py).
  Husky placed (7.00, 6.98, z 0.72) heading 0. Ground z at (12, 7.28) = 0.782 (depth from 6 m).
  SM_Rock_S_01 scale 1 = cluster of 3 rocks (1.33 m x 0.88 m tall, 0.9 x 0.59, 0.8 x 0.27); pivot in the middle at ground.
  Spawn frame = Husky frame (simGetObjectPose returns the requested pose). Depth cam HFOV ~90 deg, 256x144.
  Now TT_H1_rockB = SM_Rock_S_01 scale 0.12 at (12, 7.28, 0.782): protrusion 0.084 m (depth).

- v1 (595 obj) barely visible at 20 m; v2 (1824 obj, rendered ground) visible but fine gravel NOT felt (drive06:
  S1 az std 0.11 vs smooth 0.15; coarse only in patches). Diagnosis (drive07-09, collision_probe/):
  * exact H1 repeat still works (drive09: az ratio 4.1, gx 11.7) -> simulator fine, placement wrong;
  * physics-enabled spawned objects fall THROUGH the landscape (collision_probe/drop_test*.txt);
  * line-trace probe (simTestLineOfSightBetweenPoints, collision_probe/los_probe.py, validated on a spawned cylinder:
    centred to 1 mm, top within 1.5 cm of render): landscape COLLISION surface is 5-9 cm (median 7 cm) ABOVE the
    rendered ground over the strips -> rocks on the visible ground were buried 4-8 cm below the drive surface.
  FIX: build_test_track.py --ground-source collision (default; 0.5 m trace grid, bilinear; 32 s).
- v3 built (`build_test_track.py --seed 0`, Husky parked at (11.5, 9) during the survey): S1 fine 1728, S3 coarse 384,
  2112 objects, parked IMU 59.8/s. Screening drive10 lane E8 N13.5->44.6 @0.9: az std fine 1.34 / smooth 0.17 /
  coarse 2.35; gx 0.17/0.026/0.35; not stuck (min speed 0.46 in coarse); drifted E 8.0 -> 9.0; IMU 65.4/s.
  Previous layouts kept: experiments/20260926_tt_h1/track_v{1,2}_preview/layout*_v{1,2}.json.

- H3 v3 (results/20260926_test_track/frames/, h3_stats_v3.json; 6 north-up 20 m photos, 432 2-m tiles): Cohen's d
  S1-S2 lap_var 3.24 / colour 2.3-2.65; S1-S3 gray_std 2.65; S2-S3 gray_std 2.85 (bare S2-S3 d <= 0.35); LOPO
  nearest-centroid 0.87 vs majority 0.40. 3 E11 frames excluded (drone did not move; frames/_excluded_*).
- scripts/tt_capture_run.py written (place -> rae capture 20 m AGL, --throttle-ki 0.3 -> route.json -> rae check
  with per-strip segments from the actual path).

## Run plan (S3; H2 evaluated on the same runs; lanes 1 m apart, alternate directions)
run01 N E8 | run02 S E7 | run03 N E10 | run04 S E9 | run05 N E6 | run06 S E11 | run07 N E5 | run08 S E10 |
run09 N E11 | run10 S E8 | run11 N E7 | run12 S E6 | run13 N E9 | run14 S E5
Command: `herculesvenv/bin/python scripts/tt_capture_run.py --run N --lane-e E --direction north|south`
(grass tree at (25.3, 9.3) may block lanes E9 north / E9-E10 -- mark INVALID if stuck).

## Progress (S3 series) -- DONE 07:36
- 14/14 runs VALID, H2 pass 14/14 (fine/smooth 12.5-195, coarse/smooth 21.4-609, never stuck): results/20260926_test_track/captures.md,
  h2_runs.json; capture folders experiments/20260926_0719..0735*_tt_runNN_capture (route.json in each).
- RESULTS.md written (H1 PASS, H2 PASS, H3 PASS + caveats). KB entries added. Graphify rebuilt (CURRENT, 159 sources).
- Sim left running (PID 2261147) with the v3 track spawned (2112 TT_* objects); Husky parked at (13.4, 3.6).

## Next (for main / evaluator)
- Nothing pending for S. Main: review + commit scripts (build_test_track.py, tt_capture_run.py, tt_strip_stats.py,
  tt_summarize_runs.py, tt_probe.py, tt_mosaic.py, check_capture.py print fix), KB, results/20260926_test_track/
  (not the npz/png data unless wanted), graphify-out.
- After any sim restart: `herculesvenv/bin/python scripts/build_test_track.py --seed 0` (park Husky outside
  N 13.5-44.5 / E 0.5-15.5 first) to recreate the identical track.


- place: `herculesvenv/bin/python scripts/tt_probe.py place --n N --e E --heading H --agl 20`
- H1: `cd experiments/20260926_tt_h1; herculesvenv/bin/python h1_probe.py spawn|measure|drive ...; h1_analyse.py DIR 16.6 17.6 14.0 21.5`
- track: `herculesvenv/bin/python scripts/build_test_track.py --seed 0` (v3, collision ground)
- H3: `herculesvenv/bin/python scripts/tt_strip_stats.py results/20260926_test_track/frames/h3_stats_v3.json --layout results/20260926_test_track/layout.json results/20260926_test_track/frames/v3_N*_E*_20m.png`
- runs: `experiments/20260926_tt_session/run_series.sh` (run01 by hand: `scripts/tt_capture_run.py --run 1 --lane-e 8 --direction north`)
- summary: `python3 scripts/tt_summarize_runs.py`
