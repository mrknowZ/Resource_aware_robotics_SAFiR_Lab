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
