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
