# Evaluation (what the numbers mean)

### Pooled ρ under leave-one-run-out is biased
- A constant predictor scores ρ ≈ −0.1 to −0.5 by construction (it predicts the mean of the *other* runs). Headline on RMSE/MAE vs constant with a **cluster bootstrap by run** — `scripts/bootstrap_eval.py EVAL_DIR`.

### Area holdout
- `scripts/make_area_holdout_dataset.py SRC OUT --map areas.json`, then `scripts/loro_cv.py` on the result.

### Finding: Cesium labels cannot be predicted from appearance (2026-09-24)
- Round 1 (57 samples) and round 2 (120 samples, 5 surfaces): no model beats a constant; DINOv2/v3 significantly worse on MAE.
- **A surface-type oracle also fails** (RMSE − constant +0.0015, CI [−0.017, +0.040]); **85% of label variance is within runs.** Vibration comes from mesh irregularities, not visible surface type.
- **Consequence:** more Cesium runs will not change the answer. Needed: real data, or terrain whose physical roughness is tied to its appearance.
- Results: `results/20260924_cesium10_eval/`, `results/20260924_round2_eval_by_run/`, `results/20260924_round2_eval_by_area/`.

### Why frozen DINO does worse than the constant
- With ~100 samples and a 384-dim feature, the regression head fits noise; when the label is not predictable, that shows up as error above the constant. Not evidence that DINO features are bad in general.

### Never run two evaluations into one output folder
- Two jobs sharing a tree deleted folds mid-write and produced a plausible wrong ρ.

### `scripts/loro_cv.py` needs >= 3 runs; a leave-one-run-out oracle only needs >= 2
- `loro_cv.py` hard-refuses under 3 runs (`SystemExit`) because every fold also holds out a validation run for the trained models. A deterministic surface-type oracle (H4: predict by the training-fold mean Mz of the held-out sample's surface) has no validation fold and only needs a disjoint train/test split by run, so it can run leave-one-run-out with as few as 2 runs. `scripts/positive_control_pipeline.py`'s `oracle` step implements this separately (not via `loro_cv.py`) and refuses cleanly (writes `REFUSED.txt`, does not raise) below 2 runs.
- Independent cross-check: re-running this oracle on `results/20260924_round2_dataset/` (terrain field as surface) reproduced the existing ad-hoc round-2 number above almost exactly: d(RMSE) = +0.00146, CI [−0.0174, +0.0396] vs the documented +0.0015, CI [−0.017, +0.040].
- Where: `scripts/positive_control_pipeline.py::step_oracle`; dry run `results/20260926_pipeline_dryrun/RESULTS.md`.

### DINOv3 regressor loads its backbone over the network (untested offline)
- `ml/dinov2/features.py` uses a locally pinned, cached checkpoint (`~/.cache/aerial_demo/dinov2_vits14_pretrain.pth`, present on this machine). `ml/dinov3/features.py` instead names a HuggingFace model id (`facebook/dinov3-vits16-pretrain-lvd1689m`, loaded via `transformers.from_pretrained`) with no local pin recorded in that module. Not exercised in the 2026-09-26 pipeline dry run (skipped deliberately — see `results/20260926_pipeline_dryrun/RESULTS.md`); confirm it resolves (cached weights or network + any gating/auth) before relying on `scripts/loro_cv.py --models dinov3` for a real evaluation.

### Within-track splits cannot detect a position shortcut; a permuted track can (2026-09-26, workstream E)
- **Symptom:** on the seed-0 test track every image model beat the constant under leave-one-run-out AND under a strict lane-block split (test lanes ≥ 2.2 m from training lanes; median max ground overlap of a test patch with a training patch 0.39 vs 0.87 under LORO) — yet a **position baseline** that sees no image (training mean Mz within 1 m northing) did just as well (lane-block RMSE − constant −0.304 [−0.374, −0.230] vs ResNet18 −0.309 [−0.372, −0.256]).
- **Cause:** on one track, surface = position = soil colour; any split that keeps the track fixed leaves "where am I" fully predictive. With 5 m patches and lanes 1 m apart over ~9 m, no lateral split can remove overlap entirely (lane-block p90 overlap still 0.50).
- **Fix / control:** H6 — a second realisation with the strip order permuted (`results/20260926_test_track_heldout/layout.json`). There the position baseline fails by design (+0.431 [+0.295, +0.578]) while the image models still beat the constant (ResNet18 −0.161 [−0.239, −0.059], DINOv2 −0.187, DINOv3 −0.199; oracle −0.206). Colour ridge FAILS to transfer (+0.057 [−0.071, +0.182]; predicts negative Mz for the new smooth strip) — it had used soil colour. On the same 135 held-out samples, LORO *within* the held-out track makes the colour ridge (−0.180) and the position baseline (−0.205) look as good as the oracle (−0.176); across tracks both collapse (ridge +0.239 [+0.187, +0.300] RMSE worse than within), the image models do not (DINOv2 −0.009 [−0.054, +0.030]).
- **Where:** `scripts/pc_eval_report.py` (oracle + position baselines on the same folds), `scripts/pc_patch_overlap.py`, `results/20260926_positive_control_eval/`.
- **Lesson:** report a position (and colour) baseline next to every within-site result; claim "reads roughness" only from a permuted or new site.

### DINOv3 under-trained by the fixed head protocol (feature scale) (2026-09-26)
- **Symptom:** with the 2026-09-24 protocol (MLP head, Adam lr 5e-5, 40 epochs, batch 16) DINOv3 is far behind DINOv2 on the seed-0 track (lane-block RMSE 0.435 vs 0.287; predicts 0.47 on smooth where Mz ≈ 0.015), and its head is still improving at epoch 40 (train MSE 0.044 vs DINOv2 0.0086).
- **Cause:** the HF DINOv3 ViT-S/16 pooled patch tokens have ~6× smaller spread than DINOv2's (mean per-dim sd 0.136 vs 0.835; mean L2 norm 7.1 vs 37.4); with an unstandardised input and the same small learning rate the head moves ~6× slower.
- **How found:** training histories (`*_tr/training.json`), then a linear-probe diagnostic `scripts/pc_linear_probe.py` (frozen features standardised on the training runs, closed-form ridge, penalty chosen on the validation run): LORO RMSE − constant ResNet18 −0.327, DINOv2 −0.320, DINOv3 −0.320 — the backbones are indistinguishable once the optimiser is taken out.
- **Fix:** none in the protocol (kept fixed for comparability). Before any DINOv2-vs-DINOv3 claim, standardise features (or tune lr/epochs per backbone on validation runs only). The 2026-09-24 null conclusion does not depend on this (there even the surface-type oracle could not beat the constant), but DINOv3's "significantly worse than the constant on MAE" there may partly be this under-training (an unconverged sigmoid head sits near mid-range) — not verified.

### `bootstrap_eval.py` crashed on a single-fold split (2026-09-26)
- **Symptom:** `IndexError` in `np.percentile` when bootstrapping `scripts/split_cv.py` output with one fold (transfer test); `pc_eval_report.py` then failed on `NaN` in JSON.
- **Cause:** with one fold the constant predictor is a single value, so its Spearman ρ is NaN in every resample; `ci()` got an empty array. Within-surface ρ of the oracle is NaN for the same reason.
- **Fix:** `ci()` returns `[nan, nan]` for an empty array; `pc_eval_report.py` writes NaN as `null`. Note: the BOOTSTRAP.md footnote "constant ρ nonzero by construction under leave-one-run-out" does not apply to single-fold splits (the constant has no ρ there).

### Oracle and report were hard-wired to Mz; Mω evaluation needs `--metric` everywhere (2026-09-29)
- **What happened:** preparing the first Mω (angular-velocity) evaluation, the surface-type oracle in
  `scripts/positive_control_pipeline.py` and the oracle/position baselines in `scripts/pc_eval_report.py` read `Mz`
  by name, while `loro_cv.py`, `split_cv.py`, `colour_ridge_baseline.py` and the pipeline's model step already
  accepted `--metric Momega`.
- **Why:** `surface_labels.json` stores only `Mz`; the report script took labels from `s['Mz']`.
- **How found:** reading the code before running Mω. The report's target check (`target mismatch`) would have stopped
  it, but the pipeline's oracle step would have silently produced an Mz oracle beside Mω models.
- **Fix:** `pc_eval_report.py --metric {Mz,Momega}` (oracle, position and tables use that label); the pipeline's oracle
  step now refuses any metric other than Mz (test `test_oracle_step_refuses_non_mz_metric`). For Mω, run
  `loro_cv.py`/`split_cv.py --metric Momega`, then `bootstrap_eval.py`, then `pc_eval_report.py --metric Momega`.
- **Evidence:** `results/20260928_momega_eval/`.

### Drone vs front-camera comparison: the drone's registration error hides its advantage (2026-10-01)
- **What happened:** on identical paired samples the front-camera BEV beat the drone on the training track and the
  drone's lead on the held-out track was not significant.
- **Why (partly):** in simulation the front camera's pose is exact (from the image response), while drone frames carry the
  glide drone's tilt registration error (median 0.4 m, p95 2.3 m). Restricted to drone frames registered within 1 m, the
  held-out drone advantage becomes significant for ResNet18 (+11.6 %) and DINOv2 (+18.1 %).
- **How found:** `scripts/compare_views.py --registration … --max-frame-err-m 1` after the main comparison (post hoc).
- **Rule:** report view comparisons both on all samples and on the registration subset; the subset is a sensitivity check.
  A fair real-world comparison needs the ground camera's calibration error measured too.
- **Evidence:** `results/20261001_bev_vs_drone/RESULTS.md`.

### Mp_sim (simulator energy proxy) needs a controller-state baseline, not only the constant (2026-10-02, W6)
- **What happened:** an image model could "beat the constant" on Mp_sim without seeing terrain.
- **Why:** Mp_sim = commanded throttle × speed over the window; the PI controller's state carried in from before the
  window sets most of it. Pearson r(mean throttle of the 5 s before the window, Mp_sim) = 0.947 (A), 0.824 (C), 0.983
  (D, 4-run set), 0.938 pooled — a linear fit on it explains ~88 % of the variance with no image.
- **How found:** W2's Spearman profile, then the data check of `scripts/mpsim_prior_throttle_baseline.py` (no model).
- **Rule:** Mp_sim model skill counts only if RMSE(model) − RMSE(prior-throttle OLS, fitted on the training folds only)
  has a cluster-bootstrap CI below 0. Never call Mp_sim "Mp".
- **Evidence:** `results/20261002_paper_completion/WORKLOG.md` (W6 section).

### The paper-protocol GPU guard pauses on other agents' command lines (2026-10-02, W6)
- **What happened:** `paper_protocol_cv.py` kept "yielding GPU" briefly with no capture running.
- **Why:** its `pgrep -f` pattern also matches transient `bash -c` command lines of other agents that contain the
  pattern text (e.g. polling loops that grep for `tt_capture_run`).
- **Effect:** short spurious pauses only (fails safe); no fix needed. Check `GPU_HOLD` and the matched command lines
  before assuming a capture is running.
- **Evidence:** W6 section of `results/20261002_paper_completion/WORKLOG.md`.

### Deep cast shadow is outside the training distribution: maps pull shadowed patches toward the training mean (2026-10-03)
- **What happened:** on the unseen field E (paper Fig. 5 test) all three final maps predicted flat bare ground under a
  tree shadow as rough, and the shadowed rock blob B4 as smoother than sunlit rock.
- **Why:** no training patch contains a cast shadow (8356 training views: max 39 % dark pixels, darkest mean luminance
  117; 495 of 498 shadowed field-E patches are darker than that). In deep shadow, bare ground AND rock are predicted
  near each metric's training mean (Mz ≈ 0.64) — a false positive on bare ground and an under-prediction on rock.
- **Size (bare ground, shadow − sun, block bootstrap):** Mz +0.38 [0.16, 0.56] (3.1×), Momega +0.10 [0.05, 0.14],
  Mp_sim +0.32 [0.30, 0.34]; robust to the darkness threshold (70–140) except one Mz setting touching 0.
- **Consequence:** none on the driven routes (re-planning with the shadow neutralised gave identical paths), but the
  Mz route choice had only a ~1.6 % margin without the shadow. One tree, one sun angle, one field.
- **Fix (not done):** add shadowed patches to training (other times of day / shadowed tracks), or mask/flag
  out-of-distribution luminance at map time.
- **Evidence:** `results/20261002_paper_completion/e4_fig5/shadow_analysis/RESULTS.md`, `shadow_results.json`.

### Protocol P (5-fold by patch) leaks same-run neighbours; the blur gain disappears without it (2026-10-06)

- **What happened:** E3 showed that vertical blur *helps* the drone ResNet18 (−0.03 RMSE), opposite to paper Fig. 4.
- **Why:** with 1.5 m patches every 0.3 m, neighbouring patches of the same run land in training and test. A no-image
  baseline (mean label of same-run training patches within 0.5 m) beats the image model (blur Step 9). Blur pushes the
  model toward that smooth neighbour average.
- **How it was found:** run-grouped folds (no same-run neighbours) give a blur effect of −0.010 / +0.003 / +0.017
  (G1 / G2 / G3). Without the leak, the model only matches a surface-type oracle (within-surface ρ ≈ 0).
- **Fix / rule:** always report P numbers next to the leak baseline. For claims about generalisation, use run- or
  location-grouped folds (protocol S) or the map / drive tests.
- **Evidence:** `results/20261003_blur_investigation/WORKLOG.md` Steps 9 to 10, `gpu/H8d_REPORT.md`.

### Substep wheel-energy signals still fail the physical Mp gate (2026-10-06)

- **What happened:** `P_shaft_ss` and `P_trac_ss` from the new physics-substep plugin are terrain-sensitive, but both fail the original slope, acceleration, energy-closure and frame-rate checks. Track C ended after five of six planned captures; one of the five also fails the existing 0.25 s power-gap gate. Slope-site B is missing.
- **Why:** not established. The code integrates at each physics substep and the counter time tracks the simulation clock, but that does not prove the measured wheel quantities equal chassis work. Both signals account for about 0.193 of the mass × gravity climbing work, and frame-rate discrepancies remain well above the 0.10 limit. The shaft signal also carries a large throttle effect.
- **How found:** compared `validation/ss_all.log`, `s3_trackC_ss.log` and the three session manifests, then ran `analyze_power_validation.py` with the pre-registered T0–T7 rules on each new signal (54 listed, 53 accepted). Both decisions are FAIL; an incomplete run cannot be called PASS.
- **Fix to claims:** simulated Mp remains unavailable. Keep `Mp_sim` explicitly a proxy and the new counters unvalidated diagnostics. Investigate the force path and units before a fresh validation; do not rescale or substitute values to pass.
- **Evidence:** `results/20261006_sprint/ENERGY_VERDICT.md` and its two `energy_partial/*/validation_report.json` reports; original criteria in `results/20261003_power_model/VALIDATION_PLAN.md`.

### E5 strict test is location-disjoint, but validation shares training runs (2026-10-06)

- **What happened:** the three E5 strict folds hold out A, C or D for testing with no run in both test and training/validation. Within the two training locations, every validation run also contributes other patches to training (16, 15 and 15 shared runs by fold).
- **Why:** `paper_protocol_cv.py` uses a patch-level validation fraction inside the non-test locations; this is a narrower leakage path than protocol P's training/test overlap. It can make early stopping or hyperparameter selection optimistic, but cannot put held-out-location test patches into training.
- **How found:** mapped every `train_keys`, `val_keys` and `test_keys` entry in `results/20261003_gimbal_experiment/e1_S/drone_Mz/folds.json` to the combined dataset's `run_id` and `location`. Recomputed all six pooled E5 RMSE rows from saved three-seed predictions; the values match the published table after rounding.
- **Fix / reporting rule:** retain the E5 held-out-location test result with this caveat. For any new training, split validation by whole run within the training locations; compare against the saved protocol before claiming a gain.
- **Evidence:** `results/20261006_sprint/DATASET_AUDIT.json` and `RECOMPUTED_E5.json`.

### Discovered-area label and predictor measured different regions (2026-10-06)
- **What happened:** the pre-drive area predictor under-predicted LiDAR-discovered area by 15–24 % on the held-out
  trajectory test, though it was within 3 % on the earlier diagnostic.
- **Why:** `trajectory_outcomes.py` counts every 0.5 m cell the LiDAR sees; `geometric_predictors.py` can only ray-cast
  inside the drone survey's height map. 10–17 % of the seen cells were outside the survey. The diagnostic that set the
  tolerance compared against survey-region area only (every 2nd scan).
- **How found:** `geometric_predictors.py validate --every 1|2` on the test captures reports `area_all` and `area_known`.
- **Fix:** use one definition for label and prediction (survey-region cells) or survey ≥ R = 15 m around every route;
  predict geometry only along the reachable part of a path when stalls are possible. Evidence:
  `results/20261006_trajectory_test/WORKLOG.md` (22:00), `diag_area/`.
- **Implemented (offline):** `trajectory_test.py run --area-label known --area-known-json <validate --every 1>` scores
  area on the survey region; `reach-plans` + `--allow-post-drive-geometry` is a labelled post-drive diagnostic. Default
  output byte-identical to the committed scores. Post-hoc on the 6 Oct drives (not a verdict): 8/10, with a ≈ −8 % bias
  on completed drives. `results/20261006_area_definition/README.md`.

### Simulated Husky stalls: two kinds, slope stalls at fixed places, strip stalls mostly at low reference speed (2026-10-06)
- **What happened:** 16 stalls in the 83 trajectory drives (7 of today's 30): 10 on slope paths, 6 on rough strips
  (5 coarse rock, 1 fine gravel). They dominate time-prediction errors; the pre-drive model has no stall term.
- **Why (inferred, not proven):** slope stalls recur at fixed spots (C1 ≈ 3.2 m 4/4, C4 up ≈ 11.4 m 4/4, C4 down
  3.45 m 2/2) regardless of speed — likely a terrain step (camera not inspected). Strip stalls: slow speed-controlled
  drives (0.5–0.7 m/s) stalled in 4/6 strip crossings vs 1/15 at 0.85–0.9; the controller enters the strip at low throttle
  and, once stopped on rock, even throttle 0.85 cannot restart the 500 kg simulated Husky. Some stalls are random
  (identical Track D drives differ).
- **How found:** `results/20261006_stall_analysis/` (stall_events.csv, WORKLOG steps 1–4). A rough-strip × slow table
  ranked the 3 held-out stalled drives highest (Brier 0.051 vs 0.143 constant, CI −0.21…+0.01), but the slow split was
  chosen after seeing the test stalls → a hypothesis for a pre-registered test, not a result.
- **Fix (proposed):** keep P(stall) as a separate output (Brier vs constant); score time on completed drives; test the
  table model pre-registered on a fresh layout at 5 speeds; inspect the C1/C4 terrain.

### Real Jackal: battery and motor energy are the same measurement; drive efficiency cannot be fitted from them (2026-10-06)
- **What happened:** fitting a battery model to sessions 1–2, "battery energy ≈ idle + motor energy" fit very well.
- **Why:** the battery current is the sum of the rail currents and the drive-rail current is the sum of the two motor
  drivers, so the relation is an identity, not an efficiency. The BMS charge counter drops only 0.30× / 0.48× of the
  integrated current and its percentage is not monotone, so capacity and the SoC axis cannot be anchored. One speed only.
- **How found:** `results/20261006_battery_model/` (fit_battery_jackal.py, RESULTS.md).
- **Fix:** fitted only what is identifiable (R_int 0.0706 Ω, idle 61.3 W); drive efficiency stays PLACEHOLDER until
  runs at several speeds/slopes with known robot mass and a logged full discharge (field session 3 plan).

### Fresh seed-4 time and stall predictions fail their frozen baselines (2026-10-07)

- **What happened:** 30 genuine HERCULES drives on a new seed-4 layout gave 28 completed routes and two stalls. The
  pre-drive rough × slow route-risk model had Brier 0.321 versus 0.066 for the training-drive constant (difference
  +0.256, 95% drive bootstrap +0.138 to +0.352). On completed drives the DINOv2 image time head had MAE 3.109 s,
  versus 2.450 s for the image-free speed head and 3.256 s nominal; its improvement over either baseline was not
  established. Both registered gates FAIL, and eight captures also failed legacy capture gates.
- **Why:** the four-cell stall model assigns roughly 0.64–0.67 route risk to every 0.5–0.8 m/s lane, but only two
  of those 24 drives stalled; the speed threshold was too coarse on this layout. The image time head did not improve
  on the speed-only head. These are observed model limitations, not a pipeline error inferred from exit codes.
- **How found:** predictions were hashed before any seed-4 drive (`FREEZE.json`); all 30 names and all hashes matched
  after capture. The 150 output rows (image, image-free, constant and nominal predictions) matched frozen values
  exactly. `trajectory_outcomes.py` labeled 385 segments; Mz ranged 0.00085–2.74 and Momega 0.02195–0.796, so the
  labels were not constant. See `results/20261007_time_area_gate/AUDIT.json` and `RESULTS.md`.
- **Fix/status:** keep these model heads exploratory. Diagnose false-positive risk and time residuals, revise and
  register a new model against an untouched layout before claiming predictive capability. Keep noncompletion
  probability separate from completed-route time.

### Survey-known area is close on seed 4, but strict area and clearance gates remain open (2026-10-07)

- **What happened:** the frozen full-route area predictions were within ±10% of measured survey-known LiDAR area
  on all ten named drives (error −6.6% to +7.2%). The registered strict area gate still FAILS: three of the ten
  captures have speed/stall gate failures. The secondary d_min tolerance ±0.75 m held on only 5/10 drives.
- **Why:** using the same nine-frame survey-known cell set removed the earlier all-cell versus known-cell mismatch.
  The near-side lane has a repeated d_min error near −1.02 m; its geometric cause is still unverified. A good area
  error cannot override the pre-registered capture-validity requirement.
- **How found:** `geometric_predictors.py validate --every 1` used all LiDAR scans (239–339 per named drive) and the
  survey frames; `score_area.py` compared measured known-cell area with predictions frozen before driving and
  checked each capture gate. See `results/20261007_time_area_gate/area_scores.json` and `AUDIT.json`.
- **Fix/status:** retain the earlier all-cell 2/10 FAIL, investigate the speed gate and d_min offset, then register
  another untouched-layout test if area acceptance is still needed. Do not relabel this run as PASS.
### DINOv3 on a whole large top view shows image position, not terrain; use per-patch pooled features (2026-10-06)

- **What happened:** the held-out-track top view (580 × 900 px) was run through DINOv3 in one pass at 576 × 896 px.
  The PCA colours and the 6 k-means groups followed position in the picture (left/right/top bands). They did not pick
  out the rock or gravel strips. The 224 px demo (`scripts/dinov3_demo/run_pipeline.sh`) is too coarse here: 14 × 14
  cells of about 2 × 3 m.
- **Why:** not root-caused. The likely cause is that one whole-scene pass mixes context and position across the
  image. Our models never see it that way: they get one 1.5 m patch at a time.
- **Fix:** do it the way the pipeline does. Cut 1.5 m patches at the training resolution (64 px), resize each to
  224 px, then mean-pool its DINOv3 patch tokens (`ml/dinov3/features.py::pooled_features`), and run PCA / k-means
  over the patches. The rock and gravel strips, trees and shadows then form separate groups without any labels.
- **Where:** `results/20261005_week08_presentation/topview/features_patches.py`. Evidence: `dino_patches/figure.png`.
  The whole-image attempt was not kept.
### Offline multiobjective planner defaults are placeholders, not a hard safety certificate (2026-10-10 EDT)
- **What happened:** preparation for a P0–P4 ablation found that `ml/costmap/multiobjective.py` defaults speed ratio to 1, energy/m to a uniform placeholder, clearance to infinity, tilt to zero and the hard tilt fraction to infinity when layers/limits are not supplied.
- **Why / cause:** the planner was built as an offline simulation prototype before validated energy, risk and physical tip-angle inputs existed. Its `blocked` and finite-vibration masks can reject cells, but absent clearance/tilt inputs do not prove those cells safe.
- **How found:** source inspection against `results/20261006_step6_planner_drives/RESULTS.md` and `results/20261007_time_area_gate/RESULTS.md`; the latter keeps failed time/stall/strict-area gates.
- **Fix / boundary:** `docs/plans/STAGED_PLANNER_ABLATION_PROTOCOL.md` specifies a fail-closed candidate gate and keeps P3/P4 disabled until their input gates pass. Existing code and historical outcomes were not modified. A future implementation must test unknown, NaN, obstacle and missing-registration rejection before any real route claim.
- **Evidence:** `ml/costmap/multiobjective.py` (`CostLayers`, `Safety`, `cell_cost`), protocol above. No new planner experiment was run.
- **Code fix (2026-10-11):** the planner now fails closed. (1) A missing clearance or tilt layer is recorded in
  `CostLayers.missing`. `cell_cost` and `score_path` raise `ValueError` when a rule that needs that layer is on
  (`lam1`, `hard_clearance_m > 0`, `lam2`). (2) `Safety.hard_tilt_fraction` defaults to 1.0, so cells at or past the
  tip angle are blocked; it was infinity. (3) A NaN tilt cell is impassable. (4) `score_path` counts an unknown
  clearance or tilt as a violation and lists it in `safety_unknown`. Evidence: `ml/costmap/test_multiobjective.py`
  (41 passed, with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest ml/costmap/`). `plan_multiobjective.py
  reproduce` on the 5 saved drive plans printed "REPRODUCED". The maximum passable tilt in those maps is 10.3°, so
  the new tip limit changes no earlier sweep. **Still open:** `scripts/plan_multiobjective.py` fills NaN tilt (no
  elevation) with 0 before building the layers. That is a script-level fail-open, left unchanged so earlier results
  stay reproducible; the staged ablation must not use it that way.

### Energy telemetry: relative energy supported, absolute scale not validated (2026-10-11)
- `scripts/field/energy_audit.py`: the MCU and BMS currents are the same sensor.
- ∫I dt is 2.1–3.4× the BMS charge drop, in every recording. The absolute Wh scale is unresolved.
- The motor-driver and MCU drive powers agree within 3 % (means), so relative motor/drive energy is supported.
- Validate with the BMS % or voltage at the session start and end, or a wall-meter recharge.
- Evidence: `results/20261011_energy_audit/README.md`.

### Surface type transfers across days and sites; LiDAR geometry does not (2026-10-11)
- **Surface type transfers:** the s3 surface means predict s1 (asphalt, 26 Sep) and s2 (grass, 4 Oct) much better
  than the constant: Mz −0.051 [−0.069, −0.034], Mω −0.041 [−0.045, −0.036].
- **LiDAR geometry fails:** a ridge on look-ahead VLP-16 geometry does worse than the constant cross-session (Mz
  +0.059 [+0.033, +0.086]) and is inconclusive within s3. At VLP-16 density the geometry does not capture what drives
  Mz on these surfaces.
- Evidence: `results/20261011_lidar_baseline/RESULTS.md`.

### "Independent-site" test was the same ground on other days; labels repeat poorly at one spot (2026-10-11)
- **What happened:** the C1-front test (train s3 → test s1 + s2) was reported as "different days and sites".
- **Cause:** all three sessions drove the same campus roads and grass field. Session 1 followed the s3 R1 roads, and
  session 2 the s3 R2 grass field. Nobody compared GNSS tracks between sessions.
- **How found:** data audit. Robot GNSS at each patch: 99 % (s1) and 100 % (s2) of test patches lie within 10 m of a
  training patch of the same surface. Front frames at nearest-neighbour locations show the same lamp posts, sculpture
  and buildings (`results/20261011_data_audit/site_overlap_pairs.jpg`).
- **Fix:** claims reworded to "cross-day, same-site" in RESULTS.md (correction note, numbers kept), the final report
  and the master plan. The drone R1 → R2 test is a genuine new field (median 52 m from any training patch).
- **Related finding:** same-spot revisits (< 0.5 m, different passes, same day) give an Mz correlation of only 0.30
  (asphalt) and 0.08 (grass). Same-ground medians shift by ±0.1 between days, with unchanged resonance peaks (7.8 Hz
  asphalt, 3.1 Hz grass) and still-robot Mz ≈ 0. Within-surface Mz is mostly pass-to-pass variation, which caps any
  image or LiDAR predictor at the surface oracle.
- **Rule:** before calling a test cross-site, measure the distance between the test patches and the training patches
  in a shared frame (GNSS or drone map).
- **Evidence:** `results/20261011_data_audit/AUDIT.md`, `sites_driving.md`, `label_repeatability.json`.

### Drone prior map across days: surface level only; time transfers, energy shifts by day (2026-10-11)
- **Test:** Addendum I. All images from the s3 drone mosaics (7 Oct); train s3 (952) → test s1 (26 Sep) + s2 (4 Oct)
  (1116 patches, same ground, LiDAR-registered ≈ ±1 m).
- **Patch level:**
  - Mz and Mω: DINOv2, DINOv3 and ResNet18 all beat the constant and all lose to the s3 surface oracle;
  - energy is inconclusive;
  - within-session Spearman ≤ 0.28.
- **Route level (10/20 m chunks):**
  - time = length / (0.898 × commanded speed), ratio learned on s3: **1.0 % MAPE** (10 % without the ratio);
  - mean Mz beats the constant, not the oracle;
  - motor energy has 30–37 % MAPE (oracle 24 %): energy per metre on the same surface differs between days. Calibrating
    the day scale from the first 2 chunks gives 15–17 % (exploratory, CI includes 0).
- **Planner:** routes planned on the predicted maps and scored with other days' measured labels show no measured gain
  (P2 vs shortest: Mz +0.001). The testable domain is one road plus a little grass, so routes differ only within a
  surface.
- Evidence: `results/20261011_prior_map_cross_day/`, `results/20261011_planner_cross_day/`.

### Same-spot Mz disagreement is mostly position drift, driving and direction, not "random" labels (2026-10-11)
- **Correction:** the data audit said labels "barely repeat" (r 0.08–0.30). That was too strong.
  `scripts/field/repeatability_drivers.py` splits within-day same-spot pairs (< 0.5 m, different passes):
  - **s3 R1 (mixed surfaces):** passes within 2 min agree r = 0.89; passes > 5 min apart r = 0.28. Odometry drift
    makes a "same spot" far apart in time a different spot.
  - **s1 (asphalt):** |ΔMz| grows with acceleration (Spearman 0.44), speed variation (0.40), speed difference
    (0.36) and turning (0.35). Steadily driven pairs differ less (median 0.089 vs 0.141), still close to random
    asphalt pairs (0.103): asphalt has little true variation to repeat.
  - **s2 (grass slope):** not driving-related (Spearman ≤ 0); 85 % steady. Same-direction pairs differ about half
    as much as opposite-direction ones (0.108 vs 0.195): uphill vs downhill matters.
- **Fix for future data:** steady speed, repeated passes in the SAME direction, accurate position (cones / markers
  seen by the drone, or RTK), and direction/slope recorded as an input.
- Evidence: `results/20261011_repeatability/RESULTS.md`.

### Clean (steady-driving) labels do not reveal within-surface skill (2026-10-11, Addendum J)
- **Test:** only steady label windows (no speed change, acceleration, turning or joystick change); 1 468 of 2 068
  patches. J1 within s3 (40 m blocks), J2 cross-day; DINOv2, DINOv3, ResNet18, 3 seeds, GPU.
- **Result:**
  - every model beats the constant (Mz and Mω, both tests);
  - none beats the surface oracle (J1 inconclusive, J2 FAIL);
  - within-surface ranking Spearman ≤ 0.23.
- **Meaning:** removing driving artefacts from the labels does not change the conclusion; the drone image tells the
  surface type, not the within-surface vibration.
- Evidence: `results/20261011_clean_label_retrain/RESULTS.md`.

### Slope check: driving direction matters, slope size does not; slope does not improve predictions (2026-10-11)
- **Test:** `scripts/field/slope_check.py`. Slope from IMU pitch (while driving) and LiDAR look-ahead (before
  driving); they agree (Spearman −0.62; uphill = −IMU pitch in this convention).
- **Same spot, opposite directions:** the "uphill" pass has higher Mz in s1 (+0.069), s2 (+0.087) and s3 R2
  (+0.165), lower in s3 R1 (−0.059). But s1 is almost flat (median 0.1°), and the size of the slope difference does
  not predict the size of the Mz difference (Spearman −0.45 … 0.02). So the DIRECTION of travel matters, but not
  in proportion to slope: road camber, wheel line, motor load or other direction-dependent effects. Unresolved.
- **Within a surface:** Mz vs slope is weak and inconsistent in sign (−0.25 … +0.37).
- **Prediction:** adding the LiDAR slope (pre-drive) to the surface type never helps (within each recording
  INCONCLUSIVE or FAIL; cross-day FAIL, +0.012).
- **Next data:** record lanes in both directions separately (≥ 3 passes each) and treat direction as an input.
- Evidence: `results/20261011_slope_check/RESULTS.md`.

### Planner fail-closed claim has limits (software audit, 2026-10-11)

- **What happened:** despite the earlier fail-closed fixes, default multiobjective planning admits cells with missing
  clearance/tilt, and cells exactly at theta_tip remain passable.
- **Why:** `_require_safety_layers` requires missing layers only for selected soft/clearance rules; missing tilt defaults
  to zero. Hard tilt mask uses `<=`. `score_path` flags unknown safety but can return finite J.
- **How found:** source inspection and explicit synthetic 2×2 boundary probes (4/4 cells pass in each case).
- **Fix/status:** no numerical planner change in this preservation-focused cleanup; limitation recorded for the next
  safety batch. Historical route reproduction is not physical safety validation. Never execute these routes on that basis.
- **Evidence:** `results/20261011_code_health_audit/planner_safety_findings.json`, `FINDINGS.md`, `planner_replay.json`.
  Saved real r1 map reproduced shortest 173.90 m and least-cost 176.83 m with identical path hashes before/after;
  its 26.19 m GNSS fit error still excludes narrow-corridor WGS84 navigation.

## Battery Mp per 1.5 m patch is too noisy on the Jackal (2026-10-12)
- **What happened:** models trained on the paper's Mp (battery V·I per patch) did not beat the constant per patch.
- **Why:** `platform/mcu/status/power` is 1 Hz; a patch lasts ~2.8 s at 0.54 m/s, so each label rests on ~3
  readings (per patch r = 0.73 with the 50 Hz motor energy; per path r = 0.998).
- **How found:** `scripts/field/eval_clean_retrain.py --metrics E_batt_J E_batt_drive_J`; label check in the README.
- **Fix / rule:** judge battery energy per path or per ≥ 10 m segment (`scripts/field/battery_mp_paths.py`: 3–9 %
  error), or use the 50 Hz motor energy for per-patch training and call it motor energy, not Mp.
- **Evidence:** `results/20261012_battery_mp_training/`.

## DINO appearance clusters do not add within-surface skill (2026-10-12)
- **What happened:** k-means groups of DINO patch tokens separate grass, gravel pattern, smooth and cracked asphalt,
  but adding the group shares to the surface type made vibration predictions worse (Addendum K, DINOv2 k = 8: FAIL
  within s3 and cross-day).
- **Why:** the group–vibration link changes from place to place and day to day (inside one 40 m block the order flips;
  on s1 the groups are equal). A pooled table can show a false "look → vibration" link that is really the day.
- **How found:** `scripts/field/dino_token_clusters.py`; per-block check of asphalt groups.
- **Rule:** never read within-surface effects from pooled means across sessions; test with held-out blocks and days.
- **Evidence:** `results/20261012_dino_token_clusters/`.

## Whole-frame DINO: check context leaks before believing a gain (2026-10-12)
- **What happened:** DINOv2 on the whole drone frame beat 1.5 m crops and, within s3, the surface type (post-hoc head).
- **Risk checked:** contextual tokens can carry the robot (direction → up/downhill) and frames shared across block
  edges. Controls: robot blanked, block cores > 10 m, surroundings-only ring. All kept most of the gain; the ring alone
  matched the patch, so the signal is context/place, not the ground under the wheels.
- **Also found:** a feature from ~5 averaged frames is not comparable with a single-frame window (distances 2.5 vs 24);
  calibrate "unknown" thresholds with features made the same way on both sides.
- **Evidence:** `results/20261012_dino_whole_frame/CONTROLS.md`, `scripts/field/dino_whole_frame_controls.py`.

## Whole front images "win" partly by recognising the place (2026-10-12)
- **What happened:** DINOv2 on whole D435 images beat the drone and the surface type for Mz within session 3.
- **Why (control):** the top quarter of the same frames (sky, buildings, no ground) alone beat the surface type far from
  training (0.158 vs 0.181): contextual tokens encode where the robot is. Ground pixels still add (0.132).
- **Rule:** with whole-image features always run a no-ground control (sky/background tokens) and a new-field test; on
  the new field (R1 → R2) the front advantage vanished and the drone won for Mω.
- **Evidence:** `results/20261012_raw_image_dataset/`.

## Multi-objective route choice (Mz + Mω + motor energy) on real drone images (2026-10-12)
- **What:** the planner could only plan one route per metric; nothing chose between them, and `ml/costmap/multiobjective.py`
  had only Mz plus a placeholder energy layer.
- **Fix:** bumpiness layer (`CostLayers.bumpiness`, weight `w_W`) and `choose()` (Pareto set, each metric ÷ the shortest
  path's value, weighted by a mission profile, detour must gain ≥ `min_gain`). `plan_from_drone_image.py` now saves
  `maps_<tag>.npz`; `scripts/field/multiobjective_drone_routes.py` builds candidates, scores and chooses.
- **Evidence:** `results/20261012_multiobjective_routes/RESULTS.md`. Re-run reproduced all 15 earlier routes exactly.
  Clip C (real surface choice): chosen route −17 % Mω, −9 % Mz, −10 % motor energy, same length. Clips A and B (one
  surface): no detour gains ≥ 5 % → shortest kept. Tests: `ml/costmap/test_multiobjective.py` (73 pass).
- **Limits:** predicted, not driven; no obstacle/tilt layer (offline fallback); 5 % rule is a chosen parameter.

## Deployed models on an unseen drone video (DJI 0012, 15 Sep 2026) (2026-10-13)
- **What:** ResNet18 deployment models (session 3) run on 14 straight-down frames of a video with no robot log.
- **Found:** surface ordering transfers (gravel: high Mz, low Mω; grass: high Mω). Energy predictions are shifted
  above every training median (sun/shadow, new place); tall vegetation and shrubs (never trained) get the LOWEST Mz.
- **Pitfalls:** the DJI altitude field (≈ 100 m) is not height above ground; scale taken from the robot (assumed
  Jackal, 1.56 mm/px). The robot sits on the road it drives on: skipping its box removes the road — fill the box with
  neighbouring ground instead (`--fill`).
- **Evidence:** `results/20261013_dji0012_unseen_filled/RESULTS.md`. No labels: not a test error.

## Paper Fig. 3 on the real Jackal (depth-measured mount, 3 seeds) (2026-10-13)
- Front-camera error grows with distance; drone (same patches) stays flat. Drone reliably better only at 7–9.5 m
  (Mz +16.7 % [+2.9, +32.1], Mω +15.4 % [+9.5, +33.6]); 2–7 m no reliable difference. The far bin is small (104 views).
- Explains Table I: it used 2–5 m patches, where the front camera is at its best.
- Evidence: `results/20261013_fig3_distance/FIG3.md`.

## Simulated battery for HERCULES: physics model, not the simulator's wheel energy (2026-10-14)
- **Need:** the supervisor's energy output and the explorer's return reserve need a battery state in simulation. The
  simulator has no battery.
- **Why not the simulator signal:** the Chaos wheel-energy counters failed the physics checks
  (`results/20261003_power_model/`): the simulated Husky is 500 kg, has no rolling resistance, and turning costs no
  wheel power.
- **Fix:**
  - `ml/energy/drive_power.py`: P_mech = v·(m g Crr cosθ + m g sinθ + m a) + μ_lat m g L/4 · |ω|, using Husky A200
    spec values (manual fetched 2026-10-14) and literature Crr / μ_lat per surface.
  - `ml/energy/battery.py` HUSKY_A200: the battery.
  - `scripts/sim_battery.py`: applies both to a capture.
  - Outputs carry `"status": "modelled"` and list every placeholder.
- **Rules:**
  - Never call this measured energy.
  - Do not credit an image model for "predicting" it: the energy depends on the surface map that we give the
    model.
  - Unknown surfaces are counted (`unknown_surface_fraction`), never hidden.
- **Evidence:** 18 tests (`ml/energy/test_drive_power.py`, `test_battery.py`). On a 10-07 capture: smooth 87 W,
  fine gravel 121 W, coarse rock 166 W at about 0.9 m/s. That is close to the A200's rated 3 h average runtime
  (about 160 W from 480 Wh).

## Survey-image predictors read slope through shading (sim Lake_Showcase, 2026-10-15)
- **What happened:** image+speed models beat speed-only for modelled energy (lane-out RMSE 115 vs 141 J) and slightly
  for Mz (−5 to −8 %), while the surface oracle did not help.
- **Cause:** sunlit survey patches are the uphill lanes. Brightness vs grade r = 0.74; grade vs modelled energy
  r = 0.91; brightness vs Mz r = 0.50 (grass). The models learn slope from shading, a cue that depends on the sun
  angle.
- **How found:** a confound check after the evaluation (`results/20261015_predictor/RESULTS.md`).
- **Rule:**
  - Give slope explicitly (DEM from the survey depth) before crediting images.
  - Never call a modelled-energy prediction terrain evidence.
  - Vary the lighting or the map before any generalisation claim.

## A height map from the UAV photo alone gives the shape but not the slope (sim Lake_Showcase, 2026-10-20)
- **What happened:** Depth Anything V2 Large was run on the 80 m survey photos, with the same tree filter as the true
  DEM.
  - Height vs the true DEM: r 0.86. 2 m slope: r 0.09. 4 m segment grade vs measured: r 0.54, 2.7–2.9°, against
    3.3° for flat ground and 1.6° for the true DEM.
  - Predictor energy: 132–149 J, the same as speed only (141 J). The true DEM gives 86 J.
- **Cause:** tree clusters wider than the filter window remain, and the network adds a scene-wide gradient. It is
  trained on perspective photos, not nadir maps.
- **How found:** preregistered comparison, `results/20261020_photo_heightmap/PROTOCOL.md`; the scale was fitted by
  oracle and by transfer from one photo (equal results).
- **Rule:** do not use a monocular photo height map for slope or energy. The survey drone needs depth or stereo. Test
  a nadir-trained model or stereo before claiming otherwise.
- **Evidence:** `results/20261020_photo_heightmap/RESULTS.md`, `fig_photo_to_heightmap.png`; RViz: `rae predictor`.

## Height map added to the UAV input replaces the image's shading cue (sim Lake_Showcase, 2026-10-20)
- **What happened:** a 4 m travel-up height-map patch from the survey DEM was added beside the image patch. It is
  reduced to 4 features: grade along travel, |cross slope|, roughness and relief.
  - Modelled energy: DEM+speed 86 J vs ResNet18+speed 115 J vs speed 141 J (lane-out). Area-out: 112 vs 149 vs 158 J.
  - Mz: DEM+speed passes against speed in both splits.
  - The image adds nothing to the DEM, except one area-out energy case (ResNet18) that is not repeated lane-out.
- **Cause:** the image gain of 10-15 was the slope read through shading. The height map carries the slope directly.
- **How found:** a preregistered comparison with the same rows, splits and bootstrap as 10-15
  (`results/20261020_predictor_dem/PROTOCOL.md`). Input check: DEM grade vs measured grade r = 0.87, bias −0.08°.
- **Rule:** use height map + speed as the terrain input. Credit the image only where image+DEM beats DEM. Energy stays
  modelled, so this is a consistency check, not terrain evidence.
- **Evidence:** `results/20261020_predictor_dem/RESULTS.md`, `scores.json`, `fig_image_plus_heightmap.png`.

## Survey depth gives a usable DEM; geometry-only maps see the lake as ground (sim Lake, 2026-10-15)
- **DEM:** elevation = −(drone_z + ground depth), with trees removed by the planner's grey-opening filter. Against
  the driven pose height: RMSE 4–8 cm, corr 0.997 on sloped lanes (`results/20261015_explorer/world_validation.json`).
- **Geometry-only exploration (B1)** drove into the lake in 11/16 offline missions. The aerial surface map (B3) gave
  0. The return-reserve explorer (B4) returned 16/16, against 4/16 for B1/B3.
- **Limit:** disjoint survey photos confine each mission to one photo. Survey a gap-free mosaic for exploration
  studies.

## Online learning roughly halves the explorer's energy prediction error in simulation (2026-10-15)
- **Result:** B4 at 40 kJ, 3 starts, OFF vs ON. Pooled mean absolute energy error on legs 5+ was 13.5 % (OFF) vs
  5.7 % (ON); time 2.7 vs 2.3 %. Same safety (3/3 home, 0 water). The fixed model over-predicts energy by about 10 %;
  learned factors 0.82–0.94.
- **Caveat:** one run per condition, and the energy truth is the battery model on the real motion.
- **Evidence:** `results/20261016_online_learning/`.
- **Placement pitfall:** `run_route_session.Rig.place` never corrects the drone's height when it is already
  horizontally over the destination. Raise it first: `rae drone up --agl 20`.

### Explorer discovered area (2-D ray cast) over-counts LiDAR area by ≈ 46 % (2026-10-18)
- **What happened:** `World.visible_from` (15 m ray cast on world.npz) gives median 1329 m² per Lake drive; the LiDAR
  saw 926 m² of the same surveyed region (84 drives). Recall 1.00, precision 0.69.
- **Why:** the excess is all 5–15 m from the track (LiDAR coverage 1.00 at ≤ 3 m, 0.61 at 10 m, 0.27 at 14 m). Sparse
  16-channel ground returns at range and 3-D occlusion are the candidates; not isolated.
- **How found:** `results/20261018_lidar_area_check/check_area.py`, `by_distance.py` on the lk/ls captures.
- **Fix:** open. Do not report explorer areas as LiDAR-measured; options: effective range ≈ 10 m or distance weighting,
  then re-run B1/B3/B4. Evidence: `results/20261018_lidar_area_check/README.md`.

### Map built while driving reproduces the LiDAR area label exactly (2026-10-19)
- **What:** `ml/exploration/live_map.py` (Nav2-style occupancy grid from LiDAR scans) gives the same seen cells as
  `trajectory_outcomes.lidar_scan_outcomes` on 16/16 Lake drives (`results/20261019_live_map/replay.json`).
- **Limit:** bounded by the survey grid; up to 131 m² per drive outside it is dropped. Explorer not switched yet.
- **Step 2 (2026-10-19):** the explorer now builds and uses the LiDAR map while driving (`--map lidar`). Test mission
  `experiments/20261019_155148_explore_B4_lidarmap_test/`: 131 → 2257 m² seen in 5 legs; measured new area above the
  predicted (view-from-goal) on all 5 legs because the LiDAR also maps along the path. `results/20261019_live_map/`.
