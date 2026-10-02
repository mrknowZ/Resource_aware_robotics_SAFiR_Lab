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
