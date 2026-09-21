# WP5 three-way comparison — ResNet18 / DINOv2 / DINOv3 on real HERCULES data

Date: 2026-09-20. Map `/Game/CityMapCalibrated`. Metric: **Mz**.

## Headline

**No model beats a constant predictor on this dataset.** This is a preliminary
negative result on 73 training samples, not a refutation of the method. The
metrics files label themselves `"classification": "single_seed_preliminary"`.

| Model | RMSE | MAE | vs constant |
|---|---|---|---|
| constant predictor | **0.07650** | **0.02855** | — |
| DINOv2 (frozen ViT-S/14) | 0.07698 | 0.04872 | -0.6% |
| DINOv3 (frozen ViT-S/16) | 0.07766 | 0.04724 | -1.5% |
| ResNet18 (random init) | 0.10732 | 0.06198 | **-40%** |

Held-out test split, n = 35, single seed (0), 40 epochs, CPU.

## What is informative here

Frozen DINO features are **~28% better than a from-scratch ResNet18**
(0.077 vs 0.107). Both DINO variants sit essentially *at* the constant-predictor
baseline while ResNet18 is far worse than it. That is the expected ordering in a
low-data regime and is the project's stated hypothesis (D-014/D-015). DINOv2 and
DINOv3 differ by under 1% — no meaningful separation between them at this scale.

## Why nothing beats the constant predictor

1. **73 training samples.** Fortin et al. train on thousands.
2. **ResNet18 had no ImageNet pretraining** — `config.json` records
   `"weights": "random initialization"`. The paper's baseline is pretrained, so
   this is NOT yet a faithful reproduction of their ResNet18 baseline.
3. **Weak label signal.** These three captures measured az_std 0.18-0.52. The
   roughest terrain recorded in this session (az_std 0.933, capture
   `20260920_204311`) is not in the training set.

## Dataset

125 samples, three spatially disjoint splits, all `domain: real`.

| Split | n | Mz range | Momega range | source capture |
|---|---|---|---|---|
| train | 73 | 0.00041-0.21475 | 0.00242-0.25143 | 20260920_202904 |
| val | 17 | 0.00031-0.10738 | 0.00032-0.11305 | 20260920_205044 |
| test | 35 | 0.00051-0.44525 | 0.00147-0.22899 | 20260920_210552 |

Integrity: every patch SHA-256 unique (125/125), no fixture contamination,
Mz non-degenerate, Momega never all-zero. Drive mode was
`autonomous_lidar_obstacle_avoidance` with closed-loop speed control —
**not human teleop** — and the capture metadata records that.

## Deviation from Fortin et al. — stated explicitly

`max_speed_variation_fraction` was relaxed from **0.15 to 0.25**.

This is the tolerance on instantaneous speed variation inside each label window.
At the paper's 0.15 these same captures yield only ~9 samples total, because
simulator pose noise over 0.2 s intervals exceeds that tolerance regardless of
how steadily the vehicle drives (measured: 1.2 cm of position accuracy would be
needed at 0.8 m/s with a 0.1 s pose interval). The two config limits
`max_speed_variation_fraction=0.15` and `max_pose_gap_s=0.3` are mutually
incompatible on this rig.

No integrity guard was weakened: the zero-variance check, fixture guard and
quarantine guard all remained active and all passed on their own merits.

## Layout

```
dataset/            merged 3-split dataset.json + 125 patch PNGs
models/<m>/         config.json, training.json, best.pt per model
evaluations/<m>/    metrics.json — the numbers above
import_configs/     per-split pipeline configs actually used
```

Raw captures stay in `experiments/20260920_*_autonomous_avoid_capture/`.

## Next steps, by expected impact

1. **Pretrained ResNet18 weights** — the current baseline is not faithful.
2. **More data**, especially the az_std 0.933 terrain.
3. **Multiple seeds** — everything here is single-seed.
4. Momega has not been trained yet; only Mz.
