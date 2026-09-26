# STATUS — workstream E (evaluator), positive-control evaluation

Plan: `docs/plans/POSITIVE_CONTROL_PROGRAM_2026-09-26.md` (H4, H5, H6). Git HEAD at start: `66d4708`.
Simulation positive control only (spawned props on RA01), never real terrain.

## Coordination rules in force
- No GPU training (E3 models, E4) while the held-out track (`*_tth_run*`) is being captured: GPU load lowers
  the simulator frame rate and so changes the IMU update rate/labels. Wait for
  `results/20260926_test_track_heldout/STATUS.md` to say captures are finished.
- Compare genuine IMU update rates (check.json `imu_updates_per_s`) held-out vs seed-0 in RESULTS.md.
- Never commit. Never point two evaluations at one folder.

## Steps
- [x] E1 dataset `datasets/20260926_positive_control/` + surface labels + contact sheet
- [x] E2 (H4) oracle vs constant, LORO, cluster bootstrap by run (CPU)
- [x] E3 (H5) models LORO + stricter split (3 seeds everywhere)
- [x] E4 (H6) transfer seed-0 -> held-out (7 usable held-out runs)
- [x] RESULTS.md, knowledge-base entries

## Log
- (start) Read plan, pipeline, KB. 14 seed-0 captures, all with `airsim_settings.json` identical to
  `simulation/hercules/uav_husky/config/pilot_leader_follower.json`; hover_agl_m = 20 in all.
  Held-out STATUS.md does not exist yet (no `*_tth_*` captures yet).
- (E1) Dataset A `datasets/20260926_positive_control/` (template gates): 155 samples; acceptance FALSE
  (at_least_10_per_run: northbound runs 2-7 samples). Only 6 coarse_rock samples: per-step (5 Hz pose)
  yaw-rate > 0.2 rad/s and speed-variation > 20 % gates reject rock-induced wobble (mean yaw rate ~0, no
  turning). Northbound fine_gravel also lost to image association (route starts 1.5 m before strip S1;
  a patch needs an earlier frame with the robot >= 5 m away) -- ROUTE DESIGN ISSUE, applies to held-out too.
- (E1) Dataset B `datasets/20260926_positive_control_wingates/`: gates yaw 1.0 rad/s, speed var 0.35,
  chosen label-blind (every accepted window still travels 5 m +-16 %, net heading <= 8.6 deg; 0.5 would
  allow 1.26x / 14 deg). 249 samples, 32 coarse; tt_run03 has 9 -> acceptance still formally FALSE.
  Spearman(Mz, speed) = -0.21 (B), -0.07 (A). Surface class explains 66 % (A) / 70 % (B) of Mz variance.
  Results subfolders: `A_default_gates/`, `B_window_gates/` (A's pipeline_log.md/logs moved there).
  Added (uncommitted): `--gate-override` in scripts/build_route_dataset.py, `--results-name` and
  `--gate-override` pass-through in scripts/positive_control_pipeline.py.
- (E1) REGISTRATION: Husky bumper as fiducial on stored frames (`scripts/pc_registration_check.py`):
  frame error median 0.37 m, p90 1.81 m, p95 2.42 m, max 2.80 m (patch-source frames of B); error follows
  drone tilt (glide control pitches ~6 deg at run start; nadir homography assumes level flight).
  12 samples of B (7 of A) have the Husky visibly inside the patch edge (confirmed by eye) -- ALL on rough
  strips (a shortcut feature). Removed label-blind -> `datasets/..._clean` (`scripts/pc_exclude_samples.py`).
  2 samples (tt_run13 t=28.84 frame) undetected: Husky under a collision-free spinifex bush, not an error.
- ANALYSIS PLAN fixed before any modelling (2026-09-26):
  PRIMARY dataset = `datasets/20260926_positive_control_wingates_clean` (237 samples, 14 runs).
  SECONDARY = `datasets/20260926_positive_control_clean` (template gates, 148 samples).
  Registration sensitivity = same predictions restricted to samples whose source frame error <= 1 m
  (no retraining). Oracle (E2) on A, A_clean, B, B_clean. Models (E3) LORO on primary + secondary;
  strict split on primary. E4 transfer on primary gates.
- (E2 DONE) H4 oracle LORO, 5000 cluster-by-run resamples: PASS on all 4 variants. Primary B_clean:
  oracle RMSE 0.328 vs constant 0.581, d = -0.253 [-0.324, -0.191]; 14/14 folds better. A_clean
  -0.168 [-0.242, -0.121]. Outputs `<variant>/oracle/`.
- (E3 prep) New scripts (uncommitted): `scripts/split_cv.py` (explicit train/val/test run sets, reuses
  loro_cv helpers), `scripts/pc_eval_report.py` (oracle on same folds, per-fold rho, per-surface,
  registration subset), `bootstrap_eval.py --dataset` (cluster by true run). Smoke-tested on CPU in the
  scratchpad (1 epoch; not results). Split definitions in `splits/` (fixed before training).
- WAITING: no GPU work until `results/20260926_test_track_heldout/STATUS.md` says captures finished
  (at 2026-09-26 ~12:30 UTC: only layout.json, no STATUS.md, no tth_run captures). Background monitor
  polls every 90 s.
- (RESUME 15:25 UTC, new E session after the predecessor hit the usage limit) Main session: held-out captures
  FINISHED (8 valid tth runs + 1 INVALID excluded; results/20260926_test_track_heldout/captures.md); GPU free,
  simulator idle (UE process still resident, 4.6 GB VRAM, not capturing). E1/E2 outputs checked present and
  consistent with this log; not redone. Next: E3 on GPU. DINOv3 HF snapshot (offline):
  models--facebook--dinov3-vits16-pretrain-lvd1689m/snapshots/114c1379950215c8b35dfcd4e90a5c251dde0d32.
- (E3 LAUNCHED 15:27 UTC, GPU, 3 seeds, 40 epochs, same settings as 20260924_round2_eval_by_run, HF_HUB_OFFLINE=1)
  `B_window_gates_clean/loro_models/` (primary LORO), `A_default_gates_clean/loro_models/` (secondary LORO),
  `B_window_gates_clean/split_lane_block/` (strict spatial), `B_window_gates_clean/split_direction/`;
  stdout logs `<same name>.log` next to each folder. Launcher: scratchpad run_e3.sh (commands recorded in
  each protocol.json).
- (E4 dataset) Held-out built with the SAME builder config as primary B (verified: build_config identical apart
  from runs; gate overrides yaw 1.0 / speed var 0.35): `datasets/20260926_positive_control_heldout_wingates/`
  142 samples, 7 runs. **tth_run01 PREFLIGHT BLOCKED**: one 56 ms gap in genuine IMU updates at t=16.9 s
  (> 50 ms bridge limit of derive_imu_from_updates) -> resampled IMU jitter 4.87 -> whole run rejected. Rule is
  the same for seed 0 (no seed-0 run had a gap > 38 ms); kept excluded, not worked around.
  Registration check (same script): 142/142 detected, frame err median 0.37 m, p95 2.38 m, max 4.55 m
  (tth_run04 first frame, drone level, pose 0.24 s from frame, image rotated ~30 deg: drone still yawing).
  7 husky_in_patch (5 smooth, 2 coarse; seed 0: all 12 rough) -> removed by the same rule, 7/7 confirmed by eye
  (`figures/heldout_husky_in_patch_flagged.jpg`) -> `datasets/..._heldout_wingates_clean` (135 samples;
  smooth 22, fine 40, coarse 21, boundary 52). Within-held-out LORO oracle (clean): d(RMSE) -0.196
  [-0.260, -0.130] -> `H_heldout_window_gates_clean/oracle/`.
- (E4 LAUNCHED 15:30 UTC) transfer split fixed first (`splits/transfer_folds.json`, README), dataset
  `datasets/20260926_positive_control_transfer_wingates_clean` (372 = 237 + 135), output
  `T_transfer_seed0_to_heldout/`.
- Added (uncommitted) POSITION baseline to scripts/pc_eval_report.py: training mean Mz within 1 m northing,
  no image / no surface label (what a position-memorising model scores; on the permuted track it predicts the
  old surface).
- IMU genuine update rates (check.json imu_updates_per_s): seed 0 north 64.9-66.2, south 59.8-60.5;
  held-out north 62.7-63.5 (run01 60.9), south 60.6-61.3.
- (E3 strict splits DONE 15:31 UTC; bootstrap + pc_eval_report run) lane-block (187 test samples, 2 folds, 3 seeds):
  RMSE-const ResNet18 -0.309 [-0.372,-0.256], DINOv2 -0.282 [-0.347,-0.228], DINOv3 -0.134 [-0.168,-0.099],
  colour ridge -0.058 [-0.083,-0.033], oracle -0.237 [-0.306,-0.182], POSITION -0.304 [-0.374,-0.230].
  Direction split: ResNet18 -0.308, DINOv2 -0.302, DINOv3 -0.184, ridge -0.058, oracle -0.232, position -0.229
  (all CIs exclude 0). => lateral patch overlap is not what the models use, BUT within one track position
  alone does as well, so lane-block cannot separate "reads roughness" from "memorises where"; only H6 can.
- DINOv3 under-training found: fixed protocol (lr 5e-5, 40 ep) leaves the DINOv3 head still improving
  (epoch-40 train MSE 0.044 vs DINOv2 0.0086); DINOv3 pooled features have ~6x smaller per-dim sd (0.136 vs
  0.835). Diagnostic `scripts/pc_linear_probe.py` (new, uncommitted: frozen features, standardised, ridge alpha
  chosen on the val run): LORO primary probes ResNet18 -0.327, DINOv2 -0.320, DINOv3 -0.320 (equal);
  lane-block -0.267/-0.274/-0.219; transfer -0.171/-0.198/-0.194 (all CIs exclude 0). Outputs
  `B_window_gates_clean/linear_probe_loro/`, `.../linear_probe_lane_block/`, `T_transfer_linear_probe/`.
- (E4 DONE 15:34 UTC) transfer seed0 -> held-out (135 test samples, 7 runs, 3 seeds): RMSE-const ResNet18 -0.161
  [-0.239,-0.059], DINOv2 -0.187 [-0.269,-0.079], DINOv3 -0.199 [-0.278,-0.102], oracle -0.206 [-0.331,-0.087],
  colour ridge +0.057 [-0.071,+0.182] (fails), POSITION +0.431 [+0.295,+0.578] (fails, as designed). Held-out
  smooth predicted 0.08-0.21 (true 0.005; position predicts 1.65), coarse 1.08-1.39 (true 1.42; position 0.67).
  Fixed 2 NaN crashes on single-fold splits: bootstrap_eval.py ci() on an all-NaN constant rho (now [nan,nan]),
  pc_eval_report.py NaN -> null in report.json.
- (E3 LORO DONE 16:09 UTC; bootstrap + reports) primary LORO: RMSE-const ResNet18 -0.355 [-0.429,-0.290], DINOv2
  -0.339 [-0.408,-0.274], DINOv3 -0.314 [-0.379,-0.251], ridge -0.123 [-0.166,-0.080], oracle -0.253, position
  -0.380. Secondary A_clean: -0.224 / -0.203 / -0.133 / -0.089; oracle -0.168. Added paired model differences
  (cluster bootstrap) to pc_eval_report.py; reports re-run for all 5 eval dirs. Figures: forest_all_splits.png,
  scatter_loro_primary.png, scatter_transfer_seed0_to_heldout.png, labels_seed0_vs_heldout.png,
  registration_heldout.png (all < 500 KB). Patch overlap per split: splits/patch_overlap.json
  (scripts/pc_patch_overlap.py, new).
- (EXTRA, 16:15 UTC) within-held-out LORO for the image models (same 135 test samples as the transfer, so
  transfer vs within-track is compared on identical samples): `H_heldout_window_gates_clean/loro_models/`.
- (EXTRA DONE 16:21 UTC) within-held-out LORO: RMSE-const ResNet18 -0.210, DINOv2 -0.177, DINOv3 -0.121, ridge
  -0.180, oracle -0.176, position -0.205. Transfer minus within on the same 135 samples (`scripts/pc_compare_evals.py`,
  new): ResNet18 +0.051 [+0.014,+0.095], DINOv2 -0.009 [-0.054,+0.030], DINOv3 -0.076 [-0.113,-0.030], colour ridge
  +0.239 [+0.187,+0.300].
- RESULTS.md written; KB entries added (evaluation.md: position shortcut / permuted track, DINOv3 feature scale,
  bootstrap NaN; data_pipeline.md: 56 ms IMU gap preflight block). Verified by recomputation: model-vs-oracle gain
  within track is entirely from boundary patches (SSE); tth_run04 first frame drone yaw 55 deg vs Husky 180 deg.
- (DONE 16:35 UTC) RESULTS.md final. scripts/README.md indexes the new scripts. `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
  pytest -q scripts/tests`: 28 passed. Graphify --check: STALE (new/changed scripts incl. other workstreams'); not
  rebuilt here -- main rebuilds with its commit. Nothing committed. Datasets written this session:
  datasets/20260926_positive_control_heldout_wingates{,_clean}, datasets/20260926_positive_control_transfer_wingates_clean.
