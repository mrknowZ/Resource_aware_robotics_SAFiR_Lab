# Experiment — WP5 on the expanded dataset (2026-09-21)

Results: `results/20260921_wp5_expanded_dataset/`
Prerequisite diagnosis: `results/20260921_capture_yield_diagnosis/`
Supersedes: `experiments/20260920_wp5_three_way_comparison/`

## Motivation

The published comparison (125 samples, 1 seed) could not distinguish any model
from any other: 90 % of its test squared error came from a single point, and
dropping that point reversed the DINOv2/DINOv3 ordering. Before changing models
it was necessary to (a) get more data and (b) evaluate with error bars and rank
metrics.

## Procedure

**No simulator was run.** All data came from archived captures.

1. Surveyed all 37 `*_autonomous_avoid_capture` directories; 15 carry the
   full-rate 333.3 Hz IMU (i.e. post-`GFrameCounter` fix).
2. Preflighted all 15 (`import_scripted_capture.py --preflight-only`):
   11 pass, 4 blocked on IMU jitter.
3. Imported the 11: 10 succeed, `20260920_202039` correctly refused (drone frame
   1.01 m below the rebased ground plane — the LOD ground-height issue).
4. Built pooled datasets; found only 4 of 10 runs yield any samples.
5. **Diagnosed the cause** — see the yield-diagnosis results. Pose-stream
   dropouts, not driving behaviour. Two hypotheses tested and refuted along the
   way (sampling-rate dependence; ESCAPE manoeuvres).
6. **Recovered the 4 blocked captures non-destructively**: shadow directories
   with symlinked PNGs, then `trim_to_clean_segment.py` unmodified. Originals
   verified intact afterwards.
7. Swept `max_speed_variation_fraction` ∈ {0.10 … 0.30} and chose **0.20**:
   167 samples, more than the published 125 at a *stricter* threshold.
8. Assigned **run-level** splits by hand so each split spans the roughness range
   and the global max sits in train (`outside_training_label_range: 0`).
9. Trained 3 models × 3 seeds × 40 epochs on CPU, then evaluated.
10. Computed RMSE/MAE with seed SD, one-sample t against the constant,
    Spearman/Pearson, prediction-spread ratio, and a per-run separation test.

## Outcome

DINOv2 (−4.6 %) and DINOv3 (−3.4 %) beat the constant predictor on RMSE in 3/3
seeds; DINOv3 significantly (p = 0.0051). **This is reported as a negative
result anyway**, because four independent checks contradict it: no model beats
the constant on MAE; predictions carry ~9 % of the target spread; rank
correlation is ~0 or negative; and no model reliably separates two test runs
whose true mean Mz differs 5×.

The genuine finding is that frozen DINO features are ~20× more stable across
seeds than a scratch ResNet18 (SD 0.0013–0.0059 vs 0.0268).

## Deviations and caveats

- `max_speed_variation_fraction` = 0.20, still above the paper's 0.15 (which
  yields 42 samples here). Down from 0.25 in the previous run.
- ResNet18 remains **randomly initialised** — not a faithful baseline. No
  pretrained weights are cached locally; fetching them is the top next step.
- 3 seeds (df = 2) is thin for p-values.

## Reproduction

```bash
# figures
.venv-terrain/bin/python scripts/plot_wp5_expanded.py

# training matrix (per model/seed)
python3 -m ml.dinov2.regressor train \
    results/20260921_wp5_expanded_dataset/dataset/dataset.json \
    <out>_train --metric Mz --epochs 40 --seed <s> --device cpu
python3 -m ml.dinov2.regressor evaluate \
    results/20260921_wp5_expanded_dataset/dataset/dataset.json \
    <out>_eval --metric Mz --device cpu --checkpoint <out>_train/best.pt
```

Note `matplotlib` works only under `.venv-terrain` (numpy 1.21 / mpl 3.5); the
system python has numpy 2.2, which the installed matplotlib cannot import.

Staged imports, shadow captures and swept datasets live in the session
scratchpad and are not versioned; they rebuild from
`scripts/import_scripted_capture.py`, `scripts/trim_to_clean_segment.py` and
`ml.aerial_features.pipeline` with `results/.../import_config.json`.
