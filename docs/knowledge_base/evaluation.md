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
