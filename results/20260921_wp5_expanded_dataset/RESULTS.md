# WP5 on the expanded dataset — ResNet18 / DINOv2 / DINOv3, 3 seeds

Date: 2026-09-21. Map `/Game/CityMapCalibrated`. Metric: **Mz**.
Supersedes `results/20260920_wp5_three_way_comparison/` (125 samples, 1 seed).

## Headline

**DINOv2 and DINOv3 beat the constant predictor on RMSE in 3/3 seeds — and that
result is a calibration artifact, not terrain awareness.**

The models do not predict terrain. They predict a better *number*.

## What changed since the previous comparison

| | previous | this run |
|---|---|---|
| samples | 125 | **167** |
| `max_speed_variation_fraction` | 0.25 | **0.20** (closer to the paper's 0.15) |
| source captures | 3 | **8** |
| seeds | 1 | **3** |
| splits | inherited | run-level, designed |
| worst point's share of sq. error | 61.6 % | **20.6 %** |
| test samples outside train label range | not reported | **0** |

The extra data came entirely from archived captures — no simulator time. See
`results/20260921_capture_yield_diagnosis/RESULTS.md` for how, and why 6 of 10
captures yield nothing.

Splits are **run-level** (no patch from one drive appears in two splits) and
were assigned so each split spans the roughness range, with the global maximum
kept in *train* so the test set never demands extrapolation.

- train 104 — runs 202904, 201216, 204311, 205724 (mean Mz 0.0554, max 1.3355)
- val 23 — runs 205044, 195541 (mean 0.0618, max 0.7261)
- test 40 — runs 210552, 203501 (mean 0.1440, max 1.2122)

## Results

40 held-out test patches, 3 seeds, 40 epochs, CPU. ± is sample SD over seeds.

| Model | RMSE | MAE | vs constant | beats constant |
|---|---|---|---|---|
| constant predictor | **0.3017** | **0.1453** | — | — |
| **DINOv2** (frozen ViT-S/14) | **0.2879 ± 0.0059** | 0.1672 ± 0.0143 | **−4.6 %** | 3/3 seeds |
| **DINOv3** (frozen ViT-S/16) | **0.2914 ± 0.0013** | 0.1836 ± 0.0044 | **−3.4 %** | 3/3 seeds |
| ResNet18 (random init) | 0.3305 ± 0.0268 | 0.2088 ± 0.0256 | +9.5 % | 0/3 seeds |

One-sample t against the constant (df = 2): DINOv3 t = −13.90, **p = 0.0051**;
DINOv2 t = −4.08, p = 0.055; ResNet18 t = +1.86, p = 0.20.

On the face of it DINOv3's margin is statistically significant. **It should not
be reported as a win.** Four checks say why.

## Why the RMSE win is not terrain awareness

### 0. No model beats the constant on MAE

Every model is *worse* than the constant predictor on MAE (0.1453): DINOv2
0.1672, DINOv3 0.1836, ResNet18 0.2088. RMSE is tail-sensitive and MAE is not,
so a model that wins on RMSE while losing on MAE is winning on the few large
targets, not on typical-case accuracy. That is the signature of a calibration
effect rather than learned discrimination.

### 1. The predictions are nearly constant

| model | pred SD ÷ target SD |
|---|---|
| ResNet18 | 0.370 |
| DINOv2 | **0.092** |
| DINOv3 | **0.090** |

Target SD on test is 0.2884; DINOv3's predictions have SD ≈ 0.026 and span
0.074–0.197 against a target range of 0.0005–1.2122. The DINO models output
something very close to a constant — just a *better-placed* one than the
train mean.

The train-mean constant is 0.0554 while the test mean is 0.1440. That gap is
the entire margin: the models emit ≈0.12–0.13, nearer the test mean than 0.0554
is, and collect the RMSE difference for it. Nothing about that requires reading
the terrain.

### 2. Rank correlation is zero or negative

| model | Spearman ρ | Pearson r |
|---|---|---|
| ResNet18 | −0.052 ± 0.018 | −0.198 ± 0.046 |
| DINOv2 | 0.174 ± 0.105 | 0.212 ± 0.045 |
| DINOv3 | **−0.085 ± 0.040** | −0.035 ± 0.019 |

DINOv3 beats the constant on RMSE while ordering patches slightly *worse* than
chance. For navigation, ordering is the property that matters — a cost map that
cannot rank terrain is useless however well-calibrated its mean.

### 3. The models cannot separate two test runs differing 5× in roughness

Test run `203501` has true mean Mz 0.2381; run `210552` has 0.0498. Asked which
is rougher, across 9 model-seed combinations:

| model | seeds ordering correctly |
|---|---|
| ResNet18 | 1 / 3 |
| DINOv2 | 2 / 3 |
| DINOv3 | **0 / 3** |

4 of 9 overall — a coin flip, and the correct calls have margins under 0.01.

## What is genuinely informative

1. **Frozen DINO features are far more stable than a scratch ResNet18.** Seed SD
   0.0013 (DINOv3) and 0.0059 (DINOv2) against 0.0268 — a 20× spread in
   run-to-run variance. That ordering matches the project hypothesis.
2. **ResNet18 from random init is not merely worse, it is unstable**, and it is
   still not a faithful baseline (see Limitations).
3. **The negative result is now much better characterised than before.** The
   previous comparison could not distinguish any model from any other: 90 % of
   its test error came from a single point. Here the conclusion rests on three
   independent checks that agree.

## Limitations

- **ResNet18 is randomly initialised.** The paper's baseline would be pretrained.
  No pretrained weights are cached locally, so this run keeps the previous
  setup for comparability. The +9.5 % figure measures initialisation as much as
  architecture and should not be quoted as an architecture result.
- **3 seeds, df = 2.** Enough to expose ResNet18's instability; thin for p-values.
- **104 training samples.** Fortin et al. train on thousands.
- **Train/test mean shift** (0.0554 → 0.1440) is what the RMSE margin exploits.
  Splits are run-level to avoid leakage, and runs genuinely differ in terrain,
  so the shift is real rather than a bug — but it makes RMSE against a
  train-mean constant a weak discriminator. Future comparisons should lead with
  rank metrics.
- `max_speed_variation_fraction` is **0.20**, still above the paper's 0.15,
  which yields only 42 samples on this data.

## Next

1. **Pretrained ResNet18 weights** — the one change that makes the three-way
   comparison fair. Requires fetching `resnet18` ImageNet weights.
2. **Lead with Spearman, not RMSE**, in every future report on this task.
3. **More data, and rougher terrain in the training split** — the collection
   protocol in the yield diagnosis gives the budget: samples ≈ metres of
   gap-free driving, so ~1000 m ≈ 19 min of clean driving per 1000 samples.

## Files

- `comparison.json` — all metrics, per-seed, with the significance tests
- `dataset/` — the 167-sample dataset and its patches
- `import_config.json` — exact import parameters and run→split assignment
- `{resnet18,dinov2,dinov3}_s{0,1,2}_{train,eval}/` — checkpoints, metrics, predictions
- `logs/` — training and evaluation logs
