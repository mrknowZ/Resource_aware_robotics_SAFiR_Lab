# Work log — completing the Fortin et al. reproduction (simulation), 2026-10-02

Plan (fixed before data/training): `docs/plans/PAPER_COMPLETION_PLAN_2026-10-02.md`. Newest entry at the bottom.

## Step 0 — 06:50 UTC: gap analysis and plan
- Paper re-read from `literature/UAV-assited-paper.pdf` (Sec. III–IV). Four experiments: Table I (UAV vs UGV, 3 metrics,
  5-fold CV), Fig. 3 (distance), Fig. 4 (blur), Fig. 5 (per-metric maps/paths, field run).
- Existing: Mz UAV-vs-UGV at Region A (`results/20261001_bev_vs_drone/`, mixed result), Mz maps/paths at 3 locations,
  Mω label code, front-BEV builder (1.5–5.5 m ahead), loro/split CV. Missing: Mp, the paper protocol, Fig. 3/4,
  per-metric maps, multi-location view comparison.
- Workstreams W1–W4 assigned (plan §7).

## W1 — captures (sim-operator)
- 07:13 UTC: `rae status`: standalone RA01 simulator (UE 5.4, PID 3645378) serving 41451/41452; Track D spawned (per
  caller). Drone follower PID 3743004 (`drone_follow.py --agl 10`) stopped with SIGINT. Run loop written:
  `results/20261002_paper_completion/captures/run_captures.sh D|C|A [first]` (tt_capture_run defaults + `--front-hz 2`;
  retry once only if no CAPTURE_DIR).
- 07:14–07:15 UTC: test run D run 1 (foreground): `experiments/20261002_031437_pcD_run01_capture` (lane N -286 east),
  gates PASS (ground/reported 0.861/0.86 m/s, Husky in frame 100 %, IMU 72.7 genuine/s), strips S1–S3 crossed,
  Husky1/front_rgb 78 PNG, Husky1/control.txt 584 ticks. Mz coarse 1.152 / smooth 0.00055 / fine 0.617.
- 07:15–07:24 UTC: D runs 2–8 detached (`captures/run_captures_D.log`). Runs 2, 4, 5 PASS. Run 3 (N -290 east) STUCK
  in S1 after 9 s (0.00 m in 3 s at throttle 0.85), gate FAIL, kept. Runs 6–8 (N -287 W, -291 E, -293 W) drove all
  three strips but FAIL "imu genuine updates 28.6 / 27.5 / 29.6 /s" (runs 1–5: 70–79 /s). Cause (observed): another
  agent's GPU training `results/20261002_paper_completion/e1_table1/pilot_epochs/pilot.py` (PID 3777139) started
  07:20:15 UTC, GPU 98 % util, 12.6 GB — run 6 started 07:20:07. The Husky IMU updates once per rendered frame, so GPU
  contention halves the IMU rate. Not retried (they drove; protocol). Captures now wait for a GPU free of other jobs.

## W3 — protocol and ablations (evaluator)
- 07:05 UTC: read plan, Research Integrity, paper notes, `results/20261001_bev_vs_drone/`, loro/split CV, compare_views,
  bootstrap_eval, the three regressors. Simulator not touched. No commits (main session commits).
- 07:15: wrote `scripts/paper_protocol_cv.py` (paper protocol runner: ResNet18 ImageNet fine-tuned + 512-256-64-1 sigmoid
  head; optional frozen DINOv2/DINOv3 + same head on train-standardised pooled features; train-only min-max labels;
  batch 256, Adam lr 5e-5, 256 px; 5-fold grouped by patch_id via hash order (identical folds across views), grouped
  90/10 train/val; `--folds-json` strict folds; `--views-field`; `--blur-sigma-px`; outputs readable by
  bootstrap_eval/compare_views via `cluster_map.json`), `scripts/blur_ablation.py` (E3), and
  `scripts/tests/test_paper_protocol_cv.py`: **8 passed** (fixture data only; run with
  `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, the ROS launch_testing plugin breaks pytest collection in ros2_env).
- 07:20: epoch pilot, VALIDATION CURVES ONLY (fold k0, 200 epochs, ResNet18, both views, Mz/Mω; pilot test predictions
  discarded unread): `e1_table1/pilot_epochs/`. Curves flat after ~25 epochs; val at 100 within 0.002 of 200.
  **Fixed: 100 epochs, best-val checkpoint, seeds 0 1 2, for every model.** (~44 s per ResNet18 fold-seed on 710 samples.)
- 07:26: E1 validation on the existing Region A 2.5 m pairs (888 paired samples, 22 runs): `e1_table1/regionA_existing/run.sh`
  (log `run.log`), ResNet18 + DINOv2 + DINOv3, Mz and Mω, both views; then bootstrap + compare_views.
- 07:30: E3 blur table from the real front-camera geometry (`e3_blur/regionA_existing/blur_table.{json,md}`): f = 641.1 px
  (HFOV 89.90°, 1280 px, from 22 captures' `front_camera_info.json`), h 0.78 m, nominal pitch −20° (measured from the
  per-frame camera quaternions: median −21.7°, p5–p95 −26.4…−17.6°, includes robot pitch). Ground-pixel height
  0.003 m (1 m) … 0.187 m (10 m) → σ_y 0.08 … 4.78 px of the 64-px / 2.5 m drone patch (0.039 m/px). Note: the drone
  camera is 1280² px, 60°, at 20 m → native 0.018 m/px; the stored patch is 0.039 m/px, so for d ≤ 4 m the simulated
  blur is below one stored pixel.
- 07:26 UTC: GPU free again (pilot finished); parked IMU 82.6 genuine/s.
- 07:26–07:28 UTC: Track C rebuild exactly as instructed (`--spec .../track_C_spec.json --seed 2`, fresh collision
  survey): asset/n/e/scale/yaw identical for all 2112 objects but `ground_z`/`z` differ by up to 0.73 mm (survey binary
  search stops < 1 mm) -> NOT identical; kept as `captures/track_C_rebuild_resurvey_NOT_IDENTICAL/` (with build.txt);
  not driven. Rebuilt with the original Track C ground grid (`--ground-cache
  results/20261002_second_location/track_C/ground_grid_collision.npz`, which the original build used):
  `captures/track_C_rebuild/` — `objects` identical to `results/20261002_second_location/track_C/layout_objects.json`
  (Python `==` True; S1 0, S2 384, S3 1728), TT_* in scene 2112.
- 07:29 UTC: W3 GPU jobs running (`paper_protocol_cv.py` x2, `blur_ablation.py`); parked IMU 0.8–33 /s. Not stopped
  (other agents' processes). Run loop changed: before each drive, wait without limit until
  `captures/imu_rate_probe.py` (getter-only, 5 s) measures >= 55 genuine updates/s.
- 07:42 UTC (W3): **W3 GPU jobs SUSPENDED (SIGSTOP, PIDs 3788331 E1 drone_Mz and 3790781 E3 d00; not killed)** after
  reading W1's 07:29 note that they drag the parked IMU to 0.8–33 updates/s (< 55 gate). Captures take priority.
  W1/main session: append a line here when the capture batch is finished (or when the GPU may be used); W3 then
  resumes with SIGCONT. GPU memory (~20 GB) stays allocated while suspended.

## W2 — labels and datasets (data-builder)
- Start: read plan §3, Research Integrity, `docs/knowledge_base/{data_pipeline,capture}.md`,
  `results/20261001_bev_vs_drone/{RESULTS,WORKLOG}.md` and the drone-build logs `results/20261001_bev_drone_{seed0,heldout}/`.
  Region A capture list = `experiments/20261001_00*_bev_tt_run{01..14}_capture` (layout `track_seed0`) and
  `…_bev_tth_run{01..08}_capture` (layout `track_seed1`); all 22 settings snapshots identical (md5 d4317eba…), Husky spawn 0.
- **A. Mp_sim** (`ml/terrain_costs/labels.py compute_mp_sim`; importer `control.csv`; pipeline field `Mp_sim`, smoothing as
  Mz/Mω; `--metric Mp_sim` in loro_cv, split_cv, colour ridge, pc_eval_report, positive_control_pipeline and the three
  trainers; loro/split CV refuse datasets with samples lacking the metric). Clock check `scripts/verify_control_clock.py`
  on 4 captures (s3_cal01, ttd_run01, ttc_run01, cmd_straight01): median residual 6–9 mm at lag 0, best lag 7–15 ms → same
  clock. Tests: terrain_costs 27 pass (4 new), aerial_features 36 pass (5 new).
- **B. strict paper config refused:** patch 1.5, spacing 0.3, window = patch/speed → 9 (seed0) / 6 (held-out) samples, all
  driven ≤ 0.75 m/s; 1077 / 621 "window too short for two low-band cycles"; acceptance FAIL (per-run count, Mz–speed).
  Kept as `datasets/20261002_paper_regA_*_drone_p15_strict_INVALID_window_too_short`. Welch: 1.67 s window → Δf 0.60 Hz,
  first in-band bin 1.20 Hz; 2.0 s → 1.49 Hz (single Hann segment in both). Band NOT changed; gate NOT relaxed.
- **B. declared deviation built:** `--label-window-min-s 2.0` (window = max(1.5 m/speed, 2 s); in practice 2.00–2.15 s)
  + `--multi-view`; same gates/overrides/`--imu-from-motion` as 2026-10-01. Drone 949 / 552 (acceptance PASS, Spearman
  Mz–speed −0.19 / −0.30), robot-in-patch removed (40 / 24 samples, 6 / 4 extra views) → `_clean` 909 / 528; front twin
  1040 / 597; paired 909 / 528 (labels differed in 22 / 12 samples by smoothing, max |ΔMz| 0.138 / 0.094) → merged `_all`
  1437. Surface oracle (Mz, LORO): d = −0.232 [−0.273, −0.189] / −0.219 [−0.283, −0.148].
- Robot checks: dark-blob scan of every patch and view (raw drone 15 patches > 5 % very dark → clean 0; clean max 0.07 %;
  the darkest extra views are logs/bushes, inspected), contact sheets viewed (`datasets/contact/`); front views cannot
  contain the robot (dark tiles = raised bushes stretched by the BEV, inspected).
- **C.** `…_front_dist1to10` (every view with camera 1–10 m from the patch centre; min lead 0, max 14 s) 1040 / 597 patches,
  17021 / 10061 (patch, frame) rows in `…_byview`; actual range 1.26–10.0 m (a patch centred < 1.26 m leaves the image).
  Finding: flat-ground BEV misregistration grows with distance (median implied shift 0.09 m at 1–2 m, 1.1 m at 6–7 m,
  2.5 m at 9–10 m; `datasets/bev_height_check_regA_*.json`).
- 07:46 UTC: Region A done. Logs, scripts, stats: `results/20261002_paper_completion/datasets/` (README.md, build_regionA.sh, stats_regionA.md). Next: wait for W1 (C, D, A with control log).
- 07:46–07:53 UTC (W3): E3 on 2.5 m data aborted (superseded by W2's 1.5 m patches; `e3_blur/ABORTED_regionA_2p5m_superseded_by_1p5m/`),
  the suspended 2.5 m E1 job killed (old code without a GPU guard; partial kept as
  `e1_table1/regionA_existing/ABORTED_drone_Mz_suspended_no_gpu_yield/`). Cost to W1 recorded honestly: W3's epoch
  pilot (07:20) caused D runs 6–8 to fail the IMU gate (W1 07:24 note).
  **GPU guard added to `paper_protocol_cv.py`:** before every epoch it waits while a capture/drive process runs
  (pgrep `run_captures.sh|tt_capture_run.py|drive_straight_capture.py|rae capture|drive_planned_path|follow_path`) or
  while `results/20261002_paper_completion/GPU_HOLD` exists — **any agent can `touch` that file to pause W3 training**
  and `rm` it to release. Added `--test-all-views` (E2), `scripts/paper_table1.py`, `scripts/distance_ablation_report.py`.
  Tests: `scripts/tests/test_paper_protocol_cv.py` 10 passed.
- 07:53 UTC (W3): queue `run_w3_regionA_p15.sh` (log `run_w3_regionA_p15.log`): E1 (P) on W2's 1.5 m Region A pairs
  (`datasets/20261002_paper_regA_pair_{drone,front}_all`, 1437 samples, 22 runs, views sampled per step) Mz/Mω ×
  ResNet18/DINOv2/DINOv3 → Table I; E2 on `…_front_dist1to10` (1637 patches, 27082 views 1–10 m); E3 blur
  (1.5 m patch, 0.0234 m/px → σ_y 0.12 … 7.97 px for d = 1 … 10 m; `e3_blur/regionA_p15/blur_table.md`); then the
  2.5 m runner validation.
- 07:29–07:52 UTC: Track C runs (`captures/run_captures_C.log`); waited 07:29–07:40 for the render rate (parked
  2.0–32 /s), then 59.6–93 /s before each drive. Runs 1, 3–8 PASS (all strips). Run 2 (N -83 west) STUCK at t 24.5 s
  (0.08 m in 3 s at throttle 0.85), crossed S2/S3 only, gate FAIL, kept. Run 5 attempt 1 captured nothing:
  "IMU logger did not start: Connected!" (drive_straight_capture.py line 263: no "simulator-clock origin" line from
  imu_logger.py within 20 s; cause not determined, code not edited); its empty folder renamed
  `experiments/20261002_034638_pcC_run05_INVALID_imu_logger_did_not_start_capture`; attempt 2 PASS.
  Summary: `captures/track_C_rebuild/captures.md`, `h2_runs.json` (7 valid of 8). Track D summary written to
  `captures/track_D/` (not into `results/20261002_third_location/track_D/`, which holds the tracked truth-run summary).
- 07:52–07:53 UTC: Region A rebuild (`--seed 0 --ground-cache results/20260926_test_track/ground_grid_collision.npz`):
  `captures/track_A_rebuild/` — `objects` identical to `results/20260926_test_track/layout_objects.json` (True;
  S1 1728, S2 0, S3 384). Region A runs launched (`captures/run_captures_A.log`).
- **07:58 UTC (W2) — FOR W1 / MAIN SESSION: the new pc{C,D} captures have the Husky front camera LEVEL, not pitched −20°.**
  Every `experiments/20261002_*_pc{C,D}_run*_capture/airsim_settings.json` has `Vehicles.Husky1.Cameras.front_center.Pitch
  = 0.0` and the logged camera pose (`Husky1/front_camera_pose.txt`) gives a median camera pitch of −1.4…−1.8° (vehicle
  pitch only); Region A's `bev_*` captures: snapshot −20.0, measured −22.5°. The front view at C/D is therefore a different
  camera geometry from Region A and from plan E3 (pitch −20°): the near ground starts ~1.4 m ahead instead of ~0.7 m and
  the BEV pixel footprint differs. W2 builds the C/D datasets anyway (the BEV uses each frame's own camera pose, so
  registration is still correct) and records the pitch, but front results must not be pooled with Region A's without
  saying so. If −20° is wanted, `~/Documents/AirSim/settings.json` needs the 2026-10-01 edit (backup
  `settings.json.bak_20261001_before_bev`, see `results/20261001_bev_vs_drone/WORKLOG.md` step 4) before the A captures.
- 07:53–08:04 UTC: Region A runs (`captures/run_captures_A.log`), parked rate 64.8–70.6 /s before each drive; all 8 PASS,
  all strips crossed, none stuck. Summary `captures/track_A_rebuild/captures.md`, `h2_runs.json` (8 valid of 8).
  Driving IMU rate per run: D 1–5 70–79 /s; C 56–61 /s; A 56–64 /s (gate passes; reason for the C/A vs D difference
  not determined — props location or residual GPU load; earlier Region A note: ~65 /s driving with props).
- 08:04 UTC: every driven capture (8 D, 8 C, 8 A) has non-empty `Husky1/front_rgb` (24–80 PNG, no zero-byte files)
  and `Husky1/control.txt` (145–606 ticks). Totals: D 4 valid / 8, C 7 / 8, A 8 / 8 (19 / 24).
- 08:05 UTC: drone follower restarted (`scripts/run_australia_simulation.sh follow`, PID 3841332, 10 m AGL);
  `run_australia_simulation.sh check`: PASS (simulator answers; Husky at rest, tilt 2.81°; drone 10.0 m above).
  Simulator left running with the Region A seed-0 track spawned (2112 TT_*), not Track D.

## Main session — decisions on W1 (≈ 07:45 UTC)
- **Track C rebuild via the original ground cache: accepted.** All 2112 objects identical to the Track C record; the
  fresh-survey rebuild differed only in ground height by ≤ 0.73 mm (kept as `track_C_rebuild_resurvey_NOT_IDENTICAL/`).
- **D runs 6–8 failed the IMU gate (27.5–29.6/s) because W3's GPU training started during them** (main-session
  scheduling error: training was allowed in parallel with captures). The gate worked as designed. They stay as failed
  records. **Replacement runs** pcD_run09–11 on the same lanes (N −287 west, −291 east, −293 west) will be driven when
  no GPU training runs, with W1's parked-IMU probe (≥ 55/s) before each drive. This is a re-drive for a documented
  external cause, not a retry of a terrain outcome; stalls (pcD_run03, pcC_run02) are NOT re-driven.
- Rule from now on: **no GPU training while the simulator captures.** Captures and training are scheduled in turn.
- Open: "IMU logger did not start" (pcC_run05 attempt 1, `drive_straight_capture.py:263`) — cause not found yet.
- "IMU logger did not start" (pcC_run05 attempt 1): the logger printed "Connected!" but never the version line that
  `confirmConnection` prints next, i.e. it stalled inside its first RPC calls for > 20 s (it did not exit: no error
  text). At that time (07:46 UTC) W3's GPU jobs were loading the simulator. **Likely cause: RPC stall under GPU load —
  not proven.** The check is safe (nothing captured, retry passed); no code change.
- **GPU idle window: from 08:15 UTC** (W3): `GPU_HOLD` created at 08:15; W3 training paused (verified: runner log 'yielding GPU'). Auto-release at 08:15 + 15 min (detached `sleep 900; rm GPU_HOLD`). W3 runs also pause by themselves whenever a capture/drive process is running.
- 08:00–08:24 UTC (W2): **E. new locations.** C (W1 done 07:52), A (done 08:04), D (W1 log "done D" 07:23; runs 03, 06–08
  failed their capture gates and were not re-captured by 08:24 — built from the 4 valid runs).
  Problems met and fixed (each in `docs/knowledge_base/data_pipeline.md`): (1) 4 of 7 C runs blocked whole at preflight
  by one isolated 52–78 ms IMU gap → planned per-window policy `--imu-gaps-per-window` applied to A/C/D (windows spanning a
  gap still rejected); first build kept `*_SUPERSEDED_wholerun_preflight`. (2) Mp_sim absent on all C samples: the
  capture loop pauses 0.30–0.34 s at every drone image and my 0.25 s gap limit treated that as missing; limit → 0.5 s
  (the simulator holds the last command), test added, build kept `*_SUPERSEDED_mpsim_gap025`. No model had been trained.
- Results: paired A/C/D 493 / 405 / 277 (Mp_sim 492 / 405 / 277), acceptance PASS at all three, strict paper window
  1 / 2 / 0 samples (INVALID). Merged `20261002_paper_pair_{drone,front}_ACD` (1175) and `…_ACD_mpsim` (1174).
- **Findings for W3 / main:** Mp_sim tracks the PI controller (Spearman with prior throttle 0.72–0.99) and slope, not the
  ground (≈ 0 with Mz); the A/C/D front camera is level (pitch 0°) unlike Region A (−20°); BEV flat-ground shift at C
  reaches ~2.5 m at 6–7 m. Full table: `results/20261002_paper_completion/datasets/README.md`.
- 08:30 UTC (W3): GPU_HOLD released (idle window 08:15–08:30). W3 training continues, still pausing automatically whenever a capture/drive process runs; `touch results/20261002_paper_completion/GPU_HOLD` pauses it again at any time.
- 08:34 UTC (W2): polled 10 min for D re-captures: none (no capture process; W1 loops for D, C, A all logged "done").
  W2 handed over with D = 4 runs; rebuild recipe in `datasets/README.md`. Tests: scripts/tests 61 pass + 1 W3 test failing
  for a missing torchvision in /usr/bin/python3 (`test_paper_protocol_cv.py`, not W2's); ml/aerial_features/tests +
  ml/terrain_costs + ml/costmap 78 pass. Graphify STALE (many agents' changes) — left for the main session to rebuild.

## Main session — decisions on W2 (≈ 08:30 UTC)
- **Label window: the declared deviation `max(1.5 m / v, 2.0 s)` (`p15w2` datasets) is accepted as primary.** Reason:
  the builder's 2-cycle rule rejected the paper's 1.67 s window (strict builds kept 0–9 samples, all from slow
  driving — selected by speed, so invalid; kept as `*_strict_INVALID_window_too_short`). W2 showed the Welch bin grid,
  not the window rule, sets the real low band edge (first in-band bin 1.49 Hz at 2 s, 1.20 Hz at 1.67 s, 1.98 Hz for
  the paper's 1 s); a uniform 2 s window gives every sample the same grid. Reported as a deviation everywhere.
- **Mp_sim is controller-dominated** (Spearman with prior-5 s throttle 0.96 / 0.72 / 0.99 at A/C/D; surface means do not
  follow roughness). Finding, not a failure to hide: in this simulator the commanded energy at constant target speed
  does not respond to the spawned rocks the way a real vehicle's power does. Mp_sim models are scored against a
  prior-throttle baseline (instruction sent to W3).
- **Front camera pitch differs** (Region A captures −20°, new A/C/D 0°): no pooling of front-view results across them.
- Location D has 4 valid runs; 3 replacement runs (pcD_run09–11) pending a GPU-idle window.

## Main session — W4 prep (≈ 08:45 UTC)
- `scripts/analyze_drive_test.py`: per-window **Momega** and **Mp_sim** (W2's `compute_momega` / `compute_mp_sim`,
  unsmoothed per window), totals `measured_Momega_x_m`, `measured_Mp_sim_total`. Regression: Mz per window and per drive
  identical to the committed Location D analysis (6 drives).
- Location D drive test re-scored on all three metrics (scratch, to be re-run in E4): straight vs planned —
  Mz × m 13.5–17.0 vs 1.1–2.7; **Momega × m 3.9–4.2 vs 0.56–0.58 (−86 %)**; **Mp_sim 14.9–15.1 vs 26.8–27.7 (+80 %, about
  the +44 % longer path at a higher mean commanded throttle)**. Consistent with W2: in this simulator the commanded
  energy tracks distance and the controller, not the rocks, so an Mp_sim-optimal path is close to the shortest path.
- New `scripts/make_field_spec.py` (+ 2 tests): seeded field of scattered rock/gravel blobs for the E4 (Fig. 5) test.

## Main session — E4 (paper Fig. 5) design, fixed before any E4 drive (≈ 15:45 UTC)
- **Site E:** a location never driven before, found by a fresh survey (no trees/fence within 3 m of the field box).
  **Field, not lanes:** `scripts/make_field_spec.py --rock 3 --gravel 3 --radius 3.2 --gap 2.5 --seed 4` in a ≈ 40 × 30 m
  box (same fills/object counts as a track; blob arrangement never seen in training). Built with build_test_track.py.
- **Maps:** 20 m nadir frames on a grid covering the box (as for Tracks C/D), final per-metric models from W6
  (models/20261002_paper_final/: Mz, Momega, Mp_sim; ResNet18 primary), `build_costmap.py`.
- **Paths (start → goal across the field, ≈ 35–40 m):** baseline = shortest feasible path (cost = distance only,
  obstacle layer + no-go lines as `plan_drive_paths.py`); one Dijkstra path per metric with cost = the model's
  NORMALISED prediction in [0, 1] (sigmoid output, same scale for all three) and distance weight 0.1.
- **Drives:** baseline and each metric path, 3 drives each (12), alternating, Region A path controller; all three
  metrics measured on every drive (`analyze_drive_test.py`, 3 m windows).
- **Criteria:** Mz path measured Mz × m < 50 % of baseline in every pair; Momega path Momega × m < 50 % of baseline in
  every pair; all gates PASS. **Prediction for Mp_sim (from W2 and the Location D re-scoring):** its path will NOT save
  commanded energy vs the baseline (the proxy tracks distance and the controller, not the rocks) — reported either way.

## W6 — strict E1, Mp_sim, corrected views (evaluator)
- 15:30 UTC: read plan §2/§5, Research Integrity, this WORKLOG (W2/W3 + main-session decisions are binding: 2 s window
  deviation; Mp_sim = simulator proxy scored against a prior-throttle baseline; Region A (front pitch −20°) and the
  new A/C/D captures (0°) are never pooled for front-view results), W3's tools and Region A results. Simulator not
  touched; no commits; dataset/label code not edited (W5 owns the tilt-aware projection).
- 15:40 UTC: E1 (P) at Locations A and C started (`e1_table1/w6_scripts/run_e1P_loc.sh A|C`, logs
  `run_e1P_loc{A,C}.log`, outputs `e1_table1/loc{A,C}_p15/`): W3's protocol unchanged (5-fold by patch_id, 100 epochs,
  best-val, seeds 0 1 2, ResNet18 + frozen DINOv2/DINOv3, views sampled per step, GPU guard). Both yield at start:
  pcD_run09 (W1's D replacement) is capturing. D and the pooled A/C/D (P) and (S) wait for W5's rebuilt D datasets;
  the old 4-run D set is not used for final tables.
- **Pre-registered prediction for the tilt-registered drone view (written 15:42 UTC, before any `*_tiltreg` dataset
  exists or is trained on).** Hypothesis H_mis: the drone's inversion vs the paper (front beats drone; blur improves
  the drone) is caused by misregistration of the level-flight homography on a tilting body-fixed camera. If H_mis
  holds, then with the tilt-registered drone view, on the same samples, protocol and seeds:
  (1) drone RMSE (Mz, ResNet18, whole) drops vs the standard drone view (paired cluster-bootstrap CI of
      RMSE_tiltreg − RMSE_std below 0);
  (2) UGV − UAV moves toward the paper's direction (Δ = RMSE_front − RMSE_drone increases; i.e. the −31 % at Region A
      becomes less negative, or positive);
  (3) E3: blur no longer improves the drone model (RMSE(d) − RMSE(0) CIs include 0 or are > 0 for d ≥ 3 m).
  If none of (1)–(3) holds, H_mis is not supported; partial outcomes are reported as partial. Whatever happens is
  reported; the prediction is not edited afterwards.
- 15:43 UTC (main): D replacements pcD_run09–11 (`captures/run_D_replacements.sh`, log `.log`): Track D rebuild identical (`captures/track_D_rebuild/`); all 3 PASS (IMU 58.8–63.0/s driving, parked 65–78 before each). D now 7 valid runs (01,02,04,05,09,10,11).
- 15:46 UTC (main): GPU_HOLD set for the E4 site survey and field work (simulator in use).

## W5 — tilt-aware registration (data-builder)
- 15:20–15:48 UTC: read plan, Research Integrity, W2/W3 sections, `datasets/README.md`, build scripts, `data_pipeline.md`.
  Simulator not touched; nothing committed.
- **Code (opt-in, default unchanged):** `ml/aerial_features/hercules_import.py` — `tilted_world_to_pixel` (full camera
  pose = drone attitude slerp-interpolated at the image time ∘ camera mount Roll/Pitch/Yaw from the capture's
  `airsim_settings.json`, camera '3': 0/−90/0, offset FRD (0, 0, 0.1) m, 1280², 60° → fx 1108.5 px), optional local
  ground (`husky_track`: plane at the Husky track height nearest the boresight ground point, from the logged Husky
  poses). Flags `--drone-projection tilt --drone-ground husky_track` in `import_scripted_capture.py`,
  `build_route_dataset.py`, `positive_control_pipeline.py`. Default `level`/`plane` takes the old code path unchanged
  (manifests byte-identical: the new manifest key is written only for non-default options).
- Settings check: camera '3' has no `Gimbal` block in any capture snapshot (all 11 pcD + others identical md5 per site).
- Timing (all 5 W2 drone sets): every drone pose row is logged 0.222–0.286 s (median 0.237–0.240 s) AFTER its image
  (`getMultirotorState` is called after `simGetImages` returns); the previous row is ~1.0 s before. Interpolation
  at the image time therefore leans ~80 % on the later row.
- **Validation (independent: bumper never used to build a projection)**, `scripts/drone_tilt_registration_check.py`
  → `registration/tiltcheck_*.json`. Same frames, level vs tilt (all detected frames; error = bumper ground point −
  Husky pose):
  p95 2.24→1.36 (loc A), 2.59→1.24 (C), 2.60→1.18 (D), 2.27→1.31 (Region A seed0), 2.19→1.13 (held-out); medians
  0.37–0.46 → 0.34–0.39 m. Frames with tilt > 3°: median 0.95–1.74 → 0.74–0.97 m. Frames with tilt ≤ 1°: slightly
  WORSE with tilt (median 0.18–0.32 → 0.29–0.31 m) — recorded, cause not determined (attitude interpolation across
  the ~1 s bracket is the candidate).
- **Body-fixed camera VERIFIED:** regressing the level error on the shift the tilt model predicts gives slope 0.74–0.98
  along-track (r 0.65–0.77) and 1.10–1.38 lateral (r 0.67–0.92) at all 5 sets; a gimbal would give ~0. Tilt is a real
  cause of the misregistration tails.
- **Decision fixed BEFORE building (15:48 UTC):** `*_tiltreg` = `--drone-projection tilt --drone-ground husky_track`,
  attitude interpolated at the image time (δ = 0). The time-offset scan (median error lowest at δ ≈ +0.2 s; nearest
  pose row: median 0.17–0.25 m but p95 1.47–1.59 m, worse tail) is a diagnostic only and is NOT used to build —
  choosing δ with the fiducial would fit the correction to its own test.
- D replacement runs pcD_run09–11 (`run_D_replacements.log` "=== 15:43:13 done"): all three check.json PASS
  (62.6 / 58.8 / 63.0 genuine IMU updates/s), settings md5 identical to runs 01–08, track_D_rebuild layout objects
  == track_D (True). D "r7" = runs 01 02 04 05 09 10 11.
- Build recipe: `registration/build_w5.sh` (regA_tilt | loc_tilt A|C|D_r7 | locD_r7_level | merge).
- 15:46–16:00 UTC (main): E4 site search `rae survey e4search --alt 120` → `experiments/20261002_e4search_survey/`: P3 (300.4, 50.0), P4 (49.7, 300.3), P5 (−150.1, −300.3) reached at 116–121 m; **P1 (−350, 150) and P2 (−300, −150) NOT REACHED** (drone stopped near (−300, 70) at only 26–32 m above ground; cause not investigated — possible obstacle or map limit). Photos not yet inspected; site E not chosen yet.
- 15:43–16:00 UTC (W6): W1's pcD_run09–11 finished 15:43; main set `GPU_HOLD` 15:43 (E4 survey). W6 jobs yielded the
  whole time: only DINOv2 feature extraction ran (15:41–15:43); **no model was trained, no prediction exists.**
  Side observation: the guard's `pgrep -f` also matches other agents' transient `bash -c` command lines that contain
  the pattern text (e.g. a polling loop), giving short spurious pauses — harmless (pauses only), noted.
- Tools written (none run on real data yet except where stated):
  `scripts/mpsim_prior_throttle_baseline.py` (Mp_sim proxy vs prior-throttle baseline: OLS Mp_sim ~ prior throttle
  of the 5 s before the window, fitted per fold on train+val groups only, cluster bootstrap by run; skill only if
  model − prior CI < 0). **Data check (no model):** prior throttle covers all 1174 old `_ACD_mpsim` samples (0 NaN);
  Pearson r(prior, Mp_sim) A 0.947 / C 0.824 / D(old 4 runs) 0.983, pooled 0.938 — the baseline will be very hard to
  beat. `scripts/compare_evals_common.py` (paired comparison of two evals on common, equal-target samples; validated:
  reproduces paper_table1's Region A Mz ResNet18 Δ −0.085 [−0.113, −0.058] exactly). `scripts/paper_final_train.py`
  (one final paper-protocol model on 90/10, saves `model.pt` format `paper_protocol_cv/v1` with train min/max, DINO
  feature mu/sd) + loader path in `scripts/build_costmap.py` (`Predictor` auto-detects the format; sigmoid output
  de-normalised with the stored training min/max; inputs exactly as paper_protocol_cv). `scripts/paper_protocol_cv.py`:
  behaviour-neutral `keep_state` hook in `train_one`. Tests: `scripts/tests/test_paper_final_train.py` (fixture
  round-trip trainer → build_costmap.Predictor, ResNet18 + DINOv2, atol 1e-5) + W3's 10: **12 passed**
  (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/holetown/ros2_env/bin/python3 -m pytest -q scripts/tests/test_paper_final_train.py scripts/tests/test_paper_protocol_cv.py`).
  Queue helper `w6_queue/job.sh OUT DATASET METRIC NOTE` (paper_protocol_cv + bootstrap_eval); LOLO spec
  `e1_strict/folds_lolo_ACD.json` (field `location`, test A / C / D).
- **PAUSED at 16:00 UTC (W6), on the main session's instruction (user pause).** Stopped by exact PID: 12109/12110
  (run_e1P_loc.sh C/A), 12116/12117 (paper_protocol_cv.py, yielding), 24270 (my GPU_HOLD wait loop). Partial outputs
  (protocol/folds/cluster_map only, no predictions) renamed `e1_table1/loc{A,C}_p15/drone_Mz_INCOMPLETE_stopped_pause_1601UTC`.
  No W6 process running; GPU holds only the simulator.
  - **Done:** tools + tests above; pre-registered tilt-registration prediction (above, 15:42 UTC).
  - **Not done (no results exist):** task 1 E1 (P) at A/C/D_r7 and pooled; task 2 E1 (S) LOLO; task 3 Mp_sim vs
    prior throttle; task 4 tiltreg E1 (P, S) + E3 blur; task 5 final models + real-checkpoint loader check.
  - **Datasets to use (W5):** D = `20261002_paper_locD_r7_pair_{drone,front}` (exists); pooled =
    `20261002_paper_pair_{drone,front}_ACD_r7[_mpsim]` and `…_ACD_r7_tiltreg[_mpsim]` (W5 `build_w5.sh merge`, not yet
    built at 16:00); tiltreg Region A = `20261002_paper_regA_pair_{drone,front}_all_tiltreg` (exists); loc A/C tiltreg
    `20261002_paper_loc{A,C}_pair_{drone,front}_tiltreg` (not yet at 16:00). Never the old 4-run D set.
  - **Resume (repo root, after GPU_HOLD is removed; every job keeps the GPU guard):**
    `Q=results/20261002_paper_completion/w6_queue; E=results/20261002_paper_completion`
    1. `for L in A C D_r7; do setsid nohup $E/e1_table1/w6_scripts/run_e1P_loc.sh $L > $E/e1_table1/w6_scripts/run_e1P_loc$L.log 2>&1 & done`
       (the script writes `e1_table1/loc{L}_p15/`; for D_r7 it reads `datasets/20261002_paper_locD_r7_pair_*`).
    2. Pooled (P): `for V in drone front; do for M in Mz Momega; do $Q/job.sh $E/e1_table1/ACD_r7_p15/${V}_$M 20261002_paper_pair_${V}_ACD_r7 $M "W6 E1 (P) pooled A/C/D_r7"; done; $Q/job.sh $E/e1_table1/ACD_r7_p15/${V}_Mp_sim 20261002_paper_pair_${V}_ACD_r7_mpsim Mp_sim "W6 Mp_sim proxy (P)"; done`
    3. Strict (S): same loop with `$E/e1_strict/ACD_r7_lolo/...` and extra args `--folds-json $E/e1_strict/folds_lolo_ACD.json`.
    4. Tables: `scripts/paper_table1.py --root <dir> --metrics Mz Momega Mp_sim --location-field location --surfaces datasets/20261002_paper_pair_drone_ACD_r7/surface_labels.json --out <dir>/table1`;
       Mp_sim: `scripts/mpsim_prior_throttle_baseline.py --eval <dir>/drone_Mp_sim <dir>/front_Mp_sim --dataset datasets/20261002_paper_pair_drone_ACD_r7_mpsim/dataset/dataset.json --imports datasets/20261002_paper_loc{A,C,D_r7}_drone_p15w2/imports.json --surfaces datasets/20261002_paper_pair_drone_ACD_r7_mpsim/surface_labels.json --out $E/mp_sim/<P|S>`.
    5. Tiltreg: the same as 1–3 on the `_tiltreg` pairs (Mz, Momega) + Region A `20261002_paper_regA_pair_{drone,front}_all_tiltreg` → `e1_table1/regionA_p15_tiltreg/`; std vs tiltreg drone with `scripts/compare_evals_common.py --a <std drone eval> --b <tiltreg drone eval> --label-a std --label-b tiltreg`; E3: `scripts/blur_ablation.py run --dataset datasets/20261002_paper_regA_pair_drone_all_tiltreg/dataset/dataset.json --out $E/e3_blur/regionA_p15_tiltreg --metric Mz -- --models resnet18 --seeds 0 1 2 --epochs 100 --views-field views --device cuda` then `report`.
       Score against the pre-registered prediction above, unedited.
    6. Final models: `scripts/paper_final_train.py datasets/20261002_paper_pair_drone_ACD_r7[_tiltreg][_mpsim]/dataset/dataset.json --out models/20261002_paper_final/<model>_<metric> --metric <M> --model resnet18|dinov2 --seed 0 --epochs 100 --views-field views`
       (tiltreg only if step 5 shows it better); then check with `build_costmap.Predictor` on a few `val_predictions.json` images on cuda (expect |Δ| ≤ 1e-5).
- 15:49–16:02 UTC builds (`registration/build_w5.sh`, logs `registration/logs/`):
  - **regA_tilt done (exit 0):** `datasets/20261002_paper_regA_{seed0,heldout}_drone_p15w2_tiltreg` 949 / 552 samples
    (acceptance PASS, ≥ 61 per run, Spearman Mz–speed −0.19 / −0.30 — same counts as the level builds). Robot check
    with the tilt homography (`registration/robot_check/`): frame error median 0.34 / 0.35 m, p95 1.45 / 1.23 m, max
    1.86 / 1.54 m (level: p95 2.34 / 2.26, max 2.70 / 3.02); **husky-in-patch 0 / 0 samples and 0 / 0 of 4744 / 2739
    extra views (level: 40 / 24 samples + 6 / 4 views)** → `_clean` = 949 / 552. Paired with W2's unchanged
    `…_front_p15w2_raw`: `20261002_paper_regA_pair_{drone,front}_{seed0,heldout}_tiltreg` 949 / 552 (front-only 91 / 45),
    merged `20261002_paper_regA_pair_{drone,front}_all_tiltreg` 1501 (level `_all` 1437). The tilt pairs contain every
    level-pair patch id with identical labels (909 / 528 common, max |ΔMz| 0) plus the 40 / 24 patches the level
    build had to drop; best view = same source frame for 714 / 909 and 414 / 528 (selection uses the homography).
  - **locD_r7_level done (exit 0):** Location D with 7 runs (01 02 04 05 09 10 11), level projection:
    `datasets/20261002_paper_locD_r7_drone_p15w2` 500 (PASS, 69–75 per run, Spearman 0.02), robot check flags 18
    samples + 7 views (median 0.34 m, p95 2.65 m; 4 detector failures as in the 4-run set) → `_clean` 482;
    `…_front_p15w2_raw`; `20261002_paper_locD_r7_pair_{drone,front}` 482 (all with Mp_sim; 66–72 per run; coarse 87,
    boundary 192, smooth 120, fine 83); `…_front_dist1to10` 532 patches / `_byview` 8455 rows; strict record
    `…_locD_r7_drone_p15_strict_INVALID_window_too_short` (0 samples, as W2's D). Checks: `registration/
    control_clock_D_r7.json`, `bev_height_check_locD_r7.json`, `mpsim_profile_locD_r7.json` (Mp_sim vs prior throttle
    Spearman 0.996, as W2 found).
- **PAUSED at 16:04 UTC** (main session request). Outer build loop stopped (PIDs 21961/21964, SIGTERM) after
  `locD_r7_level` finished; no W5 process left running; no incomplete output folder (`loc_tilt` never started).
  - **Done:** code + tests (`hercules_import.py` tilt option, `drone_tilt_registration_check.py`,
    `test_tilt_projection.py` 29 pass; suites: scripts/tests 52 pass 2 skipped, ml 108 pass); validation
    (`registration/validation_table.md`, plots); KB entry; Region A tiltreg datasets; Location D r7 level datasets.
  - **Not done:** (1) `loc_tilt A`, `loc_tilt C`, `loc_tilt D_r7` (needs the D_r7 level front set — exists now);
    (2) `merge` (ACD_r7 level + _mpsim, ACD_r7_tiltreg + _mpsim); (3) tiltcheck on `20261002_paper_locD_r7_drone_p15w2`
    + re-run `aggregate_tiltcheck.py`; (4) dark-blob scan + contact sheets of every new set (W2's
    `datasets/sheet.py NAME OUTDIR [--views]`) and `scripts/dataset_stats.py` label profiles per run — NOT yet done
    for the Region A tiltreg or D r7 sets (robot check by bumper rule only); (5) graphify refresh (main session).
  - **Resume (from the repo root):**
    `cd results/20261002_paper_completion/registration && for s in "loc_tilt A" "loc_tilt C" "loc_tilt D_r7" merge; do ./build_w5.sh $s > "logs/build_${s// /_}.log" 2>&1; done`
    then `.venv-terrain/bin/python scripts/drone_tilt_registration_check.py 20261002_paper_locD_r7_drone_p15w2 --out results/20261002_paper_completion/registration`
    and `.venv-terrain/bin/python results/20261002_paper_completion/registration/aggregate_tiltcheck.py`; then for each
    new drone/pair set `python3 results/20261002_paper_completion/datasets/sheet.py NAME results/20261002_paper_completion/registration/contact [--views]`
    (view the sheets) and `scripts/dataset_stats.py`. Builds are CPU only (no simulator, no GPU).
- 16:10 UTC (main): session PAUSED by the user. GPU_HOLD removed (no GPU job running). W5 and W6 stopped at safe points; their PAUSED entries above hold the exact resume commands.
- 16:15 UTC (main): drone stuck on the invisible map wall `BlockingVolume_1` after the E4 survey; freed by teleport (knowledge base `simulator.md`); follower PID 43845; `drivecheck` PASS (Husky 3.15 m, drone 10.0 m).
- 19:21 UTC (main): RESUMED by the user. W5 remaining builds started in background (CPU; registration/logs/resume_1920.log). GPU_HOLD set for E4 simulator work (site E closer survey).

## Main session — resumed 19:20 UTC (E4 site, W5 builds, final models)
- 19:20: simulator found hung in its exit (window closed 17:55 UTC; RPC ports closed; log ends "Tearing down SDL") →
  `rae sim stop`, `scripts/run_australia_simulation.sh all` → PASS (drone 10.0 m, Husky at rest). Track D objects gone
  (not needed: D data complete).
- 19:21–19:27: W5 resume (`registration/logs/resume_1920.log`): loc_tilt A / C / D_r7 + merge all completed. Tilt
  builds A 514 / C 429 / D_r7 500 samples, H4 oracle PASS each, robot check removes 0 (level builds needed exclusions).
  Merged: `20261002_paper_pair_{drone,front}_ACD_r7` 1380 (A 493, C 405, D 482), `_mpsim` 1379, `_ACD_r7_tiltreg` 1443
  (A 514, C 429, D 500), `_tiltreg_mpsim` 1442.
- **E4 site E — P5 (N −150, E −300) rejected:** a 60 m survey stopped 71 m short: the drone hit `BlockingVolume_1` at
  (−121, −238, z −49) — P5 lies beyond the map's invisible wall (reached at 120 m only by flying over it). A second
  candidate S (−325, 40) also stopped 34 m short (same wall, south of the purple line). Sites outside the wall would need
  teleports for every drone leg → not used.
- **Site E = W (N −280, E 25)**, 60 m survey `experiments/20261002_e4site_survey/W/` (reached, miss 0.46 m): open flat
  bare ground west of Track D, never driven. Survey depth (AirSim default DepthPlanar: 256×144, 90° HFOV, square
  pixels — first mapped with the scene camera's 60° by mistake, corrected; knowledge base `simulator.md`) gives ground
  heights −0.1…+0.2 m everywhere in the box; trees north of N −266 (one at ≈ (−263, 42), ≈ 3 m from the NE corner);
  the "purple line" (also seen at D) is a RAISED object 2.5–5.8 m above the ground (pipe/wire) running N −290 (E −10)
  → −294 (E −1) → −300 (E 26), ≥ 5 m south of the box → no-go line, as at D.
- **Field E:** `make_field_spec.py --box -286 -269 0 44 --rock 3 --gravel 3 --radius 3.2 --gap 2.5 --seed 4`
  (`e4_fig5/field_E_spec.json`). **Declared deviation from the pre-registered ≈40×30 m box:** 17 × 44 m (canopy north,
  raised line south, ≥ 3 m clearance kept); first try E 2…40 could not fit 6 blobs → widened east to E 44 (ground clear
  to E 47), blob size/gap/seed unchanged. Blobs: gravel B1 (−277.7, 6.6), B2 (−282.6, 23.9), B3 (−279.7, 40.4); rock B4
  (−273.1, 27.1, under deep tree shadow), B5 (−272.6, 13.9), B6 (−282.7, 14.7).
- **Start/goal fixed from the layout only, before any prediction:** start (N −273, E −3) → goal (N −273, E 47), 50 m
  straight crossing rock B5 and B4 (the N −277.5 line would cross gravel only). Deviation: 50 m vs ≈35–40 m planned.
- Build `e4_fig5/field_E/` (`field_E_build.txt`): 2067 objects (564 per gravel, 125 per rock blob), collision ground
  survey NaN 0, parked IMU 54.4/s (OK ≥ 33; lower than D's 105/s — W5 CPU builds + RViz were running).
- Frames `e4_fig5/take_frames.sh` → `field_E/frames/` 8 frames (N −273/−282 × E 6/17/28/39), 20.7–20.9 m, 18.7–18.8
  mm/px, tilt 0.10°, all settled; all 6 blobs visible. Follower restarted (PID 196357).
- 19:45: GPU_HOLD removed (simulator idle, no capture). Final ResNet18 models Mz / Momega (ACD_r7) and Mp_sim
  (ACD_r7_mpsim), level registration, seed 0, 100 epochs → `models/20261002_paper_final/` (`train_final.sh`, `.log`).
- 19:45–19:50: final models (`models/20261002_paper_final/train_final.log`; 90/10 split by patch, best epoch):
  Mz val RMSE 0.351 vs constant 0.687 (best epoch 77); Momega 0.0797 vs 0.151 (60); Mp_sim 0.115 vs 0.353 (100 — still
  improving). Mp_sim's skill is NOT evidence of terrain sensing (the proxy follows the controller; scored against the
  prior-throttle baseline in the W6 queue). ~1.5 min per model.
- Code (opt-in / field-only, strip behaviour unchanged): `build_costmap.surface_map` — blob polygons by point-in-polygon,
  bare ground inside a field (no smooth strip) = 'smooth' (test `scripts/tests/test_build_costmap_surface_map.py`, 2
  pass); `plan_drive_paths.py --normalise-cost` (plan on the model's [0, 1] scale from patches.json train min/max) and a
  'shortest' path (distance-only Dijkstra with the same blocked cells = the pre-registered E4 baseline).
- 20:01: Mz map of field E (`e4_fig5/costmap/Mz/resnet18/`): order smooth 0.26 < gravel 0.76 < rock 0.98 (correct on an
  unseen field); RMSE vs the TRAINING sites' surface medians 0.38 (constant 0.65); compressed (rock under-, smooth
  over-predicted). **False positive:** the deep tree shadow N −262…−275, E 18–33 is predicted rough (≈ 1.2–1.4); it
  overlaps rock B4. The raised line (SW corner) is also predicted rough (it is blocked as no-go anyway).
- 20:05 UTC (main): W6 resume queue lanes 1 (E1 P pooled ACD_r7) and 2 (E1 S LOLO) started (`w6_queue/resume_queue.sh`, logs `w6_queue/resume_lane*.log`); jobs pause on GPU_HOLD.
- 20:24 UTC (main): Momega map order correct, RMSE vs training medians 0.102 (const 0.140); Mp_sim map RMSE 0.376 vs const 0.129 — worse than constant: training-site Mp_sim medians are smooth 0.84 > gravel 0.77 > rock 0.75 (faster driving on smooth), the map predicts rock highest. Plans (`run_plan.sh`, `plan_*/`): baseline 'shortest' = straight 50.0 m (12.5 m rock); Mz 53.5 m all bare; Momega 53.5 m (0.35 m gravel); Mp_sim 55.2 m (2.8 m gravel); 0 obstacle cells crossed. GPU_HOLD set for the drive test.
- 20:25 UTC (main): pre-drive live check: drivecheck PASS (Husky 3.19 m, drone 10.0 m); training yielding (GPU_HOLD); parked IMU 52.6–53.8/s (gate ≥ 33; already 54.4 at build — scene-related, not GPU: RViz stopped, no change). Drive test `run_drive_test.sh` started (log `run_drive_test.log`).
- 20:26–20:49 UTC (main): **E4 drive test 12/12 PASS, 0 retries** (`e4_fig5/run_drive_test.log`). Analysis
  `e4_fig5/drive_test_analysis/` + `E4_REPORT.md` (`e4_report.py`), figure `e4_fig5/fig5_field_E.png`, write-up
  `e4_fig5/RESULTS.md`. Mz path Mz×m ratio ≤ 0.003 → PASS; Momega path 0.07–0.08 → PASS. **Mp_sim prediction ("no
  saving") FAILED:** Mp_sim path 0.70–0.79 of baseline commanded energy — but Mz/Momega paths also save 0.77–0.87, so
  the saving is from avoiding rock; baseline bare-ground windows next to rock cost 2.10 vs 1.41–1.73 (controller
  recovery after rock, not proven). Recorded as a failed prediction, not as Mp_sim map skill.
- 20:50 UTC (main): post-drive live check PASS (drone 10.0 m, Husky at rest), follower PID 253122. GPU_HOLD removed; lanes 3 (Region A + pooled tiltreg) and 4 (per-location A/C/D_r7, then tiltreg LOLO) started.
- 21:17 UTC (main): first W6 result — E1 (S) LOLO drone Mz (`e1_strict/ACD_r7_lolo/drone_Mz/`): every model × seed beats the constant at every held-out location: test A const 0.683 / ResNet18 0.46–0.50 / DINOv2 0.43–0.46 / DINOv3 0.43–0.44; test C 0.706 / 0.58–0.65 / 0.58–0.59 / 0.57; test D 0.743 / 0.48–0.51 / 0.46–0.47 / 0.46–0.47. Bootstrap in `BOOTSTRAP.md`; table after the front-view job.
- 23:55 UTC (main): **H_mis prediction (1) HOLDS** (pre-registered 15:42, scored unedited): Region A drone, same 1437 samples, paired cluster bootstrap (`e1_table1/regionA_p15_tiltreg/compare_std_vs_tiltreg_drone_{Mz,Momega}`): Mz ResNet18 0.359 → 0.310, Δ −0.048 [−0.076, −0.022]; DINOv2 Δ −0.026 [−0.048, −0.004]; DINOv3 Δ −0.021 [−0.042, −0.001]. Momega ResNet18 Δ −0.008 [−0.013, −0.003]; DINOv2/v3 no reliable difference. (2) awaits the tiltreg front eval (running); (3) awaits a tiltreg blur run. Queue state 23:52: 11 jobs done, 0 errors (`w6_queue/resume_lane*.log`).
- 01:55 UTC 2026-10-03 (main): lane 2 complete. **E1 (S) strict LOLO, pooled A/C/D_r7** (`e1_strict/ACD_r7_lolo/table1/TABLE1.md`):
  Mz and Momega — both views beat the constant at every held-out location; UAV vs UGV whole: ResNet18 Mz −5.5 %
  [−18, +6], DINOv2 −0.4 %, DINOv3 −0.9 % (no reliable difference); Momega ResNet18 +2.1 %, DINOv2 +9.7 % [+0.3, +18.7]
  (UAV better), DINOv3 +6.5 %. Per location, D: ResNet18 Mz UGV better −29 %. So under strict transfer the Region A
  "front camera 31 % better" disappears. **Mp_sim does not transfer:** every model, both views, worse than the constant
  under LOLO (✗).
- **Mp_sim vs prior-throttle baseline (S)** (`mp_sim/S/`, `mp_sim_S.log`): OLS on the prior 5 s throttle RMSE 0.115
  (constant 0.404); image models 0.44–0.45; model − prior +0.33 [+0.29, +0.39] for all three models, every location and
  surface → **no image skill for Mp_sim; it is a controller signal** (as pre-stated: skill only if model − prior CI < 0).
- **H_mis prediction (2), Mz** (`e1_table1/regionA_p15_tiltreg/table1_Mz/TABLE1.md` vs W3's `regionA_p15/table1`):
  100·(UGV−UAV)/UGV ResNet18 −31.0 % [−41.9, −20.9] → −16.7 % [−25.7, −8.3]; DINOv2 −8.6 → −2.6 % (no reliable
  difference); DINOv3 −8.2 → −2.6 %. Moves toward the paper as predicted → HOLDS (direction), but does not reverse
  (front still better for ResNet18). Caveat: tiltreg pair 1501 samples vs 1437 (the 64 patches the level build dropped).
- 03:15 UTC 2026-10-03 (main): simulator window closed 03:11 UTC (clean exit this time: 'Exiting', daemon exited without errors); drone follower stopped at the user's request to free memory. Nothing in the remaining queue needs the simulator. To drive field E again: `rae sim australia`, then rebuild with `build_test_track.py --spec e4_fig5/field_E_spec.json --seed 4` (seeded, identical).
- 03:57 UTC (main): H_mis prediction (2), Momega (`e1_table1/regionA_p15_tiltreg/table1/TABLE1.md`): ResNet18 −25.3 % [−38.5, −12.5] → −21.7 % [−34.9, −9.6]; DINOv2 −7.8 → −3.2 %; DINOv3 −6.6 → −1.0 % — same direction as Mz but small (intervals overlap heavily). Queue 03:55: lane 1 5/6 (front_Mp_sim left), lane 3 pooled tiltreg drone Mz done, lane 4 D_r7 drone+front Mz done, blur 5/11 levels.
- 04:10 UTC (main): lane 1 complete. **E1 (P) pooled A/C/D_r7** (`e1_table1/ACD_r7_p15/table1/TABLE1.md`), 100·(UGV−UAV)/UGV:
  Mz ResNet18 −25.6 % [−38.7, −14.6] (UGV better), DINOv2 −1.6 %, DINOv3 −3.6 % (no reliable difference); Momega
  ResNet18 −26.8 % [−41.4, −14.8] (UGV better), DINOv2 +1.2 %, DINOv3 −0.6 %. Per location the ResNet18 front advantage
  is largest at D (−51 %). **Contrast with (S):** ResNet18 Mz −5.5 % [−18, +6] → the front camera's advantage appears
  when test patches come from trained-on sites (P), and largely vanishes under transfer to an unseen location (S).
- **Mp_sim (P)** (`mp_sim/P/`, `mp_sim_P.log`): image models beat the constant within sites (ResNet18 0.124 vs 0.336),
  but the prior-throttle baseline 0.109 still matches/beats every model (model − prior ResNet18 drone +0.015 [−0.002,
  +0.033], DINOv2 +0.095, DINOv3 +0.086; front similar) → no image skill beyond the controller, as under (S).
- 06:10 UTC (main): lanes 3 and 4 complete (05:37 / 05:40, 0 errors). Tables: `e1_table1/ACD_r7_tiltreg_p15/table1`,
  `e1_strict/ACD_r7_tiltreg_lolo/table1`, `e1_table1/loc{A,C,D_r7}_p15/table1`; std vs tiltreg drone comparisons in
  `*/compare_std_vs_tiltreg_drone_{Mz,Momega}`.
  - **H_mis (1) holds on the pooled sets:** P ResNet18 Mz 0.383 → 0.359, Δ −0.024 [−0.044, −0.003]; Momega Δ −0.007
    [−0.011, −0.002]. S (strict): Mz all three models better (ResNet18 −0.026 [−0.048, −0.001], DINOv2 −0.032
    [−0.055, −0.007], DINOv3 −0.036 [−0.063, −0.009]); Momega ResNet18 −0.005 [−0.008, −0.001], DINO no reliable diff.
  - **H_mis (2) holds:** pooled P ResNet18 UGV advantage Mz −25.6 → −17.8 %, Momega −26.8 → −17.5 %. Strict S with
    tiltreg: Mz no reliable difference for all models (ResNet18 −0.3 %); **Momega DINOv2 +13.6 % [+4.8, +21.1] and
    DINOv3 +11.8 % [+3.7, +19.3] — UAV better, the paper's Table I direction.**
  - Per location (P, level registration): ResNet18 UGV better at A (Mz −27 %) and D (−62 %), C no reliable difference;
    DINOv2/v3 no reliable difference except DINOv2 at A UAV better (Mz +10.7 %, Momega +11.2 %).
- 06:22 UTC (main): E3 blur with tiltreg done (`e3_blur/regionA_p15_tiltreg/BLUR_REPORT.md`): blur still helps ResNet18 — RMSE − RMSE(0) −0.014 [−0.022, −0.007] at d 3, −0.030 [−0.037, −0.022] at d 6, −0.015 at d 10 (uncorrected: −0.032 / −0.031 / −0.016). **H_mis prediction (3) FAILS**: the blur benefit is not explained by misregistration. All queued work finished; GPU idle. Final report `FINAL_REPORT.md`.
- 21:46 UTC 2026-10-03 (main): FINAL_REPORT.md corrected — 4 overstatements found by the paper outliner, each verified against its table: (1) strict S uncorrected Mω DINOv2 already UAV better +9.7 % [+0.3, +18.7], not a tie for every model; (2) Fig. 3 DINO front is not reliably better than the drone at 1–5 m (only reliably worse from 5–6 m); (3) tilt correction is not reliable for DINO under P (DINOv2 Mz Δ −0.018 [−0.041, +0.007]) nor most DINO Mω rows; (4) under S the FRONT view fails to beat the constant at Location C (ResNet18 Mz/Mω, DINOv2 Mω) — transfer holds for the drone view only.
- 21:52 UTC: Shadow-analyst done (`e4_fig5/shadow_analysis/`); headline numbers spot-checked against shadow_results.json (Mz T100 S0.5/0.05 diff 0.378 ✓). KB entry `evaluation.md`, addendum in `e4_fig5/RESULTS.md`.
